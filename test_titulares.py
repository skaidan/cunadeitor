import json
import pathlib
import tempfile
import unittest
from unittest import mock

import titulares as T

HOY = "2026-12-10"


def cand(i, titular, fecha=HOY, medio="M", orient=3.5, url="https://u/"):
    return {"id": i, "medio": medio, "orientacion": orient, "titular": titular, "url": url, "hora": "h", "noticia": "n", "tema": "Economía", "fecha": fecha}


def cifra(cita="el paro sube un 2 %"):
    return {"cita": cita, "dato": "paro", "valor": 2, "unidad": "%", "tipo": "variacion"}


def respuesta(veredictos):
    return {"cifras": [{"cita": f"c{i}", "veredicto": v, "veredicto_texto": v.capitalize(), "explicacion": "e", "nuestro_dato": {"texto": "10 %"}, "enlace": "https://e"}
                       for i, v in enumerate(veredictos)]}


class Filtro(unittest.TestCase):
    def test_cifras(self):
        p = T.puntuacion_cifras
        self.assertEqual(p("El paro baja un 5 % en noviembre"), 2)
        self.assertEqual(p("Detenidos 14 hombres en Cartagena"), 1)
        self.assertEqual(p("El PIB crece 2,5 puntos"), 2)
        self.assertEqual(p("Rajoy en 2026"), 0)
        self.assertEqual(p("Sánchez comparece el 10 de diciembre de 2026"), 0)
        self.assertEqual(p("Actualizado a las 09:16"), 0)
        self.assertEqual(p("Real Decreto-ley 27/2026 aprobado"), 0)
        self.assertEqual(p("PP y Vox impugnan el 29N y el 29-N"), 0)
        for falso in ("Muere Frank Miller a los 69 años", "Se reunirán el lunes 14 en Moncloa", "Ganan 2-1 al Madrid", "15 minutos de silencio",
                      "Comparece a las 10 en el Congreso"):
            self.assertEqual(p(falso), 0, falso)
        self.assertEqual(p("Sube un 3-4 % el paro"), 2)
        self.assertEqual(p("Condenado a 10 años y multa de 5.000 euros"), 2)
        self.assertEqual(p("Se subasta por 5,8 millones de dólares"), 2)
        self.assertEqual(p("Indemnizan con 820.000 euros"), 2)
        self.assertEqual(p("Ford negocia un ERTE para 4.200 trabajadores"), 1)
        self.assertEqual(p("Sin números aquí"), 0)
        self.assertEqual(p("En 2026 se pierden 3 millones de euros"), 2)

    def test_cifras_con_palabras(self):
        for titular in ("Un millón de personas en paro", "Mil millones para vivienda", "Veinte por ciento más caro", "Medio millón de afiliados"):
            self.assertEqual(T.puntuacion_cifras(titular), 2, titular)
        for titular in ("La mitad de los jóvenes no puede emanciparse", "Uno de cada cuatro hogares", "Los precios suben el doble que los salarios",
                        "Dos mil personas cobran la ayuda", "Un tercio de los hogares", "Tres cuartos de los españoles", "Una de cada 5 viviendas"):
            self.assertEqual(T.puntuacion_cifras(titular), 1, titular)
        for titular in ("A mitad de temporada", "Un doble crimen", "Una de las mejores", "Medio ambiente y turismo", "Un cuarto de hora"):
            self.assertEqual(T.puntuacion_cifras(titular), 0, titular)
        self.assertEqual(T.puntuacion_cifras("La mitad de los hogares paga el 30 % más"), 2)  # fracción con unidad en otra parte
        self.assertEqual(T.puntuacion_cifras("Dos mil millones de euros"), 2)

    def test_rangos_con_puntos_y_gana(self):
        self.assertEqual(T.puntuacion_cifras("La inflación sube 2-3 puntos en un año"), 2)
        self.assertEqual(T.puntuacion_cifras("El equipo gana 2-1 en casa"), 0)
        self.assertEqual(T.puntuacion_cifras("La tasa de paro gana 1,5 puntos en el trimestre"), 2)
        self.assertEqual(T.puntuacion_cifras("El Madrid gana por 20 puntos al Barça"), 0)

    def test_la_bolsa_sola_no_es_deporte(self):
        self.assertEqual(T.puntuacion_cifras("La Bolsa de Madrid cierra y el IPC sube 3 puntos"), 2)
        self.assertEqual(T.puntuacion_cifras("El Ibex sube 120 puntos"), 0)

    def test_puntos_deportivos_y_de_bolsa(self):
        self.assertEqual(T.puntuacion_cifras("El Madrid gana por 20 puntos al Barça"), 0)
        self.assertEqual(T.puntuacion_cifras("El Ibex sube 120 puntos"), 0)
        self.assertEqual(T.puntuacion_cifras("Peña Deportiva 1 – 0 CD Alcoyano"), 0)
        self.assertEqual(T.puntuacion_cifras("El paro baja 2 puntos"), 2)
        self.assertEqual(T.puntuacion_cifras("El PIB crece 2,5 puntos"), 2)
        self.assertEqual(T.puntuacion_cifras("Sube un 3-4 % el paro"), 2)
        self.assertEqual(T.puntuacion_cifras("Entre 5 – 10 millones de euros"), 2)
        self.assertEqual(T.puntuacion_cifras("El equipo gana 3-1 y marca un 5 % más de goles"), 2)  # otra cifra con unidad sigue contando

    def test_id_estable(self):
        self.assertEqual(T.id_titular("M", "t", "https://u"), T.id_titular("Otro", "otro", "https://u"))
        self.assertEqual(T.id_titular("M", "t", None), T.id_titular("M", "t", ""))
        self.assertNotEqual(T.id_titular("M", "t", None), T.id_titular("M", "u", None))
        self.assertEqual(len(T.id_titular("M", "t", None)), 12)

    def test_aplanar(self):
        r = {"noticias": [{"noticia": "N", "tema": "Economía", "titulares": [{"medio": "A", "orientacion": 3.0, "titular": "T 5 %", "url": "u", "hora": "h"}]}]}
        self.assertEqual(T.aplanar(r, HOY)[0], {"id": T.id_titular("A", "T 5 %", "u"), "medio": "A", "orientacion": 3.0, "titular": "T 5 %",
                                                "url": "u", "hora": "h", "noticia": "N", "tema": "Economía", "fecha": HOY})

    def test_candidatos_nuevos_deduplica_y_ordena(self):
        ts = [cand("a", "Detenidos 14"), cand("b", "Sube un 5 %"), cand("c", "Sin cifra"), cand("d", "ya visto 9 %"), cand("b", "Sube un 5 %")]
        out = T.candidatos_nuevos(ts, {"d"})
        self.assertEqual([c["id"] for c in out], ["b", "a"])


