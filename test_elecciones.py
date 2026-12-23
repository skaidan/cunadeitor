import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import elecciones as E
import legislatura as L
import municipios as M

HOY = __import__("datetime").date(2026, 12, 23)
RAIZ = pathlib.Path(__file__).parent


def resp(nombre, tipo="comunidad", codigo=None, escrutinio="provisional", fecha=E.FECHA, **extra):
    r = {"lugar": {"nombre": nombre, "tipo": tipo, "codigo": codigo or "01", "nivel": 2},
         "eleccion": {"fecha": fecha, "fecha_texto": "29 de noviembre de 2026", "legislatura": "XVI", "escrutinio": escrutinio},
         "avisos": ["Aviso <uno>"], "participacion": "78,89 %", "participacion_en_espana": "70,1 %", "censo": 1000, "votantes": 789, "votos_validos": 780,
         "votos_en_blanco": 5, "votos_nulos": 9,
         "resultados": [{"candidatura": "PP", "nombre": "Partido <Popular>", "votos": 1234567, "voto_pct": 33.5, "en_espana_pct": 32.25, "cambio_desde_anterior_puntos": -0.5},
                        {"candidatura": "PSOE", "votos": 100, "voto_pct": 20, "cambio_desde_anterior_puntos": 0.0}, {"candidatura": "Otros", "votos": 5, "voto_pct": 1}],
         "comparado_con": {"elecciones": "2023-07-23", "participacion": "70 %", "cambio_participacion_puntos": 8.89, "como_se_compara": "Compara con <2023>."},
         "como_leer": "Cómo leer.", "fuente": {"nombre": "Interior", "url": "https://x/i"}, "como_citar": "c"}
    r.update(extra)
    return r


class Servidor:
    """call_tool simulado: nacional y territorios; responde con el lugar que se pide salvo `cambios`."""
    def __init__(self, escrutinio="provisional", cambios=None, fallos=()):
        self.llamadas, self.escrutinio, self.cambios, self.fallos = [], escrutinio, cambios or {}, set(fallos)

    def __call__(self, tool, args):
        assert tool == "resultados_elecciones"
        self.llamadas.append(args)
        if not args:
            return {"eleccion": {"fecha": E.FECHA, "escrutinio": self.escrutinio}}
        clave = (args["lugar"], args["tipo"])
        if clave in self.fallos:
            raise RuntimeError("caído")
        base = resp(args["lugar"], args["tipo"], codigo=args["lugar"] if args["tipo"] == "municipio" else None, escrutinio=self.escrutinio)
        return self.cambios.get(clave, lambda r: r)(base)


