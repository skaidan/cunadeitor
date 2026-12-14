import re
import datetime
import json
import pathlib
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

import bolsillo as B
import feed as F
import legislatura as L

HOY = datetime.date(2026, 12, 14)
NS = {"a": "http://www.w3.org/2005/Atom"}
BASE = {"euribor-12m": {"valor": 3.239, "periodo": "2026-10"}, "precio-vivienda-m2": {"valor": 2355, "periodo": "2026-Q2"},
        "salario-medio": {"valor": 29540, "periodo": "2024"}}
SERIE_SMI = [["2023-11", 1080], ["2024-11", 1134], ["2025-11", 1184], ["2026-11", 1221], ["2026-12", 1221]]
IND = {"euribor-12m": {"valor": 3.3139048, "periodo": "2026-11"}, "precio-vivienda-m2": {"valor": 2355, "periodo": "2026-Q2"},
       "salario-medio": {"valor": 29540.26, "periodo": "2024"}, "salario-minimo": {"valor": 1221, "periodo": "2026-12", "serie": SERIE_SMI}}


def escribir(root, ruta, datos):
    p = root / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos), encoding="utf-8")


def h(clave, grupo, pct, dif=-0.1):
    return {"grupo": grupo, "clave": clave, "inflacion_pct": pct, "texto": f"{pct} %", "diferencia_con_el_ipc_puntos": dif,
            "hogares_en_la_muestra": 100, "gasto_medio_al_mes_euros": 2000.5}


def hogares(periodo="octubre de 2026", pct=4.8, vacia=None, nombre="Pareja con dos hijos"):
    r = {"periodo": periodo, "ipc_oficial": {"inflacion_pct": 4.9, "texto": "4,9 %"}, "todos_los_hogares_con_este_calculo": h("todos", "Todos los hogares", pct),
         "segun_la_renta": [h("q1", "El 20 % con menos renta", pct)] + [h(f"q{i}", f"Quintil {i}", pct) for i in range(2, 6)],
         "segun_la_edad_de_quien_mas_aporta": [h("menos-30", "Menos de 30 años", pct)] + [h(f"e{i}", f"Edad {i}", pct) for i in range(2, 5)],
         "segun_el_tipo_de_hogar": [h("pareja-2-hijos", nombre, pct)] + [h(f"t{i}", f"Tipo {i}", pct) for i in range(2, 9)],
         "segun_la_vivienda": [h("alquiler", "De alquiler", pct - 0.5)] + [h(f"v{i}", f"Vivienda {i}", pct) for i in range(2, 5)],
         "aviso": "Cálculo propio de ¿Cómo va España?, no una estadística oficial. Dilo siempre como cálculo propio y da el IPC oficial al lado."}
    if vacia:
        r[vacia] = []
    return r


def rota(**cambios):
    """Una respuesta de inflacion_por_hogar con cambios: clave -> valor, o «seccion.i.campo» -> valor."""
    r = hogares()
    for k, v in cambios.items():
        ruta = k.split("__")
        d = r
        for paso in ruta[:-1]:
            d = d[int(paso)] if paso.isdigit() else d[paso]
        ultimo = int(ruta[-1]) if ruta[-1].isdigit() else ruta[-1]
        if v is ...:
            d.pop(ultimo)
        else:
            d[ultimo] = v
    return r


def mapa(periodo="octubre de 2026", n=19, pct=4.9):
    return {"periodo": periodo, "espana": {"inflacion_pct": pct, "texto": f"{pct} %"}, "comunidades": [{"comunidad": f"Comunidad {i}", "inflacion_pct": pct + i / 10} for i in range(n)]}