class Datos(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def test_recoger_no_repite_entre_dias(self):
        r = {"noticias": [{"noticia": "N", "tema": "x", "titulares": [{"medio": "A", "titular": "Sube un 5 %", "url": "u1"}]}]}
        with mock.patch("titulares.call_tool", return_value=r) as m, mock.patch("builtins.print"):
            nuevos, fallos = T.recoger(self.root, "2026-12-10")
            self.assertEqual((len(nuevos), fallos), (1, {}))  # los temas y las palabras devuelven lo mismo: un solo candidato
            pedidas = [c.args for c in m.call_args_list if c.args[0] == "titulares_de_prensa"]
            self.assertEqual(len(pedidas), len(T.TEMAS) + len(T.CONSULTAS))
            self.assertEqual(T.recoger(self.root, "2026-12-11")[0], [])
            self.assertEqual(T.recoger(self.root, "2026-12-10")[0], [])
        self.assertEqual(len(T.cargar_candidatos(self.root)), 1)
        self.assertEqual(pedidas[3][1], {"tema": "actualidad", "limite": 25, "titulares_por_noticia": 30})

    def test_recoger_reintenta_si_la_respuesta_es_demasiado_extensa(self):
        ok = {"noticias": [{"noticia": "N", "tema": "x", "titulares": [{"medio": "A", "titular": "Sube un 5 %", "url": "u1"}]}]}
        err = RuntimeError('titulares_de_prensa: {"error":"La respuesta es demasiado extensa. Acota la consulta."}')
        llamadas = []

        def falso(nombre, args):
            if nombre != "titulares_de_prensa":
                return {"estudio": "e", "como_citar": "c", "fuente": "f"}
            llamadas.append(dict(args))
            if args.get("tema") == "actualidad" and args["limite"] > 12:
                raise err
            return ok
        with mock.patch("titulares.call_tool", side_effect=falso), mock.patch("builtins.print"), mock.patch("sys.stderr"):
            nuevos, fallos = T.recoger(self.root, "2026-12-10")
        self.assertEqual(fallos, {})
        act = [a for a in llamadas if a.get("tema") == "actualidad"]
        self.assertEqual([a["limite"] for a in act], [25, 12])
        self.assertEqual({a["limite"] for a in llamadas if a.get("tema") != "actualidad"}, {25})  # los demás temas y las palabras, sin tocar
        # siempre «demasiado extensa»: baja el límite al mínimo, luego un titular por noticia, y al final falla
        with mock.patch("titulares.call_tool", side_effect=err) as m:
            with self.assertRaises(RuntimeError):
                T.pedir_tema("actualidad")
        self.assertEqual([(c.args[1]["limite"], c.args[1]["titulares_por_noticia"]) for c in m.call_args_list], [(25, 30), (12, 30), (10, 30), (10, 1)])
        # otros errores no se reintentan
        with mock.patch("titulares.call_tool", side_effect=RuntimeError("caído")) as m:
            with self.assertRaises(RuntimeError):
                T.pedir_tema("actualidad")
        self.assertEqual(m.call_count, 1)

    def test_aplanar_con_consulta_añade_la_palabra_y_sin_ella_no(self):
        r = {"noticias": [{"noticia": "N", "tema": "x", "titulares": [{"medio": "A", "titular": "Sube un 5 %", "url": "u1"}]}]}
        self.assertNotIn("consulta", T.aplanar(r, HOY)[0])
        self.assertEqual(T.aplanar(r, HOY, "paro")[0]["consulta"], "paro")
        self.assertEqual({k: v for k, v in T.aplanar(r, HOY, "paro")[0].items() if k != "consulta"}, T.aplanar(r, HOY)[0])

    def test_recoger_pide_cada_tema_y_cada_palabra(self):
        r = {"noticias": []}
        with mock.patch("titulares.call_tool", return_value=r) as m, mock.patch("builtins.print"):
            T.recoger(self.root, HOY)
        pedidas = [c.args[1] for c in m.call_args_list if c.args[0] == "titulares_de_prensa"]
        self.assertEqual([a.get("tema") for a in pedidas[:len(T.TEMAS)]], list(T.TEMAS))
        self.assertEqual([a["consulta"] for a in pedidas[len(T.TEMAS):]], list(T.CONSULTAS))
        self.assertTrue(all("tema" not in a for a in pedidas[len(T.TEMAS):]))
        self.assertIn("por ciento", T.CONSULTAS)
        self.assertNotIn("%", T.CONSULTAS)

    def test_titular_repetido_entre_tema_y_palabra_se_guarda_una_vez_con_origen_de_tema(self):
        def noticias(*titulares):
            return {"noticias": [{"noticia": "N", "tema": "x", "titulares": [{"medio": "A", "titular": t, "url": "u" + t[-1]} for t in titulares]}]}

        def falso(nombre, args):
            if nombre != "titulares_de_prensa":
                return {"estudio": "e", "como_citar": "c", "fuente": "f"}
            if "tema" in args:
                return noticias("Sube un 5 % el paro 1") if args["tema"] == "economia" else {"noticias": []}
            return noticias("Sube un 5 % el paro 1", "Baja un 3 % el precio 2") if args["consulta"] == "paro" else {"noticias": []}
        with mock.patch("titulares.call_tool", side_effect=falso), mock.patch("builtins.print"):
            nuevos, fallos = T.recoger(self.root, HOY)
        self.assertEqual(fallos, {})
        por_titular = {c["titular"]: c for c in nuevos}
        self.assertEqual(len(nuevos), 2)
        self.assertNotIn("consulta", por_titular["Sube un 5 % el paro 1"])
        self.assertEqual(por_titular["Baja un 3 % el precio 2"]["consulta"], "paro")
        self.assertEqual(len(T.cargar_candidatos(self.root)), 2)

    def test_fallo_de_una_palabra_queda_anotado_y_no_impide_guardar_lo_demas(self):
        ok = {"noticias": [{"noticia": "N", "tema": "x", "titulares": [{"medio": "A", "titular": "Sube un 5 %", "url": "u1"}]}]}

        def falso(nombre, args):
            if nombre != "titulares_de_prensa":
                return {"estudio": "e", "como_citar": "c", "fuente": "f"}
            if args.get("consulta") == "paro":
                raise RuntimeError("caído")
            return ok
        with mock.patch("titulares.call_tool", side_effect=falso), mock.patch("builtins.print") as imprime:
            nuevos, fallos = T.recoger(self.root, HOY)
        self.assertEqual(list(fallos), ["consulta paro"])
        self.assertEqual(len(nuevos), 1)
        self.assertTrue(any(c.args[:2] == ("fallo", "consulta paro") and c.kwargs.get("file") is not None for c in imprime.call_args_list))

    def test_demasiado_extensa_en_una_palabra_reintenta_con_menos_limite(self):
        err = RuntimeError('titulares_de_prensa: {"error":"La respuesta es demasiado extensa."}')
        llamadas = []

        def falso(nombre, args):
            if nombre != "titulares_de_prensa":
                return {"estudio": "e", "como_citar": "c", "fuente": "f"}
            llamadas.append(dict(args))
            if args.get("consulta") == "euros" and args["limite"] > 12:
                raise err
            return {"noticias": []}
        with mock.patch("titulares.call_tool", side_effect=falso), mock.patch("builtins.print") as imprime:
            _, fallos = T.recoger(self.root, HOY)
        self.assertEqual(fallos, {})
        self.assertEqual([a["limite"] for a in llamadas if a.get("consulta") == "euros"], [25, 12])
        self.assertTrue(any("aviso consulta euros" in str(c.args[0]) for c in imprime.call_args_list))

    def test_recoger_fallo_da_codigo_1(self):
        with mock.patch("titulares.call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"), mock.patch("sys.stderr"):
            self.assertEqual(T.main([], self.root), 1)
        self.assertTrue((self.root / "site" / "titulares" / "index.html").exists())
        e = json.loads((self.root / "data" / "estado.json").read_text())["scripts"]["titulares"]["recogida"]
        todos = {*T.TEMAS, *(f"consulta {p}" for p in T.CONSULTAS)}
        self.assertEqual(e["n_fallos"], len(todos))
        self.assertTrue(set(e["fallos"]) <= todos and len(e["fallos"]) == 20)  # estado.json guarda los 20 primeros motivos
        with mock.patch("titulares.call_tool", return_value={"noticias": []}), mock.patch("builtins.print"):
            self.assertEqual(T.main([], self.root), 0)
            self.assertEqual(T.main(["--pendientes"], self.root), 0)
        e = json.loads((self.root / "data" / "estado.json").read_text())["scripts"]["titulares"]["recogida"]
        self.assertEqual((e["n_fallos"], e["ultima_sin_fallos"] is not None), (0, True))

    def codigo_con_fallos(self, falla):
        """Código de salida de main cuando fallan las peticiones para las que falla(args) es cierto."""
        def falso(nombre, args):
            if nombre != "titulares_de_prensa":
                return {"estudio": "e", "como_citar": "c", "fuente": "f"}
            if falla(args):
                raise RuntimeError("caído")
            return {"noticias": []}
        with mock.patch("titulares.call_tool", side_effect=falso), mock.patch("builtins.print"), mock.patch("sys.stderr"):
            return T.main([], self.root)

    def test_codigo_de_salida_segun_que_peticiones_fallan(self):
        self.assertEqual(self.codigo_con_fallos(lambda a: a.get("tema") == "economia"), 1)  # falla un tema
        self.assertEqual(self.codigo_con_fallos(lambda a: "consulta" in a), 1)  # fallan todas las palabras
        self.assertEqual(self.codigo_con_fallos(lambda a: a.get("consulta") == "paro"), 0)  # falla una palabra
        self.assertEqual(self.codigo_con_fallos(lambda a: False), 0)
        e = json.loads((self.root / "data" / "estado.json").read_text())["scripts"]["titulares"]["recogida"]
        self.assertEqual(e["n_fallos"], 0)
        self.codigo_con_fallos(lambda a: a.get("consulta") == "paro")
        e = json.loads((self.root / "data" / "estado.json").read_text())["scripts"]["titulares"]["recogida"]
        self.assertEqual((e["n_fallos"], list(e["fallos"])), (1, ["consulta paro"]))  # el fallo se anota aunque el código sea 0

    def test_fusion_no_pisa(self):
        e, nuevos = T.fusionar({"a": {"cifras": [], "motivo": "x"}}, {"a": {"cifras": [cifra()]}, "b": {"cifras": [], "motivo": "y"}})
        self.assertEqual(nuevos, ["b"])
        self.assertEqual(e["a"]["motivo"], "x")

    def test_extraer_reparte_por_fecha_y_pendientes(self):
        T.guardar(self.root / "data/titulares/candidatos/2026-12-09.json", [cand("a", "Sube un 5 %", "2026-12-09")])
        T.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("b", "Baja un 3 %"), cand("c", "Detenidos 14")])
        self.assertEqual([c["id"] for c in T.pendientes(self.root)], ["b", "c", "a"])
        txt = T.texto_pendientes(T.pendientes(self.root))
        self.assertTrue(txt.startswith("# 2026-12-10\n"))
        self.assertIn("b | M | Baja un 3 %", txt)
        self.assertEqual(T.extraer(self.root, {"a": {"cifras": [cifra()]}, "zz": {"cifras": [], "motivo": "m"}}), (1, ["zz"]))
        self.assertEqual(T.extraer(self.root, {"a": {"cifras": [], "motivo": "otro"}}), (0, []))  # no pisa
        self.assertEqual([c["id"] for c in T.pendientes(self.root)], ["b", "c"])
        self.assertEqual(T.texto_pendientes([]), "Sin pendientes.")

    def test_validar_extraccion(self):
        ok = {"cita": "c", "dato": "paro", "valor": 2.5, "unidad": "%", "tipo": "nivel", "matiz": "mas_de"}
        self.assertEqual(T.validar_extraccion({"a": {"cifras": [ok]}, "b": {"cifras": [], "motivo": "m", "categoria": "deporte"}, "c": {"cifras": [{**ok, "tipo": "otra", "valor": None}]}}), {})
        malas = {"sin_lista": {}, "sin_motivo": {"cifras": []}, "max": {"cifras": [ok] * 6}, "sin_cita": {"cifras": [{**ok, "cita": ""}]},
                 "tipo": {"cifras": [{**ok, "tipo": "x"}]}, "matiz": {"cifras": [{**ok, "matiz": "casi"}]},
                 "valor": {"cifras": [{**ok, "valor": "2"}]}, "bool": {"cifras": [{**ok, "valor": True}]}, "unidad": {"cifras": [{**ok, "unidad": 3}]},
                 "ids": {"cifras": [], "motivo": "m", "categoria": "deporte", "ids": "x"}, "sin_categoria": {"cifras": [], "motivo": "m"}, "categoria_mala": {"cifras": [], "motivo": "m", "categoria": "otra"}, "dato": {"cifras": [{**ok, "dato": 5}]}}
        r = T.validar_extraccion(malas)
        self.assertEqual(set(r), set(malas))
        self.assertIn("máximo es 5", r["max"])
        self.assertIn("deporte", r["sin_categoria"])  # el error lista las categorías válidas
        self.assertIn("sin_cifra", r["categoria_mala"])
        self.assertIn("cifra 1", r["valor"])
        self.assertEqual(list(T.validar_extraccion([1])), ["(fichero)"])

    def test_extraer_guarda_las_validas_y_sale_con_1(self):
        T.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("a", "Sube un 5 %"), cand("b", "Sube 5 %", medio="N"), cand("c", "x 3 %")])
        tanda = self.root / "t.json"
        tanda.write_text(json.dumps({"a": {"cifras": [], "motivo": "m", "categoria": "deporte", "ids": ["b"]}, "c": {"cifras": [{"cita": "x"}]}}))
        with mock.patch("sys.stderr"), mock.patch("builtins.print"):
            self.assertEqual(T.main(["--extraer", str(tanda)], self.root), 1)
        guardado = T.cargar_mapa(self.root, "extraccion")
        self.assertEqual(guardado, {"a": {"cifras": [], "motivo": "m", "categoria": "deporte"}, "b": {"cifras": [], "motivo": "m", "categoria": "deporte"}})  # `ids` aplicado y quitado

    def test_pendientes_agrupa_por_noticia(self):
        cs = [cand("a", "T1 5 %", medio="A"), cand("b", "T2 5 %", medio="B"), cand("c", "Otra 4 %")]
        cs[0]["noticia"] = cs[1]["noticia"] = "N1"
        cs[2]["noticia"] = "N2"
        txt = T.texto_pendientes(cs)
        self.assertEqual(txt.splitlines(), ["# 2026-12-10", "a | A | T1 5 %", "  + b | B | T2 5 %", "c | M | Otra 4 %"])
        self.assertIn("quedan 1 grupos más", T.texto_pendientes(cs, 1))  # el límite cuenta grupos

    def test_verificar_una_sola_vez_y_por_lotes(self):
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json",
                  {"a": {"cifras": [cifra()] * 12}, "b": {"cifras": [cifra()] * 12}, "c": {"cifras": [], "motivo": "deporte"}, "d": {"cifras": [cifra()]}})
        llamadas = []

        def falso(nombre, args):
            llamadas.append(args)
            return respuesta(["coincide"] * len(args["cifras"]))
        with mock.patch("titulares.call_tool", side_effect=falso):
            self.assertEqual(T.verificar(self.root), 0)
            self.assertEqual([len(a["cifras"]) for a in llamadas], [20, 5])  # 12 + 12 + 1 cifras, de 20 en 20
            self.assertEqual({a["fecha_del_texto"] for a in llamadas}, {"2026-12-10"})
            self.assertEqual(T.verificar(self.root), 0)
        self.assertEqual(len(llamadas), 2)
        self.assertEqual(sorted(T.cargar_mapa(self.root, "verificados")), ["a", "b", "d"])
        self.assertEqual({v["verificado_el"] for v in T.cargar_mapa(self.root, "verificados").values()},
                         {__import__("datetime").date.today().isoformat()})

    def test_verificar_no_recorta_y_marca_solo_si_esta_completo(self):
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": [cifra()] * 25}})
        resp = [respuesta(["coincide"] * 20), RuntimeError("caído")]
        with mock.patch("titulares.call_tool", side_effect=resp), mock.patch("sys.stderr"):
            self.assertEqual(T.verificar(self.root), 1)
        self.assertEqual(T.cargar_mapa(self.root, "verificados"), {})  # 20 de 25: aún no
        with mock.patch("titulares.call_tool", side_effect=[respuesta(["coincide"] * 20), respuesta(["no_coincide"] * 5)]):
            self.assertEqual(T.verificar(self.root), 0)
        self.assertEqual(len(T.cargar_mapa(self.root, "verificados")["a"]["cifras"]), 25)

    def test_verificar_respuesta_de_otro_tamano_es_fallo(self):
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": [cifra(), cifra()]}})
        with mock.patch("titulares.call_tool", return_value=respuesta(["coincide"])), mock.patch("sys.stderr"):
            self.assertEqual(T.main(["--verificar"], self.root), 1)
        self.assertEqual(T.cargar_mapa(self.root, "verificados"), {})

    def test_extraer_rechaza_ids_repetidos(self):
        T.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("a", "x 5 %"), cand("b", "y 5 %"), cand("c", "z 5 %")])
        e = {"cifras": [], "motivo": "m"}
        for tanda in ({"a": e, "b": {**e, "ids": ["a"]}}, {"a": {**e, "ids": ["b"]}, "c": {**e, "ids": ["b"]}}):
            f = self.root / "t.json"
            f.write_text(json.dumps(tanda))
            with mock.patch("sys.stderr"), mock.patch("builtins.print"):
                self.assertEqual(T.main(["--extraer", str(f)], self.root), 1)
            self.assertEqual(T.cargar_mapa(self.root, "extraccion"), {})  # no se guarda nada
        self.assertEqual(T.ids_repetidos({"a": e, "b": {**e, "ids": ["a"]}}), ["a"])
        self.assertEqual(T.ids_repetidos({"a": {**e, "ids": ["b"]}, "c": {**e, "ids": ["b"]}}), ["b"])
        self.assertEqual(T.ids_repetidos({"a": {**e, "ids": ["b"]}}), [])

    def test_verificar_fallo(self):
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": [cifra()]}})
        with mock.patch("titulares.call_tool", side_effect=RuntimeError("caído")), mock.patch("sys.stderr"):
            self.assertEqual(T.main(["--verificar"], self.root), 1)
        self.assertEqual(T.cargar_mapa(self.root, "verificados"), {})


    def test_verificar_anota_los_fallos_sin_borrar_la_recogida(self):
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": [cifra()]}})
        T.anotar(self.root, "titulares", {"recogida": {"consulta x": "fallo viejo"}}, T.datetime.date(2026, 12, 10))
        with mock.patch("titulares.call_tool", side_effect=RuntimeError("HTTP Error 403: Forbidden")), mock.patch("sys.stderr"):
            self.assertEqual(T.main(["--verificar"], self.root), 1)
        b = T.leer(self.root / "data" / "estado.json")["scripts"]["titulares"]
        self.assertEqual(b["recogida"]["fallos"], {"consulta x": "fallo viejo"})
        self.assertEqual(b["verificacion"]["n_fallos"], 1)
        self.assertIn("403", b["verificacion"]["fallos"]["2026-12-10, lote 1"])
        with mock.patch("titulares.call_tool", return_value=respuesta(["coincide"])):
            self.assertEqual(T.main(["--verificar"], self.root), 0)
        self.assertEqual(T.leer(self.root / "data" / "estado.json")["scripts"]["titulares"]["verificacion"]["n_fallos"], 0)

    def test_estado_muestra_el_bloque_de_verificacion(self):
        import estado
        self.assertIn("verificacion", estado.BLOQUES["titulares"])

    def test_lo_ya_guardado_sin_categoria_no_se_revalida(self):
        T.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("a", "Sube un 5 %"), cand("b", "Sube 6 %")])
        T.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": [], "motivo": "antiguo"}})
        self.assertEqual(T.extraer(self.root, {"b": {"cifras": [], "motivo": "m", "categoria": "suceso"}}), (1, []))
        self.assertEqual(T.cargar_mapa(self.root, "extraccion")["a"], {"cifras": [], "motivo": "antiguo"})