class Recogida(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        leg = self.root / "data" / "legislatura"
        leg.mkdir(parents=True)
        mk = lambda nivel, nombres: {"x": {nivel: {"periodo": "p", "orden": "o", "de": 3, "espana": None, "territorios": {n: {} for n in nombres}}}}
        base = {"x": {"comunidades": {"periodo": "p", "orden": "o", "de": 2, "espana": None, "territorios": {"Madrid": {}, "Baleares": {}}},
                      "provincias": {"periodo": "p", "orden": "o", "de": 2, "espana": None, "territorios": {"Madrid": {}, "Álava": {}}}}}
        (leg / "territorios-balance-base.json").write_text(json.dumps(base), encoding="utf-8")
        (leg / "municipios.json").write_text(json.dumps([{"nombre": "Sevilla", "provincia": "Sevilla", "comunidad": "Andalucía", "codigo_ine": "41091", "poblacion": 1},
                                                                           {"nombre": "Otro", "provincia": "Sevilla", "comunidad": "Andalucía", "codigo_ine": "41999", "poblacion": 1}]), encoding="utf-8")
        (leg / "municipios-base.json").write_text(json.dumps({"41091": {"recogido_el": "2026-12-10"}}), encoding="utf-8")  # el 41999 no tiene página: no se pide

    def correr(self, srv):
        with mock.patch("elecciones.call_tool", srv), mock.patch("builtins.print"):
            return E.main(self.root, HOY)

    def guardado(self):
        return json.loads((self.root / "data/elecciones/2026-11-29.json").read_text(encoding="utf-8"))

    def test_primera_vez_pide_todo_con_tipo_y_guarda_la_lista_blanca(self):
        s = Servidor()
        self.assertEqual(self.correr(s), 0)
        self.assertEqual(s.llamadas[0], {})  # el nacional primero
        self.assertEqual(sorted((a["lugar"], a["tipo"]) for a in s.llamadas[1:]),
                         sorted([("41091", "municipio"), ("Álava", "provincia"), ("Baleares", "comunidad"), ("Madrid", "comunidad"), ("Madrid", "provincia")]))  # siempre con tipo
        d = self.guardado()
        self.assertEqual(set(d["territorios"]), {"comunidades/Madrid", "comunidades/Baleares", "provincias/Madrid", "provincias/Álava", "municipios/41091"})
        r = d["territorios"]["comunidades/Madrid"]
        self.assertEqual((d["escrutinio"], d["recogido_el"], r["escrutinio"]), ("provisional", "2026-12-23", "provisional"))
        self.assertNotIn("como_citar", r)
        self.assertEqual(r["resultados"][0], {"candidatura": "PP", "nombre": "Partido <Popular>", "votos": 1234567, "voto_pct": 33.5, "en_espana_pct": 32.25,
                                              "cambio_desde_anterior_puntos": -0.5})

    def test_un_fallo_permanente_no_bloquea_a_los_de_detras(self):
        roto = {("Baleares", "comunidad")}  # el primero de la lista falla siempre
        with mock.patch("elecciones.MAX_PETICIONES", 2):
            s1 = Servidor(fallos=roto)
            self.correr(s1)
            self.assertEqual([(a["lugar"], a["tipo"]) for a in s1.llamadas[1:]], [("Baleares", "comunidad"), ("Madrid", "comunidad")])
            for _ in range(2):
                self.correr(Servidor(fallos=roto))
            d = self.guardado()
            self.assertEqual(set(d["territorios"]), {"comunidades/Madrid", "provincias/Madrid", "provincias/Álava", "municipios/41091"})  # todos menos el que falla
            self.assertIn("comunidades/Baleares", d["fallidos"])
            s = Servidor(fallos=roto)
            self.correr(s)
            self.assertEqual([(a["lugar"], a["tipo"]) for a in s.llamadas[1:]], [("Baleares", "comunidad")])  # sigue reintentándose, sin estorbar
            self.correr(Servidor())  # cuando la fuente se arregla, entra
        self.assertIn("comunidades/Baleares", self.guardado()["territorios"])
        self.assertEqual(self.guardado()["fallidos"], {})

    def test_fichero_que_no_es_un_objeto_se_reconstruye_sin_excepcion(self):
        ruta = self.root / "data/elecciones/2026-11-29.json"
        ruta.parent.mkdir(parents=True)
        ruta.write_text("[1, 2]", encoding="utf-8")
        self.assertEqual(self.correr(Servidor()), 0)
        self.assertEqual(len(self.guardado()["territorios"]), 5)
        self.assertIn("no es un objeto", json.dumps(json.loads((self.root / "data/estado.json").read_text(encoding="utf-8")), ensure_ascii=False))

    def test_solo_municipios_con_pagina(self):
        s = Servidor()
        self.correr(s)
        self.assertNotIn("41999", [a.get("lugar") for a in s.llamadas])

    def test_incremental_no_repite_lo_ya_pedido(self):
        self.correr(Servidor())
        s = Servidor()
        self.correr(s)
        self.assertEqual(s.llamadas, [{}])  # solo el nacional

    def test_tope_por_ejecucion(self):
        with mock.patch("elecciones.MAX_PETICIONES", 2):
            s1 = Servidor()
            self.correr(s1)
            self.assertEqual(len(s1.llamadas), 3)  # nacional + 2
            self.assertEqual(len(self.guardado()["territorios"]), 2)
            s2 = Servidor()
            self.correr(s2)
            self.assertEqual(len(s2.llamadas), 3)
            s3 = Servidor()
            self.correr(s3)
            self.assertEqual(len(s3.llamadas), 2)  # queda 1
        self.assertEqual(len(self.guardado()["territorios"]), 5)

    def test_cambio_de_escrutinio_vuelve_a_pedir_todo_sin_mezclar(self):
        self.correr(Servidor())
        with mock.patch("elecciones.MAX_PETICIONES", 2):
            s = Servidor(escrutinio="definitivo")
            self.correr(s)
        d = self.guardado()
        self.assertEqual(d["escrutinio"], "definitivo")
        escrutinios = sorted(r["escrutinio"] for r in d["territorios"].values())
        self.assertEqual(escrutinios, ["definitivo", "definitivo", "provisional", "provisional", "provisional"])  # cada uno con el suyo
        self.correr(Servidor(escrutinio="definitivo"))
        self.correr(Servidor(escrutinio="definitivo"))
        self.assertEqual({r["escrutinio"] for r in self.guardado()["territorios"].values()}, {"definitivo"})

    def test_lugar_que_no_casa_es_fallo_y_no_se_guarda(self):
        s = Servidor(cambios={("Madrid", "comunidad"): lambda r: resp("Sevilla", "municipio", codigo="41091"),  # el municipio en lugar de la comunidad
                              ("Madrid", "provincia"): lambda r: resp("Madrid", "municipio", codigo="28079"),  # otro tipo
                              ("Álava", "provincia"): lambda r: resp("Gipuzkoa", "provincia"),  # otro nombre
                              ("41091", "municipio"): lambda r: resp("Sevilla", "municipio", codigo="41092"),  # otro INE
                              ("Baleares", "comunidad"): lambda r: {**r, "eleccion": {**r["eleccion"], "fecha": "2023-07-23"}}})  # otra fecha
        self.correr(s)
        self.assertEqual(self.guardado()["territorios"], {})
        estado = json.dumps(json.loads((self.root / "data/estado.json").read_text(encoding="utf-8")), ensure_ascii=False)
        self.assertIn("comunidades/Madrid", estado)
        s2 = Servidor()
        self.correr(s2)  # se reintentan
        self.assertEqual(len(s2.llamadas), 6)

    def test_nacional_con_otra_fecha_o_caido_no_pide_territorios(self):
        class Raro(Servidor):
            def __call__(self, tool, args):
                self.llamadas.append(args)
                return {"eleccion": {"fecha": "2023-07-23", "escrutinio": "definitivo"}}
        s = Raro()
        self.assertEqual(self.correr(s), 0)
        self.assertEqual(s.llamadas, [{}])
        def roto(*a, **k):
            raise RuntimeError("sin red")
        with mock.patch("elecciones.call_tool", roto), mock.patch("builtins.print"):
            self.assertEqual(E.main(self.root, HOY), 0)


class Nombres(unittest.TestCase):
    COMUNIDADES = {"Andalucía": "Andalucía", "Aragón": "Aragón", "Principado de Asturias": "Asturias", "Illes Balears": "Baleares", "Canarias": "Canarias", "Cantabria": "Cantabria",
                   "Castilla y León": "Castilla y León", "Castilla-La Mancha": "Castilla-La Mancha", "Cataluña": "Cataluña", "Comunitat Valenciana": "Comunidad Valenciana",
                   "Extremadura": "Extremadura", "Galicia": "Galicia", "La Rioja": "La Rioja", "Comunidad de Madrid": "Madrid", "Región de Murcia": "Murcia",
                   "Comunidad Foral de Navarra": "Navarra", "País Vasco": "País Vasco", "Ciudad de Ceuta": "Ceuta", "Ciudad de Melilla": "Melilla"}
    PROVINCIAS = {"A Coruña": "A Coruña", "Araba/Álava": "Álava", "Albacete": "Albacete", "Alicante/Alacant": "Alicante", "Almería": "Almería", "Asturias": "Asturias", "Ávila": "Ávila",
                  "Badajoz": "Badajoz", "Illes Balears": "Baleares", "Barcelona": "Barcelona", "Bizkaia": "Bizkaia", "Burgos": "Burgos", "Cáceres": "Cáceres", "Cádiz": "Cádiz",
                  "Cantabria": "Cantabria", "Castellón/Castelló": "Castellón", "Ceuta": "Ceuta", "Ciudad Real": "Ciudad Real", "Córdoba": "Córdoba", "Cuenca": "Cuenca",
                  "Gipuzkoa": "Gipuzkoa", "Girona": "Girona", "Granada": "Granada", "Guadalajara": "Guadalajara", "Huelva": "Huelva", "Huesca": "Huesca", "Jaén": "Jaén",
                  "La Rioja": "La Rioja", "Las Palmas": "Las Palmas", "León": "León", "Lleida": "Lleida", "Lugo": "Lugo", "Madrid": "Madrid", "Málaga": "Málaga", "Melilla": "Melilla",
                  "Murcia": "Murcia", "Navarra": "Navarra", "Ourense": "Ourense", "Palencia": "Palencia", "Pontevedra": "Pontevedra", "Salamanca": "Salamanca",
                  "Santa Cruz de Tenerife": "Santa Cruz de Tenerife", "Segovia": "Segovia", "Sevilla": "Sevilla", "Soria": "Soria", "Tarragona": "Tarragona", "Teruel": "Teruel",
                  "Toledo": "Toledo", "Valencia/València": "Valencia", "Valladolid": "Valladolid", "Zamora": "Zamora", "Zaragoza": "Zaragoza"}

    def test_mapeo_de_nombres_con_las_19_y_52_paginas(self):
        for nivel, mapa in (("comunidades", self.COMUNIDADES), ("provincias", self.PROVINCIAS)):
            for fuente, pagina in mapa.items():
                self.assertTrue(E.casa_nombre(nivel, fuente, pagina), (nivel, fuente, pagina))
                for otra in set(mapa.values()) - {pagina}:  # y no casa con ninguna otra página
                    self.assertFalse(E.casa_nombre(nivel, fuente, otra), (nivel, fuente, otra))
            self.assertEqual((len(set(mapa.values()))), 19 if nivel == "comunidades" else 52)
        real = RAIZ / "data/legislatura/territorios-balance-base.json"
        if real.exists():
            base = json.loads(real.read_text(encoding="utf-8"))
            for nivel, mapa in (("comunidades", self.COMUNIDADES), ("provincias", self.PROVINCIAS)):
                self.assertEqual(set(L.nombres_territorios(nivel, base, base)), set(mapa.values()))  # las páginas que generamos son estas

    def test_los_tipos_distinguen_madrid(self):
        r = resp("Madrid", "comunidad")
        self.assertEqual(E.validar(r, "comunidades", "Madrid")["lugar"]["tipo"], "comunidad")
        self.assertEqual(E.validar(r, "provincias", "Madrid")["lugar"]["nombre"], "Madrid")  # Madrid es uniprovincial: la provincia vuelve como comunidad
        with self.assertRaisesRegex(E.RespuestaInvalida, "tipo"):
            E.validar(resp("Madrid", "municipio"), "provincias", "Madrid")
        with self.assertRaisesRegex(E.RespuestaInvalida, "tipo"):
            E.validar(r, "municipios", "28079")

    def test_tipos_de_ciudades_y_uniprovinciales(self):
        for nombre in ("Ceuta", "Melilla"):  # ciudad autónoma, pedida como comunidad o como provincia
            r = resp(nombre, "ciudad autónoma")
            self.assertEqual(E.validar(r, "comunidades", nombre)["lugar"]["tipo"], "ciudad autónoma")
            self.assertEqual(E.validar(r, "provincias", nombre)["lugar"]["nombre"], nombre)
        r = resp("Comunidad de Madrid", "comunidad autónoma")
        self.assertEqual(E.validar(r, "comunidades", "Madrid")["lugar"]["tipo"], "comunidad autónoma")
        for p, devuelto in (("Asturias", "Principado de Asturias"), ("Baleares", "Illes Balears"), ("Cantabria", "Cantabria"), ("La Rioja", "La Rioja"), ("Madrid", "Comunidad de Madrid"),
                            ("Murcia", "Región de Murcia"), ("Navarra", "Comunidad Foral de Navarra")):
            self.assertEqual(E.validar(resp(devuelto, "comunidad autónoma"), "provincias", p)["lugar"]["tipo"], "comunidad autónoma")  # la provincia uniprovincial vuelve como comunidad
        # una provincia de una comunidad pluriprovincial que vuelva como comunidad es un fallo, aunque el nombre case
        for devuelto in ("Sevilla", "Andalucía"):
            with self.assertRaisesRegex(E.RespuestaInvalida, "tipo"):
                E.validar(resp(devuelto, "comunidad autónoma"), "provincias", "Sevilla")
        # el nombre sigue mandando: una uniprovincial que devuelve otra cosa falla
        with self.assertRaisesRegex(E.RespuestaInvalida, "lugar"):
            E.validar(resp("Cantabria", "comunidad autónoma"), "provincias", "Madrid")
        # las comunidades no aceptan una provincia ni un municipio
        with self.assertRaisesRegex(E.RespuestaInvalida, "tipo"):
            E.validar(resp("Madrid", "provincia"), "comunidades", "Madrid")
        with self.assertRaisesRegex(E.RespuestaInvalida, "tipo"):
            E.validar(resp("Sevilla", "ciudad autónoma", codigo="41091"), "municipios", "41091")

    def test_validacion_de_campos(self):
        for malo, texto in ((resp("Madrid", resultados=[]), "resultados"), (resp("Madrid", resultados=[{"candidatura": "PP", "votos": float("nan"), "voto_pct": 1}]), "incompleta"),
                            (resp("Madrid", participacion=None), "participación"), ([], "eleccion")):
            with self.assertRaisesRegex(E.RespuestaInvalida, texto):
                E.validar(malo, "comunidades", "Madrid")


class Seccion(unittest.TestCase):
    def reducido(self, **extra):
        return E.validar(resp("Madrid", **extra), "comunidades", "Madrid")

    def test_formato_escape_y_neutralidad(self):
        h = E.render_seccion(self.reducido())
        self.assertIn('<h2 id="elecciones">Elecciones generales del 29-11-2026</h2>', h)
        self.assertIn("Participación: 78,89 % (en España: 70,1 %)", h)
        self.assertIn("Cambio frente a las elecciones de 23-7-2023: +8,89 puntos (entonces, 70 %)", h)
        self.assertIn("<td>1.234.567</td><td>33,5 %</td><td>-0,5</td><td>32,25 %</td>", h)
        self.assertIn("<td>0,0</td>", h)  # el cero, sin signo
        self.assertIn("PP (Partido &lt;Popular&gt;)", h)
        self.assertIn("Aviso &lt;uno&gt;", h)
        self.assertIn("Compara con &lt;2023&gt;.", h)
        self.assertIn('href="https://x/i"', h)
        self.assertIn("Escrutinio provisional", h)
        self.assertIn("Contexto: no se relaciona con los datos de esta página", h)
        self.assertLess(h.index("PP"), h.index("PSOE"))
        self.assertLess(h.index("PSOE"), h.index("Otros"))  # el orden de la fuente, «Otros» al final
        for t in ("gana", "pierde", "escaños", 'class="mejor"', 'class="peor"', "#060", "#a00"):
            self.assertNotIn(t, h)
        self.assertEqual(E.render_seccion(None), "")
        self.assertEqual(E.render_seccion({}), "")

    def test_enlace_solo_http_y_cabecera_del_cambio(self):
        h = E.render_seccion(self.reducido(fuente={"nombre": "Fuente <x>", "url": "javascript:alert(1)"}))
        self.assertNotIn("javascript", h)
        self.assertIn("Fuente: Fuente &lt;x&gt;.", h)
        self.assertIn("<th>Cambio desde 2023 (puntos)</th>", E.render_seccion(self.reducido()))
        sin = self.reducido(comparado_con=None)
        self.assertIn("<th>Cambio desde la anterior (puntos)</th>", E.render_seccion(sin))
        otro = self.reducido(comparado_con={"elecciones": "2019-11-10", "cambio_participacion_puntos": 1.0})
        self.assertIn("<th>Cambio desde 2019 (puntos)</th>", E.render_seccion(otro))

    def test_en_las_paginas_de_comunidad_provincia_y_municipio(self):
        res = self.reducido()
        quien = L.quien_gobierna({"gobiernos": [{"comunidad": "Madrid", "presidente": "P", "partido": "X", "partidos_en_el_gobierno": []}]})
        c = L.render_territorio("comunidades", "Madrid", [], {}, "a", quien=quien, resultado=res)
        self.assertLess(c.index("Quién gobierna"), c.index('id="elecciones"'))  # después de «Quién gobierna»
        self.assertLess(c.index('id="elecciones"'), c.index("Todos los territorios"))
        self.assertIn('id="elecciones"', L.render_territorio("provincias", "Madrid", [], {}, "a", resultado=res))
        self.assertNotIn('id="elecciones"', L.render_territorio("provincias", "Madrid", [], {}, "a"))  # sin dato, no sale
        m = {"nombre": "Pueblo", "provincia": "P", "comunidad": "C", "codigo_ine": "00001", "poblacion": 1}
        self.assertIn('id="elecciones"', M.render_municipio(m, [], "https://c", "2026-12-10", "a", res))
        self.assertNotIn('id="elecciones"', M.render_municipio(m, [], "https://c", "2026-12-10", "a"))

    def test_generar_lee_los_resultados_por_clave(self):
        base = {"x": {"id": "x", "nombre": "P", "seccion": "S", "unidad": "%", "mejor_si": "baja", "decimales": 1, "periodo": "p", "valor": 1.0, "texto": "1 %"}}
        t = {"x": {"comunidades": {"periodo": "p", "orden": "o", "de": 1, "espana": None, "territorios": {"Madrid": {"puesto": 1, "valor": 1.0, "texto": "1 %"}}},
                   "provincias": {"periodo": "p", "orden": "o", "de": 1, "espana": None, "territorios": {"Madrid": {"puesto": 1, "valor": 1.0, "texto": "1 %"}}}}}
        fs = [{"c": {"id": "x", "nombre": "P", "seccion": "S", "unidad": "%", "enlace": "https://c/x"}}]
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            L.generar_territorios(out, ["x"], base, fs, t, t, "a", resultados={"comunidades/Madrid": self.reducido()})
            c = out / "territorios"
            self.assertIn('id="elecciones"', (c / "ccaa-madrid.html").read_text(encoding="utf-8"))
            self.assertNotIn('id="elecciones"', (c / "prov-madrid.html").read_text(encoding="utf-8"))  # la clave de la provincia es otra


if __name__ == "__main__":
    unittest.main()