def falso(periodo="octubre de 2026", pct=4.8, hasta="noviembre de 2026", cuota="818 €", anos=7.2, desde_vida=None, **fallos):
    """call_tool simulado; fallos: nombre de herramienta (o calculo) -> excepción."""
    llamadas = []

    def call(nombre, args):
        llamadas.append((nombre, args))
        clave = args.get("tema") or args.get("calculo") or nombre
        if clave in fallos:
            raise fallos[clave]
        if clave == "inflacion_por_hogar":
            return hogares(periodo, pct)
        if clave == "mapa_de_la_inflacion":
            return mapa(periodo)
        if clave == "lo_que_ha_subido_la_vida":
            return {"desde": desde_vida or f"noviembre de {args['desde_ano']}", "hasta": hasta, "subida_de_los_precios": "26,6 %",
                    "resultado": f"1.000 € de {args['desde_ano']} equivalen a 1.266 €.", "estado_del_ultimo_ipc": "avance", "aviso": "El IPC de noviembre es un avance."}
        if clave == "sueldo_frente_a_precios":
            return {"desde": f"noviembre de {args['desde_ano']}", "hasta": hasta, "poder_de_compra": "+3,0 %", "resultado": "El sueldo ha subido un 13,1 %.",
                    "estado_del_ultimo_ipc": "avance", "aviso": "Avance."}
        if clave == "cuota_hipoteca":
            assert (args["importe"], args["anos"], args["diferencial"]) == (150000, 25, 1.0), args
            return {"cuota_al_mes": cuota}
        if clave == "anos_de_sueldo_para_un_piso":
            assert args["metros"] == 90, args
            return {"anos_de_sueldo": anos}
        raise AssertionError(nombre)
    call.llamadas = llamadas
    return call


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        escribir(self.root, "data/legislatura/linea-base.json", BASE)
        escribir(self.root, "data/2026-12-14/indicadores.json", IND)

    def ejecutar(self, call, hoy=HOY):
        with mock.patch("bolsillo.call_tool", call):
            return B.main(self.root, hoy)

    def pagina(self):
        return (self.root / "site" / "bolsillo.html").read_text(encoding="utf-8")

    def copias(self):
        return sorted(p.parent.name for p in (self.root / "data").glob("????-??-??/bolsillo.json"))

    def estado(self, bloque):
        return L.leer(self.root / "data" / "estado.json")["scripts"]["bolsillo"][bloque]


class Formulas(unittest.TestCase):
    def test_cuota_de_la_hipoteca(self):
        self.assertEqual(round(B.cuota(150000, 25, 4.314)), 818)
        self.assertEqual(round(B.cuota(150000, 25, 0)), 500)

    def test_anos_de_sueldo_del_piso(self):
        self.assertEqual(round(B.anos_de_sueldo(90, 2355, 29540), 1), 7.2)

    def test_periodos_y_meses(self):
        self.assertEqual(B.periodo_es("2026-11"), "noviembre de 2026")
        self.assertEqual(B.periodo_es("2026-Q2"), "segundo trimestre de 2026")
        self.assertEqual(B.periodo_es("2024"), "2024")
        self.assertEqual(B.mes_anyo("noviembre de 2026"), (2026, 11))
        self.assertIsNone(B.mes_anyo("2026"))

    def test_smi_en_el_mes_pedido(self):
        self.assertEqual(B.smi_en(IND, 2023, 11), 1080)
        self.assertEqual(B.smi_en(IND, 2026, 11), 1221)
        self.assertIsNone(B.smi_en(IND, 2022, 11))
        self.assertIsNone(B.smi_en({}, 2023, 11))