class Categorias(unittest.TestCase):
    def test_explicita(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "resultado deportivo", "categoria": "empresa"}), "empresa")

    def test_un_solo_match(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "Resultado deportivo"}), "deporte")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "Detenidos en una operación"}), "suceso")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "encuesta de un medio"}), "encuesta_prevision")

    def test_limite_de_palabra(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "sociedad de consumo sin indicador"}), "sin_indicador")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "obligación fiscal de la empresa"}), "empresa")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "edad de una persona"}), "sin_cifra")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "en la ciudad"}), "sin_clasificar")

    def test_extranjero_gana_a_otra_categoria(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "suceso (víctimas de un terremoto en China)"}), "extranjero")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "suceso y empresa en China"}), "sin_clasificar")  # extranjero y dos más: no se decide

    def test_palabras_completas_con_plural(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "edades de la población"}), "sin_cifra")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "fechas"}), "sin_cifra")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "sociedades y ciudades"}), "sin_clasificar")

    def test_varios_matches_sin_clasificar(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "encuesta y resultado deportivo"}), "sin_clasificar")

    def test_sin_indicador_y_sin_nada(self):
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "cifra sin indicador oficial"}), "sin_indicador")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "dato no oficial"}), "sin_indicador")
        self.assertEqual(T.categoria_de({"cifras": [], "motivo": "porque sí"}), "sin_clasificar")
        self.assertEqual(T.categoria_de({"cifras": []}), "sin_clasificar")

    def test_categorias_en_orden(self):
        self.assertEqual(list(T.CATEGORIAS)[:3], ["deporte", "suceso", "empresa"])
        self.assertEqual(T.CATEGORIAS["deporte"], "Deporte")