class Recogida(Base):
    def test_primera_vez_guarda_base_y_copia_y_pagina(self):
        call = falso()
        self.ejecutar(call)
        self.assertEqual(self.copias(), ["2026-12-14"])
        base = L.leer(self.root / "data/legislatura/bolsillo-base.json")
        self.assertEqual(base["hogares"]["recogido"], "2026-12-14")
        self.assertEqual(len(base["comunidades"]["comunidades"]), 19)
        self.assertEqual(len(call.llamadas), 7)
        html = self.pagina()
        self.assertIn("Todavía no hay un mes nuevo", html)
        self.assertIn("4,8 %", html)
        self.assertIn("818 €", html)
        self.assertIn("7,2", html)
        self.assertNotIn("class=\"peor\"", html)
        self.assertEqual(self.estado("hogares")["n_fallos"], 0)

    def test_segunda_ejecucion_del_dia_no_pide_ni_cambia_data(self):
        self.ejecutar(falso())
        antes = {p: p.read_bytes() for p in (self.root / "data").rglob("*") if p.is_file()}
        call = falso()
        self.ejecutar(call)
        self.assertEqual(call.llamadas, [])
        self.assertEqual(antes, {p: p.read_bytes() for p in (self.root / "data").rglob("*") if p.is_file()})

    def test_sin_cambios_otro_dia_no_hay_copia_nueva(self):
        self.ejecutar(falso())
        self.ejecutar(falso(), datetime.date(2026, 12, 15))
        self.assertEqual(self.copias(), ["2026-12-14"])

    def test_mes_nuevo_hay_copia_y_entrada_en_el_feed(self):
        self.ejecutar(falso())
        self.ejecutar(falso(periodo="noviembre de 2026", pct=5.0), datetime.date(2026, 12, 16))
        self.assertEqual(self.copias(), ["2026-12-14", "2026-12-16"])
        es = F.entradas_bolsillo(self.root)
        self.assertEqual(len(es), 1)
        self.assertEqual(es[0]["fecha"], "2026-12-16")
        self.assertIn("4,8 % → 5,0 %", es[0]["html"])
        self.assertIn("De alquiler: 4,3 % → 4,5 %", es[0]["html"])
        self.assertIn("IPC oficial (INE): 4,9 % → 4,9 %", es[0]["html"])
        self.assertIn("octubre de 2026", es[0]["html"])
        self.assertNotIn("Todavía no hay un mes nuevo", self.pagina().split("id=\"comunidades\"")[0].split("id=\"hogares\"")[1])
        ET.fromstring(F.render(es, datetime.date(2026, 12, 16)))

    def test_el_primer_mes_distinto_de_la_base_tambien_cuenta(self):
        self.ejecutar(falso())
        base = L.leer(self.root / "data/legislatura/bolsillo-base.json")
        base["hogares"]["periodo"] = "septiembre de 2026"
        L.guardar(self.root / "data/legislatura/bolsillo-base.json", base)
        self.assertEqual(len(F.entradas_bolsillo(self.root)), 1)

    def test_seccion_vacia_no_se_guarda(self):
        for clave in ("segun_la_renta", "segun_la_vivienda"):
            with self.assertRaises(B.RespuestaInvalida):
                with mock.patch("bolsillo.call_tool", lambda n, a, c=clave: hogares(vacia=c)):
                    B.pedir_hogares()
        self.ejecutar(falso(inflacion_por_hogar=B.RespuestaInvalida("la sección «segun_la_renta» viene vacía")))
        self.assertNotIn("hogares", L.leer(self.root / "data/legislatura/bolsillo-base.json"))
        self.assertEqual(self.estado("hogares")["n_fallos"], 1)
        self.assertNotIn("class=\"peor\"", self.pagina())

    def test_comunidades_incompletas_no_se_guardan(self):
        with mock.patch("bolsillo.call_tool", lambda n, a: mapa(n=18)):
            with self.assertRaises(B.RespuestaInvalida):
                B.pedir_comunidades()

    def test_vida_con_meses_distintos_es_fallo(self):
        self.ejecutar(falso(desde_vida="octubre de 2019"))
        self.assertEqual(self.estado("vida")["n_fallos"], 2)
        self.assertIn("Todavía no hay datos", self.pagina().split("id=\"vida\"")[1])
        self.assertNotIn("sueldo", L.leer(self.root / "data" / "2026-12-14" / "bolsillo.json"))

    def test_smi_de_la_serie_en_el_mes_de_la_vida(self):
        call = falso()
        self.ejecutar(call)
        args = next(a for n, a in call.llamadas if a.get("calculo") == "sueldo_frente_a_precios")
        self.assertEqual((args["desde_ano"], args["sueldo_entonces"], args["sueldo_ahora"]), (2023, 1080, 1221))
        self.assertIn("1.080 €", self.pagina())
        self.assertIn("14 pagas", self.pagina())

    def test_si_la_serie_no_llega_se_omite_el_bloque_sin_llamar(self):
        escribir(self.root, "data/2026-12-14/indicadores.json", {**IND, "salario-minimo": {"serie": [["2024-11", 1134]]}})
        call = falso()
        self.ejecutar(call)
        self.assertFalse([a for n, a in call.llamadas if a.get("calculo") == "sueldo_frente_a_precios"])
        self.assertNotIn("id=\"sueldo\"", self.pagina())

    def test_mes_de_partida_distinto_al_pedido_es_fallo(self):
        def call(n, a):
            r = falso()(n, a)
            return {**r, "desde": "octubre de 2023"} if a.get("calculo") == "sueldo_frente_a_precios" else r
        self.ejecutar(call)
        self.assertEqual(self.estado("sueldo")["n_fallos"], 1)
        self.assertNotIn("id=\"sueldo\"", self.pagina())

    def test_vivienda_base_y_ahora_con_la_formula_propia(self):
        self.ejecutar(falso())
        v = L.leer(self.root / "data" / "2026-12-14" / "bolsillo.json")["vivienda"]
        self.assertEqual(round(v["cuota"]["base"]["cuota"]), 812)
        self.assertEqual(round(v["cuota"]["ahora"]["cuota"]), 818)
        self.assertEqual(round(v["piso"]["ahora"]["anos"], 1), 7.2)
        self.assertIn("Mezcla periodos", self.pagina())

    def test_discrepancia_con_la_calculadora_no_publica_el_ahora(self):
        self.ejecutar(falso(cuota="900 €", anos=9.0))
        self.assertEqual(self.estado("vivienda")["n_fallos"], 2)
        html = self.pagina().split("id=\"vivienda\"")[1]
        self.assertEqual(html.count("No se publica"), 2)
        self.assertNotIn("818 €", html)
        self.assertIn("812 €", html)  # la base sí

    def test_redondeo_de_la_calculadora_no_es_discrepancia(self):
        self.ejecutar(falso(cuota="819 €", anos=7.18))
        self.assertEqual(self.estado("vivienda")["n_fallos"], 0)

    def test_fallo_del_mcp_con_copia_anterior_usa_la_copia_y_lo_dice(self):
        self.ejecutar(falso())
        mal = RuntimeError('datos_a_fondo: {"error":"caído"}')
        call = falso(periodo="noviembre de 2026", inflacion_por_hogar=mal, mapa_de_la_inflacion=mal)
        self.ejecutar(call, datetime.date(2026, 12, 16))
        self.assertEqual(self.estado("hogares")["n_fallos"], 1)
        self.assertEqual(self.estado("hogares")["ultima_sin_fallos"], "2026-12-14")
        self.assertEqual(self.copias(), ["2026-12-14"])
        html = self.pagina()
        self.assertIn("No se ha podido actualizar hoy", html)
        self.assertIn("14-12-2026", html)
        self.assertIn("4,8 %", html)
        self.assertEqual(F.entradas_bolsillo(self.root), [])

    def test_fallo_sin_copia_anterior_no_rompe(self):
        mal = RuntimeError("caído")
        self.ejecutar(falso(inflacion_por_hogar=mal, mapa_de_la_inflacion=mal, cuota_hipoteca=mal, anos_de_sueldo_para_un_piso=mal))
        self.assertIn("Todavía no hay datos", self.pagina())
        self.assertEqual(self.estado("vivienda")["n_fallos"], 2)

    def test_escapa_el_html(self):
        with mock.patch("bolsillo.call_tool", lambda n, a: hogares(nombre="<script>x</script>") if a.get("tema") == "inflacion_por_hogar" else falso()(n, a)):
            B.main(self.root, HOY)
        html = self.pagina()
        self.assertNotIn("<script>x", html)
        self.assertIn("&lt;script&gt;x", html)

    def test_sin_valorar_ni_colores(self):
        self.ejecutar(falso())
        html = re.sub(r"<style>.*?</style>", "", self.pagina(), flags=re.S)  # el estilo común sí lleva color en los enlaces
        for palabra in ("class=\"mejor\"", "class=\"peor\"", "color:"):
            self.assertNotIn(palabra, html)

    def test_quita_las_frases_dilo_del_aviso_al_mostrar_pero_no_al_guardar(self):
        aviso = "Cálculo propio. Dilo siempre como cálculo propio y da el IPC oficial al lado. Otra frase."
        self.assertEqual(B.sin_instrucciones(aviso), "Cálculo propio. Otra frase.")
        self.assertEqual(B.sin_instrucciones("Cálculo propio. Dilo así"), "Cálculo propio.")
        self.assertEqual(B.sin_instrucciones("Cálculo propio."), "Cálculo propio.")
        self.ejecutar(falso())
        self.assertNotIn("Dilo", self.pagina())

    def test_aclaracion_sobre_tu_inflacion(self):
        self.ejecutar(falso())
        html = self.pagina()
        for texto in ("https://comovaespana.es/inflacion/#tu-inflacion", "13 grupos", "45 subgrupos", "4,3 %", "5,3 %", "14-12-2026"):
            self.assertIn(texto, html)

    def test_datos_raros_de_hogares_no_se_guardan_ni_rompen_main(self):
        raros = [dict(inflacion_pct=None), dict(inflacion_pct="4,8"), dict(inflacion_pct=True), dict(inflacion_pct=float("nan")),
                 dict(inflacion_pct=float("inf")), dict(inflacion_pct=...), dict(texto=""), dict(texto=None), dict(clave=""), dict(grupo=3),
                 dict(diferencia_con_el_ipc_puntos=None), dict(gasto_medio_al_mes_euros="2.000")]
        for campos in raros:
            for ruta in ("todos_los_hogares_con_este_calculo", "segun_la_renta__0", "segun_la_vivienda__3"):
                cambios = {f"{ruta}__{k}": v for k, v in campos.items()}
                with self.subTest(ruta=ruta, campos=campos), mock.patch("bolsillo.call_tool", lambda n, a, c=cambios: rota(**c)):
                    with self.assertRaises(B.RespuestaInvalida):
                        B.pedir_hogares()
        for cambios in (dict(periodo=None), dict(periodo=""), dict(aviso=3), dict(ipc_oficial=None), dict(ipc_oficial__inflacion_pct="4,9"),
                        dict(ipc_oficial__texto=...), dict(todos_los_hogares_con_este_calculo=None), dict(segun_la_renta=None), dict(segun_la_renta="x"),
                        dict(segun_la_renta__0=None), dict(segun_la_renta__1__clave="q1")):
            with self.subTest(cambios=cambios), mock.patch("bolsillo.call_tool", lambda n, a, c=cambios: rota(**c)):
                with self.assertRaises(B.RespuestaInvalida):
                    B.pedir_hogares()
        self.ejecutar(lambda n, a: rota(segun_la_renta__0__inflacion_pct=None) if a.get("tema") == "inflacion_por_hogar" else falso()(n, a))
        self.assertFalse((self.root / "data/legislatura/bolsillo-base.json").exists() and "hogares" in L.leer(self.root / "data/legislatura/bolsillo-base.json"))
        self.assertEqual(self.estado("hogares")["n_fallos"], 1)

    def test_datos_raros_de_comunidades_no_se_guardan(self):
        def con(**c):
            r = mapa()
            r.update(c)
            return r
        malos = [con(periodo=None), con(espana=None), con(espana={"inflacion_pct": "4,9", "texto": "x"}), con(espana={"inflacion_pct": 4.9}),
                 con(comunidades=None), con(comunidades=mapa()["comunidades"][:18])]
        c = mapa()["comunidades"]
        malos += [con(comunidades=[{**c[0], "inflacion_pct": None}] + c[1:]), con(comunidades=[{**c[0], "inflacion_pct": True}] + c[1:]),
                  con(comunidades=[{**c[0], "comunidad": ""}] + c[1:]), con(comunidades=[{"comunidad": c[0]["comunidad"], "inflacion_pct": 1}] + c[:18]),
                  con(comunidades=[c[0]] + [c[0]] * 18), con(comunidades=[None] + c[1:])]
        for r in malos:
            with self.subTest(r=str(r)[:80]), mock.patch("bolsillo.call_tool", lambda n, a, r=r: r):
                with self.assertRaises(B.RespuestaInvalida):
                    B.pedir_comunidades()

    def test_secciones_incompletas_el_primer_dia_no_fijan_base_y_despues_conservan_la_copia(self):
        corta = hogares()
        corta["segun_el_tipo_de_hogar"] = corta["segun_el_tipo_de_hogar"][:-1]
        self.ejecutar(lambda n, a: corta if a.get("tema") == "inflacion_por_hogar" else falso()(n, a))
        base = L.leer(self.root / "data/legislatura/bolsillo-base.json")
        self.assertNotIn("hogares", base)
        self.assertIn("comunidades", base)
        self.ejecutar(falso(), datetime.date(2026, 12, 15))
        self.assertEqual(L.leer(self.root / "data/legislatura/bolsillo-base.json")["hogares"]["recogido"], "2026-12-15")
        con_mas = hogares(periodo="noviembre de 2026")
        con_mas["segun_la_renta"].append(h("q6", "Quintil 6", 4.8))  # el INE cambia los grupos
        self.ejecutar(lambda n, a: con_mas if a.get("tema") == "inflacion_por_hogar" else falso(periodo="noviembre de 2026")(n, a), datetime.date(2026, 12, 16))
        self.assertEqual(self.estado("hogares")["n_fallos"], 1)
        self.assertEqual(F.entradas_bolsillo(self.root), [])
        html = self.pagina()
        self.assertIn("No se ha podido actualizar hoy", html)
        self.assertIn("octubre de 2026", html.split("id=\"hogares\"")[1][:60])

    def test_recogido_por_bloque_no_genera_copia_nueva(self):
        self.ejecutar(falso())
        self.ejecutar(falso(), datetime.date(2026, 12, 20))
        self.assertEqual(self.copias(), ["2026-12-14"])
        d = L.leer(self.root / "data/2026-12-14/bolsillo.json")
        self.assertEqual(d["hogares"]["recogido"], "2026-12-14")
        self.assertEqual(d["vida"]["2019"]["recogido"], "2026-12-14")
        self.assertEqual(d["sueldo"]["recogido"], "2026-12-14")
        self.assertEqual(d["vivienda"]["cuota"]["ahora"]["recogido"], "2026-12-14")
        self.assertIn("cálculo del MCP del 14-12-2026", self.pagina())
        # un cambio en un bloque no cambia la fecha de los demás
        self.ejecutar(falso(periodo="noviembre de 2026"), datetime.date(2026, 12, 21))
        d = L.leer(self.root / "data/2026-12-21/bolsillo.json")
        self.assertEqual(d["hogares"]["recogido"], "2026-12-21")
        self.assertEqual(d["vida"]["2019"]["recogido"], "2026-12-14")

    def test_discrepancia_con_valor_previo_conserva_el_ultimo_ahora_cotejado(self):
        self.ejecutar(falso())
        self.ejecutar(falso(cuota="900 €", anos=9.0), datetime.date(2026, 12, 15))
        self.assertEqual(self.estado("vivienda")["n_fallos"], 2)
        v = L.leer(self.root / "data/2026-12-14/bolsillo.json")["vivienda"]
        html = self.pagina().split("id=\"vivienda\"")[1]
        self.assertNotIn("No se publica", html)
        self.assertIn("se muestra el último «ahora» cotejado, del 14-12-2026", html)
        self.assertIn("(cotejado el 14-12-2026)", html)
        self.assertIn("818 €", html)
        self.assertEqual(self.copias(), ["2026-12-14"])
        self.assertEqual(v["cuota"]["ahora"]["recogido"], "2026-12-14")

    def test_discrepancia_sin_valor_previo_no_publica_el_ahora(self):
        self.ejecutar(falso(cuota="900 €"))
        html = self.pagina().split("id=\"vivienda\"")[1]
        self.assertEqual(html.count("No se publica"), 1)
        self.assertIn("no hay un «ahora» cotejado anterior", html)

    def test_si_falla_la_vida_de_partida_el_sueldo_es_fallo_anotado(self):
        self.ejecutar(falso(lo_que_ha_subido_la_vida=RuntimeError("caído")))
        self.assertEqual(self.estado("vida")["n_fallos"], 2)
        self.assertEqual(L.leer(self.root / "data/estado.json")["scripts"]["bolsillo"]["sueldo"]["fallos"], {"sueldo_frente_a_precios": "falta el IPC de partida"})

    def test_el_periodo_del_salario_medio_sale_del_dato_guardado(self):
        escribir(self.root, "data/2026-12-14/indicadores.json", {**IND, "salario-medio": {"valor": 30000, "periodo": "2025"}})
        self.ejecutar(falso(anos=7.1))
        html = self.pagina()
        self.assertIn("su último dato guardado es de 2025", html)
        self.assertIn("de 2025.", html)
        self.assertNotIn("2024", html.split("id=\"sueldo\"")[1].split("id=\"vivienda\"")[0])

    def test_calculadoras_con_argumentos_explicitos(self):
        call = falso()
        self.ejecutar(call)
        args = {a["calculo"]: a for n, a in call.llamadas if n == "calculadoras"}
        self.assertEqual(args["lo_que_ha_subido_la_vida"]["importe"], 1000)
        self.assertEqual((args["cuota_hipoteca"]["importe"], args["cuota_hipoteca"]["anos"], args["cuota_hipoteca"]["diferencial"]), (150000, 25, 1.0))
        self.assertEqual(args["anos_de_sueldo_para_un_piso"], {"calculo": "anos_de_sueldo_para_un_piso", "metros": 90})

    def test_estado_y_feed_conocen_el_bolsillo(self):
        import estado
        self.assertIn("bolsillo", estado.BLOQUES)
        self.assertEqual(set(estado.BLOQUES["bolsillo"]), set(B.BLOQUES))
        self.assertIn(("bolsillo", "El bolsillo"), estado.COPIAS)
        self.assertIn("bolsillo", estado.SOLO_SI_CAMBIA)


if __name__ == "__main__":
    unittest.main()