class Pagina(unittest.TestCase):
    def test_seccion_no_comprobable(self):
        cands = [cand("a", "Gana el equipo", fecha="2026-12-09", url="https://x/a"), cand("b", "Otro partido <b>", fecha="2026-12-11", url="javascript:x"),
                 cand("c", "Multa a una empresa", fecha="2026-12-10"), cand("d", "Cifra rara", fecha="2026-12-10"), cand("e", "Sube un 5 %", fecha="2026-12-10")]
        extr = {"a": {"cifras": [], "motivo": "x", "categoria": "deporte"}, "b": {"cifras": [], "motivo": "x", "categoria": "deporte"},
                "c": {"cifras": [], "motivo": "multa y empresa"}, "d": {"cifras": [], "motivo": "cifra sin indicador oficial"}, "e": {"cifras": [cifra()]}}
        html = T.render(cands, extr, {"e": {"cifras": [resumen("coincide"), resumen("coincide"), resumen("no_coincide")]}})
        self.assertIn('<h2 id="no-comprobable">Lo que no se puede comprobar</h2>', html)
        self.assertIn("De 5 titulares extraídos, 4 (80,0 %) no tienen ninguna cifra que se pueda cotejar con un indicador oficial.", html)
        self.assertLess(html.index("Pendientes"), html.index("no-comprobable"))
        self.assertLess(html.index("<td>Deporte</td>"), html.index("<td>Otra cifra sin indicador oficial</td>"))
        self.assertLess(html.index("<td>Otra cifra sin indicador oficial</td>"), html.index("<td>Sin clasificar</td>"))
        self.assertIn("<td>Deporte</td><td>2</td><td>Otro partido &lt;b&gt;</td>", html)  # el ejemplo es el más reciente y no se enlaza si no es http(s)
        self.assertNotIn("Sucesos y tribunales</td>", html)  # sin filas a cero
        self.assertIn("Sin clasificar: extraídos antes de que la categoría fuera obligatoria (23-12-2026), con un motivo que mezcla varias razones. Se mantienen así porque el motivo no dice cuál de esas razones corresponde a cada titular.", html)
        self.assertIn("Sirve para ajustar el filtro que elige los candidatos.", html)
        self.assertIn("<td>coincide</td><td>2</td></tr><tr><td>no_coincide</td><td>1</td>", html)  # por orden de número

    def test_ejemplo_con_enlace(self):
        html = T.render([cand("a", "Gana el equipo", url="https://x/a")], {"a": {"cifras": [], "motivo": "m", "categoria": "deporte"}}, {})
        self.assertIn('<a href="https://x/a">Gana el equipo</a>', html)

    def test_sin_extracciones_no_hay_seccion(self):
        self.assertNotIn("no-comprobable", T.render([], {}, {}))

    def test_recuento_y_escapado(self):
        cands = [cand("a", "Sube <b>5 %", medio="A<"), cand("b", "Baja 3 %", medio="A<"), cand("c", "Otro 2 %", medio="B", orient=None), cand("d", "Pend 1 %")]
        extr = {"a": {"cifras": [cifra()]}, "b": {"cifras": [cifra()]}, "c": {"cifras": [cifra()]}}
        verif = {"a": {"cifras": [resumen("coincide"), resumen("no_coincide")]}, "b": {"cifras": [resumen("no_comprobable")]}, "c": {"cifras": [resumen("coincide")]}}
        rec = T.recuento_por_medio(cands, verif)
        self.assertEqual((rec["A<"]["titulares"], rec["A<"]["coincide"], rec["A<"]["no_coincide"], rec["A<"]["no_comprobable"]), (2, 1, 1, 1))
        self.assertEqual(rec["B"]["titulares"], 1)
        html = T.render(cands, extr, verif)
        self.assertIn("A&lt;", html)
        self.assertNotIn("<b>5", html)
        self.assertIn("Candidatos sin extraer: 1", html)
        self.assertIn("pueden estar mal interpretadas", html)
        self.assertIn('<a href="../">Inicio</a>', html)
        self.assertNotIn('href="/', html)
        self.assertIn("CC BY 4.0", html)

    def test_solo_enlaza_http(self):
        cands = [cand("a", "Bueno 5 %", url="https://ok/x"), cand("b", "Malo 5 %", url="javascript:alert(1)")]
        verif = {i: {"cifras": [resumen("coincide")]} for i in "ab"}
        html = T.render(cands, {}, verif)
        self.assertIn('<a href="https://ok/x">Bueno 5 %</a>', html)
        self.assertNotIn("javascript", html)
        self.assertIn("<td>Malo 5 %</td>", html)

    def test_cita_del_cis_la_da_la_tool(self):
        self.assertNotIn("3511", T.render([], {}, {}))
        self.assertIn("estudio X &lt;1&gt;", T.render([], {}, {}, "estudio X <1>"))

    def test_vacia(self):
        self.assertIn("Todavía no hay titulares verificados", T.render([], {}, {}))


def resumen(v):
    return {"cita": "c", "veredicto": v, "veredicto_texto": v, "explicacion": "e", "dato": "d", "enlace": None}


if __name__ == "__main__":
    unittest.main()
