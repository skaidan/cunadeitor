import csv
from decimal import Decimal
import datetime
import io
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import comparar
import desgloses as D
import legislatura as L
import municipios as M

B = {"periodo": "2026-Q2", "valor": 10.0}


def a(periodo, valor):
    return {"periodo": periodo, "valor": valor}


class T(unittest.TestCase):
    def test_valorar(self):
        v = L.valorar
        self.assertEqual(v(B, a("2026-Q2", 9), "baja", 2), "sin_dato_nuevo")
        self.assertEqual(v(B, a("2026-Q3", 10.004), "baja", 2), "sin_cambio")
        self.assertEqual(v(B, a("2026-Q3", 9), None, 2), "sin_valorar")
        self.assertEqual(v(B, a("2026-Q3", 9), "baja", 2), "mejor")
        self.assertEqual(v(B, a("2026-Q3", 11), "baja", 2), "peor")
        self.assertEqual(v(B, a("2026-Q3", 11), "sube", 2), "mejor")
        self.assertEqual(v(B, a("2026-Q3", 9), "sube", 2), "peor")

    def test_redondeo_coherente_entre_cambio_y_valorar(self):
        b = {"periodo": "2026-Q2", "valor": 84.0, "decimales": 1, "unidad": "años"}
        s = a("2026-Q3", 84.05)
        self.assertEqual(L.cambio(b, s), "+0,1 años")  # 84,0 → 84,1: la coma flotante daba +0,0
        self.assertEqual(L.valorar(b, s, "sube", 1), "mejor")
        self.assertEqual(L.cambio({**b, "valor": 84.05}, {**s, "valor": 84.0}), "-0,1 años")  # lejos del cero
        self.assertEqual(str(L.redondear(2.675, 2)), "2.68")

    def test_anotar_conserva_ultima_sin_fallos_y_otros_scripts(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            L.anotar(d, "otro", {"x": {}}, datetime.date(2026, 12, 1))
            L.anotar(d, "leg", {"a": {}, "b": {"k": "m"}}, datetime.date(2026, 12, 10))
            L.anotar(d, "leg", {"a": {"k": "caído"}, "b": {}}, datetime.date(2026, 12, 11))
            e = json.loads((d / "data" / "estado.json").read_text())["scripts"]
            self.assertEqual(e["leg"]["a"], {"ultima_ejecucion": "2026-12-11", "ultima_sin_fallos": "2026-12-10", "n_fallos": 1, "fallos": {"k": "caído"}})
            self.assertEqual(e["leg"]["b"]["ultima_sin_fallos"], "2026-12-11")
            self.assertEqual(e["otro"]["x"]["ultima_ejecucion"], "2026-12-01")
            L.anotar(d, "leg", {"c": {"k": "m"}}, datetime.date(2026, 12, 11))  # nunca sin fallos
            L.anotar(d, "leg", {"c": {f"k{i}": "m" for i in range(30)}}, datetime.date(2026, 12, 12))
            c = json.loads((d / "data" / "estado.json").read_text())["scripts"]["leg"]["c"]
            self.assertEqual((c["ultima_sin_fallos"], c["n_fallos"], len(c["fallos"])), (None, 30, 20))

    def test_valorar_neutral_y_decimales(self):
        self.assertEqual(L.valorar(B, a("2026-Q3", 9), "ni una cosa ni otra (indicador neutral)", 2), "sin_valorar")
        self.assertEqual(L.valorar(B, a("2026-Q3", 9), "", 2), "sin_valorar")

    def test_base_reintenta_con_la_fecha_del_error(self):
        err = RuntimeError('consultar_indicador: {"error":"El historial de «X» empieza el 2026-11-30: no"}')
        with mock.patch("legislatura.call_tool", side_effect=[err, {"ok": 1}]) as m:
            self.assertEqual(L.consultar_base("x"), ("2026-11-30", {"ok": 1}))
        self.assertEqual(m.call_args.args[1]["publicado_el"], "2026-11-30")

    def test_base_rechaza_fecha_fuera_de_margen(self):
        err = RuntimeError("El historial de «X» empieza el 2026-12-20")
        with mock.patch("legislatura.call_tool", side_effect=[err]) as m:
            with self.assertRaises(RuntimeError):
                L.consultar_base("x")
        self.assertEqual(m.call_count, 1)

    def test_historial_posterior_al_margen_es_sinbase_definitivo(self):
        err = RuntimeError("consultar_indicador: El historial de «X» empieza el 2026-12-20")
        with mock.patch("legislatura.call_tool", side_effect=[err]):
            with self.assertRaises(L.SinBase) as c:
                L.consultar_base("x")
        self.assertEqual(c.exception.desde, "2026-12-20")
        # el último día del margen sigue valiendo
        err = RuntimeError(f"El historial de «X» empieza el {L.BASE_LIMITE}")
        with mock.patch("legislatura.call_tool", side_effect=[err, {"ok": 1}]):
            self.assertEqual(L.consultar_base("x"), (L.BASE_LIMITE, {"ok": 1}))

    def test_completar_fija_sin_base_una_vez_y_no_la_cuenta_como_fallo(self):
        def fetch(k):
            llamadas.append(k)
            if k.startswith("n"):
                raise L.SinBase("2026-12-20")
            if k == "t":
                raise RuntimeError("HTTP Error 502: Bad Gateway")
            return {"valor": 1}
        with tempfile.TemporaryDirectory() as d:
            p, sb = pathlib.Path(d) / "linea-base.json", pathlib.Path(d) / "sin-base.json"
            llamadas = []
            datos, fallos = L.completar(p, ["a", "n1", "n2", "t"], fetch, sin_base=sb)
            self.assertEqual((sorted(datos), sorted(fallos), llamadas), (["a"], ["t"], ["a", "n1", "n2", "t"]))  # n1 y n2 no son fallo
            self.assertEqual(json.loads(sb.read_text()), {"n1": "2026-12-20", "n2": "2026-12-20"})
            # segundo día: no se piden los sin base; el fallo pasajero sí se reintenta
            llamadas.clear()
            datos, fallos = L.completar(p, ["a", "n1", "n2", "t"], fetch, sin_base=sb)
            self.assertEqual((llamadas, sorted(fallos)), (["t"], ["t"]))
            # solo se añaden ids: lo ya guardado se conserva aunque ya no esté en el catálogo
            L.completar(p, ["a", "n3", "t"], fetch, sin_base=sb)
            self.assertEqual(sorted(json.loads(sb.read_text())), ["n1", "n2", "n3"])

    def test_sin_base_definitiva_en_la_pagina_con_recuento_y_sin_lista(self):
        h = L.render_sin_base_definitiva(3100)
        self.assertIn("3.100 indicadores tienen un historial que empieza después del 6-12-2026: se muestran con su dato actual, sin línea base ni valoración.", h)
        self.assertNotIn("<li>", h)
        self.assertEqual(L.render_sin_base_definitiva(0), "")

    def test_no_sobrescribe_linea_base(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "linea-base.json"
            p.write_text(json.dumps({"a": {"valor": 1}}))
            datos, fallos = L.completar(p, ["a", "b", "c"], lambda k: {"valor": 2} if k == "b" else 1 / 0)
            self.assertEqual(datos["a"], {"valor": 1})
            self.assertEqual(json.loads(p.read_text()), {"a": {"valor": 1}, "b": {"valor": 2}})
            self.assertEqual(list(fallos), ["c"])

    def test_sparkline(self):
        S = [["2026-Q1", 5], ["2026-Q2", 6], ["2026-Q3", 5]]
        self.assertEqual(L.sparkline([], "2026-Q3", "x"), "")
        self.assertEqual(L.sparkline(S[:2], "2026-Q2", "x"), "")
        self.assertEqual(L.sparkline([["a", None], ["b", 1], ["c", 2]], None, "x"), "")  # los None no cuentan
        svg = L.sparkline(S, "2026-Q2", "x")
        self.assertIn('role="img"', svg)
        self.assertIn("Evolución de x: 2026-Q1 5 → 2026-Q3 5", svg)
        self.assertEqual(svg.count("<polyline"), 1)  # sin media UE
        self.assertIn("<line", svg)  # línea base
        self.assertNotIn("<line", L.sparkline(S, "2020", "x"))  # base anterior a toda la serie
        self.assertIn("<line", L.sparkline(S, "2026-Q2-b", "x"))  # sin coincidencia exacta: el último punto <= base
        self.assertIn("Evolución de x: 2026-Q1 5,00 → 2026-Q3 5,00", L.sparkline([["2026-Q1", 5], ["2026-Q2", 6], ["2026-Q3", 5]], None, "x", 2))
        ue = L.sparkline([[p, v, v + 1] for p, v in S], None, "x")
        self.assertEqual(ue.count("<polyline"), 2)
        self.assertIn("stroke-dasharray", ue)
        self.assertEqual(L.sparkline([["a", 1, None], ["b", 2, None], ["c", 3, None], ["d", None, 4]], None, "x").count("<polyline"), 1)
        self.assertIn('aria-label="Evolución de &lt;b&gt; &quot;q&quot;', L.sparkline(S, None, '<b> "q"'))

    def test_frente_ue(self):
        b = {"periodo": "2026-Q1", "valor": 10.0, "decimales": 1}
        f = lambda serie, base=b: L.frente_ue(base, serie)
        r = f([["2026-Q1", 10.0, 8.0], ["2026-Q2", 9.0, 8.0]])
        self.assertEqual((r["base"]["dif"], r["ahora"]["dif"], r["tendencia"]), (2.0, 1.0, "se acerca a la media UE"))
        self.assertEqual(f([["2026-Q1", 10.0, 8.0], ["2026-Q2", 12.0, 8.0]])["tendencia"], "se aleja de la media UE")
        self.assertEqual(f([["2026-Q1", 10.0, 8.0], ["2026-Q2", 10.04, 8.0]])["tendencia"], "igual")  # igual con los decimales mostrados
        self.assertEqual(f([["2026-Q1", 10.0, 8.0], ["2026-Q2", 10.06, 8.0]])["tendencia"], "se aleja de la media UE")  # 2,0 → 2,1
        self.assertEqual(L.frente_ue({**b, "valor": 68.4}, [["2026-Q1", 68.4, 0.0], ["2026-Q2", 68.37, 0.0]])["tendencia"], "igual")
        self.assertEqual(f([["2026-Q1", 10.0, 8.0], ["2026-Q2", 6.0, 8.0]])["ahora"]["dif"], -2.0)  # signo: España menos UE
        gasto = f([["2024", 7.0, 6.0], ["2026-Q2", 9.0]])  # el último punto de España no trae UE: no se busca uno anterior
        self.assertEqual((gasto["ahora"]["periodo"], gasto["ahora"]["ue"], gasto["ahora"]["dif"], gasto["tendencia"]), ("2026-Q2", None, None, "sin datos"))
        sin = f([["2026-Q2", 9.0, 8.0]])  # sin el punto de la línea base
        self.assertIsNone(sin["base"]["ue"])
        self.assertEqual(sin["tendencia"], "sin datos")
        self.assertEqual(f([["2026-Q1", 10.0]])["tendencia"], "sin datos")

    def test_render_europa(self):
        base = {"x": {"periodo": "2026-Q1", "valor": 10.0, "decimales": 1}}
        actual = {"x": {"serie": [["2026-Q1", 10.0, 8.0], ["2026-Q2", 9.0, 8.0], ["2026-Q3", 9.0, 8.5]]}}
        por_id = {"x": {"c": {"id": "x", "nombre": "Paro <b>", "seccion": "Empleo <i>", "unidad": "%", "enlace": "https://c/x?a=1&b=2"}}}
        ue = {"x": {"periodo": "2026-Q1", "puesto": 5, "de": 27, "orden": "de mayor a menor"}}
        html = L.render_europa(["x"], por_id, base, actual, ue, {}, "Aviso <MCP>")
        for t in ("Paro &lt;b&gt;", "Empleo &lt;i&gt;", "Aviso &lt;MCP&gt;", "5.º de 27 (de mayor a menor) → sin dato", "se acerca a la media UE", "<svg"):
            self.assertIn(t, html)
        self.assertNotIn('href="/', html)

    def ficha(self, nombre="Paro <b>"):
        c = {"id": "p", "nombre": nombre, "seccion": "Empleo", "unidad": "%", "enlace": "https://x/?a=1&b=2", "fuente": "INE <i>"}
        b = {"periodo": "2026-Q2", "valor": 10.0, "texto": "10 %", "edicion": "2026-11-30", "mejor_si": "baja", "decimales": 2, "unidad": "%"}
        ac = {"periodo": "2026-Q3", "valor": 9.0, "texto": "9 <script>", "serie": [["2026-Q2", 10.0], ["2026-Q3", 9.0]]}
        return L.filas([c], {"p": b}, {"p": ac}, {}, {})

    def test_render_escapa_html(self):
        fs = self.ficha()
        html = L.render_indicador(fs[0])
        self.assertIn("Paro &lt;b&gt;", html)
        self.assertIn("9 &lt;script&gt;", html)
        self.assertIn("INE &lt;i&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn("mejor", html)
        self.assertIn("Paro &lt;b&gt;", L.render_area("Empleo", fs, "aviso <x>", "2026-12-10"))
        self.assertNotIn("<x>", L.render_area("Empleo", fs, "aviso <x>", "2026-12-10"))

    def test_render_xv_tasa_sin_al_empezar(self):
        fs = self.ficha()
        fs[0]["xv"] = {"consulta": "2026-12-10", "media_del_mandato": "3,0 % al año", "valoracion": "sin valorar"}
        self.assertIn("media 3,0 % al año", L.render_indicador(fs[0]))

    def test_csv_cabecera(self):
        rows = list(csv.reader(io.StringIO(L.render_csv(self.ficha()))))
        self.assertEqual(rows[0], ["id", "nombre", "seccion", "unidad", "base_periodo", "base_valor", "edicion_base",
                                   "actual_periodo", "actual_valor", "valoracion", "xv_al_empezar", "xv_al_acabar", "xv_valoracion", "interanual_base", "interanual_ahora",
                                   "valor_base_revisado", "parte_revision", "tipo_revision"])  # columnas nuevas de interanual
        self.assertEqual(rows[1][9], "mejor")

    def test_historico(self):
        snaps = [("2026-11-29", {"p": a("2026-Q2", 10.0)}),
                 ("2026-12-01", {"p": a("2026-Q2", 10.0)}),  # sin cambios: sin fila
                 ("2026-12-02", {"p": a("2026-Q3", 9.0)}),  # dato nuevo
                 ("2026-12-03", {"p": a("2026-Q2", 10.5)})]  # revisión
        h = L.historico(snaps)["p"]
        self.assertEqual([(x["fecha"], x["periodo"], x["revisado"]) for x in h],
                         [("2026-11-29", "2026-Q2", False), ("2026-12-02", "2026-Q3", False), ("2026-12-03", "2026-Q2", True)])

    def test_historico_vuelve_a_un_periodo_anterior(self):
        snaps = [("2026-11-29", {"p": a("2026-Q2", 10.0)}), ("2026-12-02", {"p": a("2026-Q3", 9.0)}),
                 ("2026-12-03", {"p": a("2026-Q2", 10.0)})]
        h = L.historico(snaps)["p"]
        self.assertEqual([(x["periodo"], x["revisado"]) for x in h], [("2026-Q2", False), ("2026-Q3", False), ("2026-Q2", True)])

    def test_territorios_neutral_no_calcula_mejora(self):
        tb = {"paises_ue": None, "comunidades": {"periodo": "2026-Q2", "valores": {"A": 1.0, "B": 2.0}}}
        th = {"paises_ue": None, "comunidades": {"periodo": "2026-Q3", "valores": {"A": 2.0, "B": 2.0}}}
        self.assertIn("Mejora más", L.bloque_territorios(tb, th, "sube"))
        self.assertNotIn("Mejora más", L.bloque_territorios(tb, th, "ni una cosa ni otra (indicador neutral)"))

    def test_guardar_atomico(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "x" / "f.json"
            L.guardar(p, {"a": 1})
            self.assertEqual(json.loads(p.read_text()), {"a": 1})
            self.assertEqual([x.name for x in p.parent.iterdir()], ["f.json"])

    def test_titulo_de_area_escapado(self):
        self.assertIn("<title>A &lt;b&gt; ·", L.render_area("A <b>", self.ficha(), "", ""))

    def test_decimales_null_usa_2(self):
        r = {"ultimo_dato": {"periodo": "p", "valor": 1.0, "texto": "t"}, "indicador": {"decimales": None}}
        c = {"id": "x", "nombre": "n", "seccion": "s", "unidad": "u"}
        with mock.patch("legislatura.call_tool", return_value=r):
            self.assertEqual(L.base_indicador(c)["decimales"], 2)
        r["indicador"]["decimales"] = 0
        with mock.patch("legislatura.call_tool", return_value=r):
            self.assertEqual(L.base_indicador(c)["decimales"], 0)

    def test_iniciativas_parciales(self):
        xv = {"iniciativas_aprobadas": {"encontradas": 80, "devueltas": 50, "por_autor": {"Gobierno": 50}}}
        self.assertIn("de las 50 primeras", L.render_politica(xv, {}, None))
        r = {"encontradas": 2, "iniciativas": [{"autor": "G"}, {"autor": "G"}]}
        with mock.patch("legislatura.call_tool", return_value=r):
            self.assertEqual(L.iniciativas_aprobadas(), {"encontradas": 2, "devueltas": 2, "por_autor": {"G": 2}})

    def test_ue_reintenta_periodos_anteriores(self):
        sin = RuntimeError('{"error":"Sin observaciones para paises_ue en el periodo exacto 2026-Q3."}')
        ok = {"clasificacion": [{"puesto": 2, "nombre": "España", "valor": 9, "es_espana": True}],
              "territorios_con_dato": 27, "orden": "de mayor a menor"}
        with mock.patch("legislatura.call_tool", side_effect=[sin, ok]) as m:
            t = L.territorio("x", "paises_ue", "2026-Q3")
        self.assertEqual((t["periodo"], t["puesto"], m.call_count), ("2026-Q2", 2, 2))
        with mock.patch("legislatura.call_tool", side_effect=[sin] * 3) as m:
            self.assertIsNone(L.territorio("x", "paises_ue", "2026-Q3"))
        self.assertEqual(m.call_count, 3)
        with mock.patch("legislatura.call_tool", side_effect=[sin]) as m:  # comunidades: sin reintento
            self.assertIsNone(L.territorio("x", "comunidades", "2026-Q3"))
        self.assertEqual((L.periodo_anterior("2026-01"), L.periodo_anterior("2026-Q1"), L.periodo_anterior("2025")),
                         ("2025-12", "2025-Q4", "2024"))

    def test_decretos_ley_sin_tramitacion(self):
        r = {"encontradas": 3, "votaciones": [{"asunto": "Real Decreto-ley 1/2026"}, {"asunto": "Tramitación como Proyecto de Ley del Real Decreto-ley 1/2026"},
                                              {"asunto": "Real Decreto-ley 2/2026"}]}
        with mock.patch("legislatura.call_tool", return_value=r):
            self.assertEqual(L.votaciones_decretos("aprobada"), 8)  # 2 por cada uno de los 4 tramos de fechas
        r["encontradas"] = 60
        with mock.patch("legislatura.call_tool", return_value=r):
            with self.assertRaises(RuntimeError):
                L.votaciones_decretos("aprobada")

    def test_motivo_y_sin_base(self):
        e = RuntimeError("consultar_indicador: {'text': '{\"error\":\"No hay historial de «X».\"}'}")
        self.assertEqual(L.motivo(e), "No hay historial de «X».")
        self.assertIn("No hay historial", L.render_sin_base({"p": "No hay historial <b>"}, self.ficha()))
        self.assertNotIn("<b>", L.render_sin_base({"p": "No hay historial <b>"}, self.ficha()))

    def test_novedades_con_dos_copias(self):
        ayer = {"p": {**a("2026-Q2", 10.0), "texto": "10 %"}, "q": {**a("2026-Q2", 1.0), "texto": "1"}}
        hoy = {"p": {**a("2026-Q3", 9.0), "texto": "9 %"}, "q": {**a("2026-Q2", 1.0), "texto": "1"}}
        nov = L.novedades(ayer, hoy)
        self.assertEqual([n[0] for n in nov], ["p"])
        html = L.render_novedades(nov, self.ficha(), "2026-12-10")
        self.assertIn("10 % → 9 %", html)
        self.assertIn("mejor", html)
        self.assertIn("Primera copia", L.render_novedades(None, self.ficha(), "2026-12-10"))
        self.assertIn("Ningún", L.render_novedades([], self.ficha(), "2026-12-10"))

    def test_historico_csv(self):
        h = L.historico([("2026-11-29", {"p": a("2026-Q2", 10.0)})])
        self.assertEqual(L.render_historico_csv(h).splitlines()[0], "fecha_vista,id,periodo,valor,revisado")


class Xvi(unittest.TestCase):
    HOY = {"seguimiento": {"situacion": "En <funciones>", "pasos": [{"paso": "A", "fecha": None, "estado": "hecho"}]},
           "gobierno": {"situacion": "s", "investido": False, "presidente": {"nombre": "P", "partido": "X"},
                        "ministros": [{"nombre": "M", "cargo": "C", "partido": None}]},
           "escanos": {"estado": "provisional", "nota": "n", "mayoria_absoluta": 176, "escanos": 350,
                       "fuente": {"nombre": "F", "url": "https://x"},
                       "reparto": [{"partido": "PP", "escanos": 132, "voto_pct": 32.5, "cambio_de_escanos": -5}]},
           "normas": {"encontradas": 0, "normas": []}, "votaciones_xvi": {"encontradas": 0, "votaciones": []}}

    def test_bloque_xvi(self):
        html = L.render_xvi(self.HOY, "2026-12-10")
        self.assertIn("Legislatura XVI (desde el 29-N)", html)
        self.assertIn("transcurridos desde las elecciones del 2026-11-29: 11", html)
        self.assertIn("En &lt;funciones&gt;", html)
        self.assertIn("PP</td><td>132", html)
        self.assertIn("aún no tiene votaciones", html)
        self.assertNotIn("Gobierno nuevo", html)  # sin presidente nombrado

    def test_gobierno_nuevo_y_votaciones(self):
        hoy = {**self.HOY, "gobierno": {**self.HOY["gobierno"], "investido": True},
               "votaciones_xvi": {"encontradas": 1, "votaciones": [{"fecha": "2027-01-05", "asunto": "RDL <1>", "resultado": "aprobada", "votos": {}}]}}
        html = L.render_xvi(hoy, "2026-12-10")
        self.assertIn("Gobierno nuevo", html)
        self.assertIn("RDL &lt;1&gt;", html)
        self.assertNotIn("aún no tiene votaciones", html)

    def test_campos_none_no_revientan(self):
        hoy = {"gobierno": {"situacion": None, "investido": True, "presidente": {"nombre": "A", "partido": None},
                            "ministros": [{"nombre": "M", "cargo": None, "partido": None}]},
               "escanos": {"estado": None, "nota": None, "mayoria_absoluta": 176, "escanos": 350, "fuente": None,
                           "reparto": [{"partido": None, "escanos": 1}]}}
        html = L.render_xvi(hoy, "2026-12-10")
        self.assertIn("Presidente: A.", html)
        self.assertNotIn("()", html)

    def test_listas_recortadas(self):
        normas = [{"titulo": f"N{i}", "fecha": "2026-12-01", "enlace": "e"} for i in range(30)]
        hoy = {"normas": {"encontradas": 35, "normas": normas}}
        self.assertIn("Se muestran 20 de 35", L.render_xvi(hoy, "2026-12-10"))
        hoy = {"normas": {"encontradas": 3, "normas": normas[:3]}}
        self.assertNotIn("Se muestran", L.render_xvi(hoy, "2026-12-10"))

    def test_sin_datos_del_dia(self):
        self.assertIn("transcurridos", L.render_xvi({}, "2026-12-10"))


class Salida(unittest.TestCase):
    def test_codigo_salida(self):
        self.assertEqual(L.codigo_salida({"linea_base": {"a": "x"}, "territorios_hoy": {"b": "y"}, "actual": {}}), 0)
        for k in ("actual", "politica_xv", "politica_hoy", "contexto"):
            with mock.patch("sys.stderr"):
                self.assertEqual(L.codigo_salida({k: {"a": "x"}}), 1)

    def test_fijar_anota_fallo(self):
        def falla():
            raise RuntimeError("caído")
        fallos = {}
        with tempfile.TemporaryDirectory() as t, mock.patch("builtins.print"):
            self.assertIsNone(L.fijar(pathlib.Path(t) / "x.json", falla, fallos))
        self.assertEqual(list(fallos), ["x.json"])

class Territorios(unittest.TestCase):
    def resp(self, **kw):
        return {"orden": "de mayor a menor", "territorios_con_dato": 2, "clasificacion": [
            {"puesto": 1, "nombre": "Madrid", "valor": 9.0, "texto": "9,0 %"},
            {"puesto": 2, "nombre": "Valencia/València", "valor": 8.0, "texto": "8,0 %"},
            {"referencia": True, "nombre": "España", "valor": 10.0, "texto": "10,0 %"}], **kw}

    def test_balance_territorial(self):
        with mock.patch("legislatura.call_tool", return_value=self.resp()) as m:
            r = L.balance_territorial("x", "provincias", "2026-Q2")
        self.assertEqual(m.call_count, 1)  # una llamada por nivel, sin reintentar periodos
        self.assertEqual(r["espana"], "10,0 %")
        self.assertEqual(r["de"], 2)
        self.assertEqual(r["territorios"]["Madrid"], {"puesto": 1, "valor": 9.0, "texto": "9,0 %"})
        self.assertNotIn("España", r["territorios"])

    def test_balance_sin_datos_es_none_y_otros_errores_suben(self):
        with mock.patch("legislatura.call_tool", side_effect=RuntimeError("«X» no tiene datos por provincias.")):
            self.assertIsNone(L.balance_territorial("x", "provincias", "2026-Q2"))
        with mock.patch("legislatura.call_tool", side_effect=RuntimeError("caído")):
            with self.assertRaises(RuntimeError):
                L.balance_territorial("x", "provincias", "2026-Q2")
        with mock.patch("legislatura.call_tool", return_value={**self.resp(), "clasificacion": []}):
            self.assertIsNone(L.balance_territorial("x", "provincias", "2026-Q2"))

    def test_paginas_con_prefijo_unico(self):
        self.assertEqual(L.pagina_territorio("comunidades", "Madrid"), "ccaa-madrid.html")
        self.assertEqual(L.pagina_territorio("provincias", "Madrid"), "prov-madrid.html")
        self.assertEqual(L.pagina_territorio("provincias", "Valencia/València"), "prov-valencia-valencia.html")
        self.assertEqual(L.pagina_territorio("provincias", "Santa Cruz de Tenerife"), "prov-santa-cruz-de-tenerife.html")

    def montar(self):
        base = {"x": {"id": "x", "nombre": "Paro <alto>", "seccion": "Empleo", "unidad": "%", "mejor_si": "baja", "decimales": 1,
                      "periodo": "2026-Q2", "valor": 10.0, "texto": "10 %"}}
        t = lambda per, v, p: {"comunidades": {"periodo": per, "orden": "de mayor a menor", "de": 2, "espana": "10,0 %",
                                               "territorios": {"Madrid": {"puesto": p, "valor": v, "texto": f"{v} %"}}},
                               "provincias": {"periodo": per, "orden": "de mayor a menor", "de": 52, "espana": None,
                                              "territorios": {"Madrid": {"puesto": p + 4, "valor": v, "texto": f"{v} %"},
                                                              "Álava": {"puesto": 50, "valor": 1.0, "texto": "1 %"}}}}
        fs = [{"c": {"id": "x", "nombre": "Paro <alto>", "seccion": "Empleo", "unidad": "%", "enlace": "https://comovaespana.es/indicador/x/"}}]
        return base, fs, {"x": t("2026-Q2", 9.0, 5)}, {"x": t("2026-Q3", 8.0, 3)}

    def test_balance_territorio_valora_con_valorar(self):
        base, _, tb, th = self.montar()
        f = L.balance_territorio("provincias", "Madrid", ["x"], base, tb, th)
        self.assertEqual([x["val"] for x in f], ["mejor"])  # 9 → 8 con mejor_si baja
        self.assertEqual(f[0]["cambio"], "-1,0 %")

    def test_genera_paginas(self):
        base, fs, tb, th = self.montar()
        del th["x"]["provincias"]["territorios"]["Álava"]
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            self.assertEqual(L.generar_territorios(out, ["x"], base, fs, tb, th, "Aviso <MCP>"), 3)
            carpeta = out / "territorios"
            self.assertEqual(sorted(p.name for p in carpeta.glob("*.html")),
                             ["ccaa-madrid.html", "comparar.html", "diferencias.html", "index.html", "prov-alava.html", "prov-madrid.html"])
            self.assertEqual(sorted(p.name for p in carpeta.glob("*.csv")), ["ccaa-madrid.csv", "datos.csv", "prov-alava.csv", "prov-madrid.csv"])
            self.assertIn("Descargar CSV", (carpeta / "prov-madrid.html").read_text())
            self.assertIn("nivel,territorio,id", (carpeta / "datos.csv").read_text())
            html = (carpeta / "prov-madrid.html").read_text()
            self.assertIn("Paro &lt;alto&gt;", html)
            self.assertIn("9.º de 52 → 7.º de 52", html)
            self.assertIn("de mayor a menor", html)
            self.assertIn("Aviso &lt;MCP&gt;", html)
            self.assertIn("29-N", html)
            self.assertIn('href="../../"', html)  # «Inicio» desde una carpeta más abajo
            self.assertNotIn('href="/', html)
            self.assertIn("sin datos", (carpeta / "prov-alava.html").read_text())  # sin dato ahora
            idx = (carpeta / "index.html").read_text()
            self.assertIn('href="prov-madrid.html"', idx)
            self.assertIn('href="ccaa-madrid.html"', idx)
            self.assertLess(idx.index("prov-alava.html"), idx.index("prov-madrid.html"))  # orden alfabético

    def test_ids_territoriales(self):
        r = {"datos": [{"indicador": "a"}, {"id": "b", "mas": {"indicador": "fuera"}}], "mas_datos": [{"indicador": "a"}]}
        r2 = {"datos": [{"indicador": "c"}]}
        with mock.patch("legislatura.call_tool", side_effect=[r, r2]) as m:
            self.assertEqual(L.ids_territoriales({"a", "b", "c", "d"}), ["a", "b", "c"])
        self.assertEqual([c.args[1]["tipo"] for c in m.call_args_list], ["comunidad", "provincia"])
        fallos = {}
        with mock.patch("legislatura.call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"):
            self.assertEqual(L.ids_territoriales({"a"}, fallos), [])
        self.assertEqual(fallos, {"ids_territoriales": "caído"})

    def test_dispersion(self):
        t = {"periodo": "2026-Q2", "territorios": {"A": {"valor": 1.0, "texto": "1"}, "B": {"valor": 3.0, "texto": "3"}}}
        d = L.dispersion(t)
        self.assertEqual((d["n"], d["rango"], d["desv"], d["cv"]), (2, 2.0, 1.0, 0.5))
        self.assertEqual((d["max"][0], d["min"][0]), ("B", "A"))
        neg = {"periodo": "p", "territorios": {"A": {"valor": -1.0, "texto": "-1"}, "B": {"valor": 3.0, "texto": "3"}}}
        self.assertIsNone(L.dispersion(neg)["cv"])
        self.assertIsNone(L.dispersion({"periodo": "p", "territorios": {"A": {"valor": 1.0, "texto": "1"}}}))
        self.assertIsNone(L.dispersion(None))

    def test_cambio_dispersion(self):
        d = lambda cv, desv=1.0: {"cv": cv, "desv": desv}
        self.assertEqual(L.cambio_dispersion(d(0.5), d(0.6)), "más dispersión")
        self.assertEqual(L.cambio_dispersion(d(0.5), d(0.4)), "menos dispersión")
        self.assertEqual(L.cambio_dispersion(d(0.5), d(0.504)), "igual")  # dentro del 1 %
        self.assertEqual(L.cambio_dispersion(d(None, 1.0), d(0.5, 1.2)), "más dispersión")  # sin cv en uno: compara desv
        self.assertEqual(L.cambio_dispersion(None, d(0.5)), "sin datos")

    def test_rango_comunidades(self):
        t = {"valores": {"A": 3.0, "B": -1.0, "C": 2.0}}
        self.assertEqual(L.rango_comunidades(t), 4.0)
        self.assertIsNone(L.rango_comunidades({"valores": {}}))
        self.assertIsNone(L.rango_comunidades(None))

    def test_diferencias_total_no_aplica(self):
        base, fs, tb, th = self.montar()
        fs[0]["c"]["unidad"] = "personas"
        html = L.render_diferencias(["x"], {"x": fs[0]}, tb, th, "a")
        self.assertIn("máx Madrid", html)
        self.assertIn("no aplica: es un total", html)
        self.assertNotIn("más dispersión", html)
        fs[0]["c"]["unidad"] = "%"
        self.assertNotIn("no aplica: es un total y", L.render_diferencias(["x"], {"x": fs[0]}, tb, th, "a").split("</p>", 4)[-1])

    def test_render_diferencias(self):
        base, fs, tb, th = self.montar()
        html = L.render_diferencias(["x"], {"x": fs[0]}, tb, th, "Aviso <MCP>")
        self.assertIn("Paro &lt;alto&gt;", html)
        self.assertIn("Aviso &lt;MCP&gt;", html)
        self.assertIn("No dice si eso es mejor o peor", html)
        self.assertIn("máx Madrid", html)
        self.assertNotIn('href="/', html)

    def test_pagina_con_indicador_no_principal(self):
        base, fs, tb, th = self.montar()
        base["y"] = {**base["x"], "id": "y"}
        fs.append({"c": {"id": "y", "nombre": "Otro", "seccion": "Empleo", "unidad": "%", "enlace": "https://comovaespana.es/indicador/y/"}})
        tb["y"], th["y"] = tb["x"], th["x"]
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            L.generar_territorios(out, ["x", "y"], base, fs, tb, th, "a")
            html = (out / "territorios" / "ccaa-madrid.html").read_text()
            self.assertLess(html.index("Paro &lt;alto&gt;"), html.index("Otro"))
            self.assertTrue((out / "territorios" / "diferencias.html").exists())
            self.assertIn('href="diferencias.html"', (out / "territorios" / "index.html").read_text())

    def test_indice_enlaza_territorios_y_contexto_historico(self):
        with mock.patch("legislatura.call_tool", return_value={
                "ultimo_dato": {"periodo": "2026", "valor": 1, "texto": "1"}, "serie": {"puntos": []},
                "contexto_historico": {"texto": "Récord"}}):
            self.assertEqual(L.dato_actual("x")["contexto_historico"], {"texto": "Récord"})
        with mock.patch("legislatura.call_tool", return_value={
                "ultimo_dato": {"periodo": "2026", "valor": 1, "texto": "1"}, "serie": {"puntos": []},
                "contexto_historico": None}):
            self.assertNotIn("contexto_historico", L.dato_actual("x"))
        with mock.patch("legislatura.call_tool", return_value={
                "indicador": {"id": "x", "nombre": "Médicos colegiados"}, "ultimo_dato": {"periodo": "2026", "valor": 1, "texto": "1"},
                "serie": {"puntos": []}}):
            self.assertEqual(L.dato_actual("x")["nombre"], "Médicos colegiados")
        self.assertIn('href="territorios/"', L.render_index([], None, {"x": {"edicion": "2026-11-29"}}, "", "", "", {}, {}))


class Desgloses(unittest.TestCase):
    def serie(self, geo, sex, age, datos):
        return {"dimensiones": {"freq": "A", "sex": sex, "age": age, "geo": geo}, "datos": datos}

    def resp(self):
        d = lambda *v: [{"periodo": str(2020 + i), "valor": x} for i, x in enumerate(v)]
        return {"ultimo_periodo": "2022", "fuente": {"organismo": "Eurostat", "conjunto": "une_rt_m", "titulo": "T", "enlace": "https://e/x?a=1&b=2"},
                "series": [self.serie("EU27_2020 (EU)", "F (Females)", "Y_LT25 (Less)", d(1, 2, 3)),
                           self.serie("ES (Spain)", "F (Females)", "Y_LT25 (Less)", d(4, None, 6)),
                           self.serie("ES (Spain)", "M (Males)", "Y_LT25 (Less)", d(7, 8, 9))]}

    def test_recoger(self):
        with mock.patch("desgloses.call_tool", return_value=self.resp()) as m:
            r = D.recoger(D.POR_ID["paro-sexo-edad"])
        a = m.call_args.args[1]
        self.assertEqual((a["paises"], a["ultimos"]), (["ES", "EU27_2020"], 24))
        self.assertEqual([f["grupo"] for f in r["filas"]], ["Mujeres, menores de 25", "Hombres, menores de 25"])
        self.assertEqual(r["filas"][0]["es"], [["2020", 4], ["2022", 6]])  # sin los None
        self.assertEqual(r["filas"][0]["ue"], [["2020", 1], ["2021", 2], ["2022", 3]])
        self.assertEqual((r["periodo_ultimo"], r["fuente"]["conjunto"]), ("2022", "une_rt_m"))
        self.assertTrue(r["recogido_el"])

    def test_render_desgloses(self):
        with mock.patch("desgloses.call_tool", return_value=self.resp()):
            b = {"paro-sexo-edad": D.recoger(D.POR_ID["paro-sexo-edad"])}
        b["paro-sexo-edad"]["recogido_el"] = "2026-12-10 <x>"
        html = D.render_desgloses(b, {}, "Aviso <MCP>")
        for t in ("Mujeres, menores de 25", "Aviso &lt;MCP&gt;", "2026-12-10 &lt;x&gt;", "a=1&amp;b=2", "No se valora", "<svg"):
            self.assertIn(t, html)
        self.assertNotIn('href="/', html)
        self.assertIn("Todavía no hay datos", D.render_desgloses({}, {}, ""))


class Municipios(unittest.TestCase):
    def comparar(self, nombre, args):
        filas = {"A": [{"nombre": "Grande", "provincia": "P", "codigo_ine": "00001", "valor": 60000},
                       {"nombre": "Pequeña", "provincia": "P", "codigo_ine": "00002", "valor": 1000},
                       {"nombre": "Capital", "provincia": "P", "codigo_ine": "01059", "valor": 30000}],
                 "B": [{"nombre": "Grande", "codigo_ine": "00001", "valor": 60000}]}[args["dentro_de"]]  # repetida: sin duplicados
        return {"clasificacion": filas}

    def test_lista_umbral_capitales_y_duplicados(self):
        fallos = {}
        with mock.patch("municipios.call_tool", side_effect=self.comparar), mock.patch.dict(M.CAPITALES, {"01059": "Capital"}, clear=True):
            lista = M.lista_municipios(["A", "B"], fallos)
        self.assertEqual([m["codigo_ine"] for m in lista], ["01059", "00001"])  # sin la pequeña, con la capital, una sola vez
        self.assertEqual(lista[0]["provincia"], "P")
        self.assertEqual(fallos, {})
        with mock.patch("municipios.call_tool", side_effect=self.comparar), mock.patch.dict(M.CAPITALES, {"99999": "Falta"}, clear=True):
            M.lista_municipios(["A"], fallos)
        self.assertIn("capital 99999", fallos)

    def test_lista_avisa_si_llega_al_limite(self):
        filas = [{"nombre": f"M{i}", "codigo_ine": f"{i:05d}", "valor": 60000} for i in range(60)]
        fallos = {}
        with mock.patch("municipios.call_tool", return_value={"clasificacion": filas}), mock.patch.dict(M.CAPITALES, {}, clear=True):
            self.assertEqual(len(M.lista_municipios(["A"], fallos)), 60)
        self.assertEqual(len(fallos), 1)

    def test_ficha_y_codigo_distinto(self):
        r = {"lugar": {"codigo_ine": "00001", "enlace": "https://c/m/"},
             "datos": [{"indicador": "a", "nombre": "A", "texto": "5 (2026)", "periodo": "2026", "valor": 5, "en_espana": "Por encima del 9 % de los 8.132 municipios de España con dato"},
                       {"indicador": "b", "nombre": "B", "texto": "sin cifra (marzo de 2026)"}]}
        m = {"codigo_ine": "00001"}
        with mock.patch("municipios.call_tool", return_value=r) as c:
            f = M.ficha(m)
        self.assertEqual(c.call_args.args[1]["lugar"], "00001")
        self.assertEqual(f["datos"]["a"][:4], ["2026", 5, "5 (2026)", ["encima", 9, 8132, None]])
        self.assertEqual(M.dato(f["datos"]["a"])["en_espana"], r["datos"][0]["en_espana"])
        self.assertEqual(f["datos"]["b"][:2], ["marzo de 2026", None])  # periodo sacado del texto
        self.assertEqual(M.sin_nombres(f)["datos"]["a"], f["datos"]["a"][:4])
        with mock.patch("municipios.call_tool", return_value={**r, "lugar": {"codigo_ine": "00009", "enlace": "x"}}):
            datos, fallos = L.completar(pathlib.Path(tempfile.mkdtemp()) / "m.json", ["00001"], M.fichas([m]))
        self.assertEqual(datos, {})
        self.assertIn("00001", fallos)

    def test_en_espana_ida_y_vuelta(self):
        frases = ["Por encima del 97 % de los 8.132 municipios de España con dato", "Por debajo del 80 % de los 155 municipios de España con dato",
                  "Por encima del 5 % de los 8.132 municipios de España con dato, en parados por habitante"]
        for f in frases:
            self.assertIsInstance(M.abreviar(f), list)
            self.assertEqual(M.expandir(M.abreviar(f)), f)
        for f in ["-2 % sobre España", "+3 | 4", "a|b~c", None, "",
                  "Por encima del 9 % de los 8.132 municipios de España con dato. Por debajo del 1 % de los 5 municipios de España con dato"]:
            self.assertEqual(M.abreviar(f), f)  # no encaja entero: se guarda tal cual
            self.assertEqual(M.expandir(M.abreviar(f)), f)
        import json as _j
        b = _j.load(open("data/legislatura/municipios-base.json")) if pathlib.Path("data/legislatura/municipios-base.json").exists() else {}
        for ficha in b.get("44216", {}).get("datos", {}).values():  # frases reales de Teruel
            self.assertEqual(M.dato(ficha)["en_espana"] is None or M.expandir(ficha[3]).startswith("Por "), True)

    def filas(self, b, a, cat):
        base = {"00001": {"datos": {"x": b}}}
        return M.filas_municipio("00001", base, {"00001": {"datos": {"x": a}}} if a else {}, cat)

    def test_valoracion(self):
        cat = {"x": {"mejor_si": "baja", "decimales": 1, "nombre": "X"}}
        self.assertEqual(self.filas(["2025", 5.0, "t", None], ["2026", 4.0, "t", None], cat)[0]["val"], "mejor")
        self.assertEqual(self.filas(["2025", 5.0, "t", None], ["2026", 6.0, "t", None], cat)[0]["val"], "peor")
        self.assertEqual(self.filas(["2025", 5.0, "t", None], ["2025", 4.0, "t", None], cat)[0]["val"], "sin_dato_nuevo")
        self.assertEqual(self.filas(["2025", None, "t", None], ["2026", None, "t", None], cat)[0]["val"], "sin_valorar")  # sin valor numérico
        self.assertEqual(self.filas(["2025", 5.0, "t", None], ["2026", 4.0, "t", None], {})[0]["val"], "sin_valorar")  # fuera del catálogo
        self.assertEqual(self.filas(["2025", 5.0, "t", None], None, cat)[0]["val"], "sin_datos")

    def test_slug_unico_por_codigo(self):
        a, b = {"nombre": "Rivas", "codigo_ine": "28123"}, {"nombre": "Rivas", "codigo_ine": "28999"}
        self.assertNotEqual(M.pagina(a), M.pagina(b))
        self.assertEqual(M.pagina({"nombre": "Alcalá de Guadaíra", "codigo_ine": "41004"}), "muni-alcala-de-guadaira-41004.html")

    def test_csv_con_comas_y_comillas(self):
        f = [{"id": "a", "nombre": 'Nombre, con "comillas"', "b": {"periodo": "2025", "valor": 1.5, "texto": "1,5 %"},
              "a": {"periodo": "2026", "valor": 2.0, "texto": "2,0 %", "en_espana": "frase"}, "val": "mejor"}]
        filas = list(csv.reader(io.StringIO(M.render_csv(M.filas_csv(f)))))
        self.assertEqual(filas[0], M.CSV_MUNI)
        self.assertEqual(len(filas), 2)
        self.assertEqual(filas[1][1], 'Nombre, con "comillas"')
        self.assertEqual(filas[1][4], "1,5 %")
        # CSV de territorio
        por_id = {"x": {"c": {"id": "x", "nombre": 'N, "q"', "seccion": "S", "unidad": "%"}}}
        tb = {"periodo": "p0", "puesto": 5, "de": 52, "orden": "de mayor a menor"}
        fila = [{"id": "x", "b": {"puesto": 5, "valor": 1.0}, "a": {"puesto": 3, "valor": 2.0}, "tb": tb, "th": {**tb, "periodo": "p1"}, "val": "mejor"}]
        r = list(csv.reader(io.StringIO(L.render_csv_filas(L.filas_csv_territorio(fila, por_id)))))
        self.assertEqual(r[0], L.CSV_TERR)
        self.assertEqual(r[1], ["x", 'N, "q"', "S", "%", "p0", "1.0", "p1", "2.0", "5", "3", "52", "de mayor a menor", "mejor"])

    def test_render(self):
        m = {"nombre": "Pueblo <b>", "provincia": "P&Q", "comunidad": "C", "codigo_ine": "00001", "poblacion": 123456}
        base = {"00001": {"recogido_el": "2026-12-10", "enlace": "https://c/m/?a=1&b=2",
                          "datos": {"x": ["2026", 1.0, "1 <i>", ["encima", 9, 8132, None], "Nombre <x>"]}}}
        filas_ = M.filas_municipio("00001", base, base, {})
        html = M.render_municipio(m, filas_, "https://c/m/?a=1&b=2", "2026-12-10", "Aviso <MCP>")
        for t in ("Pueblo &lt;b&gt;", "Nombre &lt;x&gt;", "1 &lt;i&gt;", "Aviso &lt;MCP&gt;", "a=1&amp;b=2", "primer dato recogido el 2026-12-10",
                  "Por encima del 9 % de los 8.132", "Descargar CSV"):
            self.assertIn(t, html)
        self.assertIn('href="comparar.html?a=00001"', html)  # por código INE
        self.assertNotIn('href="/', html)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(M.generar(pathlib.Path(d), [m], base, base, {}, "a"), 1)
            idx = (pathlib.Path(d) / "municipios" / "index.html").read_text()
            self.assertIn("123.456", idx)
            self.assertIn('href="muni-pueblo-b-00001.html"', idx)
            self.assertNotIn('href="/', idx)
            self.assertTrue((pathlib.Path(d) / "municipios" / "datos.csv").exists())
            self.assertTrue((pathlib.Path(d) / "municipios" / "muni-pueblo-b-00001.csv").exists())


class Comparar(unittest.TestCase):
    """«Comparar dos territorios/municipios»: el JSON sale de las mismas filas que el CSV y la página no usa innerHTML."""

    FILAS = [["comunidades", 'Madrid "<x>"', "a", "Paro", "Empleo", "%", "p0", "1.0", "p1", "2.0", 5, 3, 17, "de mayor a menor", "mejor"],
             ["provincias", 'Madrid "<x>"', "a", "Paro", "Empleo", "%", "p0", "1.5", "p1", "2.5", 9, 7, 52, "de mayor a menor", "peor"],
             ["provincias", "Álava", "a", "Paro", "Empleo", "%", "p0", "1.0", "p1", "1.1", 50, 50, 52, "de mayor a menor", "igual"],
             ["provincias", "Álava", "b", "Renta", "Vivienda", "€", "q0", "10", "q1", "11", 2, 1, 52, "de mayor a menor", "mejor"]]

    TEXTOS = [("1 %", "2 %"), ("1,5 %", "2,5 %"), ("1 %", "1,1 %"), ("10 €", None)]

    def test_territorios_mismas_filas(self):
        d = comparar.datos_territorios(self.FILAS, self.TEXTOS)
        self.assertEqual(sorted(d["indicadores"]), ["a", "b"])
        self.assertEqual(d["indicadores"]["a"], {"nombre": "Paro", "seccion": "Empleo", "unidad": "%", "orden": "de mayor a menor"})
        self.assertEqual([(t["t"], t["g"]) for t in d["territorios"]],
                         [('Madrid "<x>"', "Comunidad autónoma"), ('Madrid "<x>"', "Provincia"), ("Álava", "Provincia")])
        # el texto es el de las páginas (unidad y decimales), no el valor sin redondear
        self.assertEqual(d["territorios"][0]["v"]["a"], ["p0", "1 %", "p1", "2 %", 3, 17])
        self.assertEqual(d["territorios"][2]["v"]["b"], ["q0", "10 €", "q1", None, 1, 52])
        # `k` solo si el mismo nombre está en dos niveles; el que no se repite no lleva clave
        self.assertEqual([t.get("k") for t in d["territorios"]], ['Madrid "<x>" (Comunidad autónoma)', 'Madrid "<x>" (Provincia)', None])
        self.assertEqual(json.loads(json.dumps(d, ensure_ascii=False)), d)

    def test_indicadores_agrupados_por_seccion(self):
        f = lambda i, sec: ["comunidades", "X", i, i, sec, "%", "p", "1", "p", "1", 1, 1, 2, "o", "igual"]
        todo = [f("a", "Empleo"), f("b", "Precios"), f("c", "Empleo"), f("d", "Vivienda"), f("e", "Precios")]
        d = comparar.datos_territorios(todo, [("1", "1")] * 5)
        self.assertEqual(list(d["indicadores"]), ["a", "c", "b", "e", "d"])  # secciones por primera aparición, orden propio dentro
        m = comparar.datos_municipios([["1", "P", "Pr", "C", i, i, "p", 1, "1", "p", 1, "1", "x", "e"] for i in "abc"], {"a": "S2", "b": "S1", "c": "S2"})
        self.assertEqual(list(m["indicadores"]), ["a", "c", "b"])

    def test_municipios_con_en_espana(self):
        todo = [["00001", "Pueblo", "Prov", "Com", "x", "Paro", "p0", 1.0, "1 %", "p1", 2.0, "2 %", "mejor", "por encima del 9 %"],
                ["00001", "Pueblo", "Prov", "Com", "y", "Otro", "p1", 2.0, "2 hab. (p1)", "p1", 2.0, "2 hab. (p1)", "igual", "sin dato"]]
        d = comparar.datos_municipios(todo, {"x": "Empleo"})
        self.assertEqual(d["indicadores"]["x"]["seccion"], "Empleo")
        # k es el código INE; la base igual que ahora no se repite
        self.assertEqual(d["territorios"], [{"t": "Pueblo", "g": "Prov", "c": "Com", "k": "00001",
                                             "v": {"x": ["p0", "1 %", "p1", "2 %", "por encima del 9 %"],
                                                   "y": ["=", None, "p1", "2 hab. (p1)", "sin dato"]}}])
        self.assertEqual(comparar.datos_municipios(todo, {})["indicadores"]["x"]["seccion"], "Indicadores")

    def test_enlace_codificado_y_escapado(self):
        self.assertEqual(comparar.enlace('A&"B'), "comparar.html?a=A%26%22B")
        self.assertEqual(comparar.enlace("Madrid", "Madrid (Provincia)"), "comparar.html?a=Madrid%20%28Provincia%29")
        self.assertEqual(comparar.enlace("Pueblo", "00001"), "comparar.html?a=00001")

    def test_pagina_sin_innerhtml(self):
        for modo in ("territorios", "municipios"):
            html = comparar.render(L.TERR_PAGE, modo, "Comparar <dos>", "Territorio", "Índice", "datos.csv de todos")
            self.assertNotIn("innerHTML", html)
            self.assertEqual(html.count("<h1"), 1)
            self.assertIn("Comparar &lt;dos&gt;", html)
            self.assertIn('<label for="a"', html)
            self.assertIn('href="datos.csv"', html)  # el <noscript>
            self.assertIn("no dice cuál es mejor", html)
            self.assertIn('"modo": "%s"' % modo, html)

    def test_generar_escribe_json_y_pagina(self):
        base, fs, tb, th = Territorios.montar(Territorios())
        del th["x"]["provincias"]["territorios"]["Álava"]
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            L.generar_territorios(out, ["x"], base, fs, tb, th, "Aviso")
            c = out / "territorios"
            datos = json.loads((c / "comparar.json").read_text(encoding="utf-8"))
            with open(c / "datos.csv", encoding="utf-8", newline="") as f:
                filas = list(csv.reader(f))[1:]
            self.assertEqual({(t["g"], t["t"]) for t in datos["territorios"]},
                             {("Comunidad autónoma" if r[0] == "comunidades" else "Provincia", r[1]) for r in filas})
            self.assertEqual(set(datos["indicadores"]), {r[2] for r in filas})
            self.assertEqual({t.get("k") for t in datos["territorios"]}, {"Madrid (Comunidad autónoma)", "Madrid (Provincia)", None})
            self.assertEqual(datos["territorios"][0]["v"]["x"][1], "9.0 %")  # el texto de las páginas
            self.assertTrue((c / "comparar.html").exists())
            for pg in ("index.html", "prov-madrid.html", "ccaa-madrid.html"):
                self.assertIn('href="comparar.html', (c / pg).read_text(encoding="utf-8"))
            self.assertIn("comparar.html?a=Madrid%20%28Provincia%29", (c / "prov-madrid.html").read_text(encoding="utf-8"))
            self.assertNotIn("innerHTML", (c / "comparar.html").read_text(encoding="utf-8"))


class Estacionalidad(unittest.TestCase):
    def test_interanual_periodos(self):
        m = [["2025-11", 100.0], ["2026-11", 110.0]]
        r = L.interanual(m, "2026-11", "personas")
        self.assertEqual((r["desde"], r["antes"], r["tipo"]), ("2025-11", 100.0, "%"))
        self.assertAlmostEqual(r["valor"], 10.0)
        r = L.interanual([["2025-Q3", 8.0], ["2026-Q3", 7.5]], "2026-Q3", "%")
        self.assertEqual((r["tipo"], r["desde"]), ("puntos", "2025-Q3"))
        self.assertAlmostEqual(r["valor"], -0.5)
        self.assertEqual(L.interanual([["2025", 5], ["2026", 6]], "2026", "índice (2015 = 100)")["tipo"], "puntos")
        self.assertEqual(L.interanual([["2025", 5], ["2026", 6]], "2026", "UE = 100")["tipo"], "puntos")
        self.assertEqual(L.interanual([["2025-S1", 5], ["2026-S1", 6]], "2026-S1", "€")["desde"], "2025-S1")

    def test_interanual_semanal_con_tolerancia(self):
        serie = [["2025-12-01", 10.0], ["2025-12-04", 20.0], ["2026-12-03", 30.0]]
        self.assertEqual(L.interanual(serie, "2026-12-03", "€")["desde"], "2025-12-04")  # 365 días antes es el 2025-12-03: el 04 es el más cercano
        self.assertIsNone(L.interanual([["2025-11-20", 10.0], ["2026-12-03", 30.0]], "2026-12-03", "€"))  # a más de 3 días
        self.assertEqual(L.interanual([["2025-12-06", 10.0], ["2026-12-03", 30.0]], "2026-12-03", "€")["desde"], "2025-12-06")  # justo 3 días

    def test_interanual_sin_datos_o_base_cero(self):
        self.assertIsNone(L.interanual([["2026-11", 1.0]], "2026-11", "€"))  # sin dato un año antes
        self.assertIsNone(L.interanual([["2025-11", 0.0], ["2026-11", 1.0]], "2026-11", "€"))  # base 0: sin %
        self.assertEqual(L.interanual([["2025-11", 0.0], ["2026-11", 1.0]], "2026-11", "%")["valor"], 1.0)  # puntos sí
        self.assertIsNone(L.interanual([["2025-11", 1.0], ["2026-11", None]], "2026-11", "€"))
        self.assertEqual(L.texto_interanual({"valor": -0.34, "tipo": "%", "etiqueta": "%"}, 3), "-0,3 %")
        self.assertEqual(L.texto_interanual({"valor": 1.234, "tipo": "puntos", "etiqueta": "puntos"}, 2), "+1,23 puntos")
        self.assertEqual(L.texto_interanual(None, 2), "sin dato")

    @staticmethod
    def mensual(f, n=48):
        return [[f"{2023 + i // 12}-{i % 12 + 1:02d}", f(i)] for i in range(n)]

    def test_fuerza_estacional(self):
        import math
        fuerte = self.mensual(lambda i: 100 + 0.5 * i + 10 * math.sin(2 * math.pi * i / 12))
        self.assertGreaterEqual(L.fuerza_estacional(fuerte, "mensual"), 0.6)
        ruido = self.mensual(lambda i: 100 + 0.5 * i + ((i * 7919) % 13 - 6) * 0.4)  # tendencia lineal con ruido determinista
        self.assertLess(L.fuerza_estacional(ruido, "mensual"), 0.6)
        self.assertIsNone(L.fuerza_estacional(fuerte[:30], "mensual"))  # menos de 3 años
        self.assertIsNone(L.fuerza_estacional(fuerte[:12] + fuerte[14:], "mensual"))  # huecos
        self.assertIsNone(L.fuerza_estacional(fuerte, "diaria"))
        trim = [[f"{2023 + i // 4}-Q{i % 4 + 1}", 50 + (10, 0, 5, -3)[i % 4] + 0.2 * i] for i in range(16)]
        self.assertGreaterEqual(L.fuerza_estacional(trim, "trimestral"), 0.6)
        r = L.estacionalidad(fuerte, "2026-12")
        self.assertEqual((r["estacional"], r["frecuencia"]), (True, "mensual"))
        self.assertIsNone(L.estacionalidad(fuerte, "2026"))

    B = {"periodo": "2026-10", "valor": 100.0, "mejor_si": "baja", "decimales": 1, "unidad": "personas", "nombre": "X"}

    def serie(self, ahora, base_ia, ahora_ia):
        """Serie con 2025-10 y 2025-11 elegidos para dar el interanual de la base y de ahora."""
        return [["2025-10", 100.0 / (1 + base_ia / 100)], ["2025-11", ahora / (1 + ahora_ia / 100)], ["2026-10", 100.0], ["2026-11", ahora]]

    def test_valoracion_estacional_por_ritmo(self):
        a = lambda ahora, bi, ai: {"periodo": "2026-11", "valor": ahora, "serie": self.serie(ahora, bi, ai)}
        # otro mes del año: con mejor_si baja, una caída interanual mayor ahora sale «mejor»
        v, ritmo = L.valoracion(self.B, a(120.0, -1.0, -5.0), True)
        self.assertEqual(v, "mejor")  # aunque el nivel (100 → 120) sería «peor» sin la estacionalidad
        self.assertEqual(L.valoracion(self.B, a(120.0, -1.0, -5.0), False), ("peor", None))
        self.assertEqual(L.valoracion(self.B, a(120.0, -5.0, -1.0), True)[0], "peor")
        self.assertAlmostEqual(ritmo["ahora"]["valor"], -5.0)
        # el mismo mes del año (12 meses después): se compara directamente
        igual = {"periodo": "2027-10", "valor": 90.0, "serie": [["2026-10", 100.0], ["2027-10", 90.0]]}
        self.assertEqual(L.valoracion(self.B, igual, True), ("mejor", None))
        # el mismo periodo: sin dato nuevo
        self.assertEqual(L.valoracion(self.B, {"periodo": "2026-10", "valor": 1.0, "serie": []}, True)[0], "sin_dato_nuevo")
        # falta un interanual
        sin = {"periodo": "2026-11", "valor": 120.0, "serie": [["2026-10", 100.0], ["2026-11", 120.0]]}
        self.assertEqual(L.valoracion(self.B, sin, True)[0], "sin_valorar")

    def test_tipo_interanual_por_unidad(self):
        r = L.interanual([["2025", 80.1], ["2026", 80.2]], "2026", "años")
        self.assertEqual((r["tipo"], r["etiqueta"]), ("unidad", "años"))
        self.assertEqual(L.texto_interanual(r, 1), "+0,1 años")
        self.assertEqual(L.texto_interanual(L.interanual([["2025", 10], ["2026", 12]], "2026", "días"), 0), "+2 días")
        self.assertEqual(L.interanual([["2025", 1.0], ["2026", 1.3]], "2026", "asuntos por cada resuelto")["tipo"], "unidad")
        self.assertEqual(L.interanual([["2025", 1.0], ["2026", 1.3]], "2026", "puntos básicos")["etiqueta"], "puntos básicos")
        self.assertEqual(L.interanual([["2025", 1.0], ["2026", 1.3]], "2026", "%")["etiqueta"], "puntos")
        r = L.interanual([["2025", 100.0], ["2026", 110.0]], "2026", "personas")
        self.assertEqual((r["tipo"], round(r["valor"], 6)), ("%", 10.0))
        for u in ("por 100.000 habitantes", "€", "personas en 12 meses", "miles de personas"):  # cantidades y tasas: relativo
            self.assertEqual(L.tipo_interanual(u)[0], "%", u)

    def mensual_por_anios(self, f, n=48):
        return [[f"{2023 + i // 12}-{i % 12 + 1:02d}", f(i)] for i in range(n)]

    def test_escalon_unico_no_es_estacional_y_salto_anual_si(self):
        escalon = self.mensual_por_anios(lambda i: 100.0 if i < 30 else 110.0)  # sube de golpe una vez y se queda plano
        self.assertLess(L.correlacion_anual(escalon, "mensual"), L.CORRELACION_MINIMA)
        self.assertFalse(L.estacionalidad(escalon, "2026-12")["estacional"])
        salto = self.mensual_por_anios(lambda i: 100.0 + 10 * (i // 12) + 0.001 * (i % 7))  # revalorización cada enero
        r = L.estacionalidad(salto, "2026-12")
        self.assertTrue(r["estacional"], r)
        self.assertGreaterEqual(r["correlacion"], L.CORRELACION_MINIMA)

    def test_ya_es_variacion_anual(self):
        c = {"id": "x", "nombre": "IPC", "seccion": "S", "unidad": "%", "enlace": "https://c/x", "fuente": "f"}
        b = {**self.B, "unidad": "%", "texto": "4", "edicion": "2026-11-30"}
        a = {"periodo": "2026-11", "valor": 4.1, "texto": "4,1 %", "ya_variacion_anual": True,
             "variacion_anual": {"texto": "Este indicador ya es una variación anual: el propio valor dice cuánto sube o baja en un año."},
             "serie": [["2025-10", 3.0], ["2025-11", 3.0], ["2026-10", 4.0], ["2026-11", 4.1]]}
        fs = L.filas([c], {"x": b}, {"x": a}, {}, None, frozenset({"x"}))
        self.assertIsNone(fs[0]["ia_ahora"])
        self.assertIsNone(fs[0]["ritmo"])  # tampoco entra en la regla estacional
        html = L.render_indicador(fs[0])
        self.assertIn("Ya es una variación anual", html)
        self.assertNotIn("Interanual ahora", html)
        fila = list(csv.DictReader(io.StringIO(L.render_csv(fs))))[0]
        self.assertEqual(fila["interanual_ahora"], "ya es una variación anual")
        r = {"ultimo_dato": {"periodo": "p", "valor": 1, "texto": "1"}, "serie": {"puntos": []}, "variacion_anual": a["variacion_anual"]}
        with mock.patch("legislatura.call_tool", return_value=r):
            self.assertTrue(L.dato_actual("x")["ya_variacion_anual"])
        with mock.patch("legislatura.call_tool", return_value={**r, "variacion_anual": {"texto": "Sube 1 % en un año", "comparado_con": "2025"}}):
            self.assertNotIn("ya_variacion_anual", L.dato_actual("x"))

    def test_filas_marca_y_csv(self):
        c = {"id": "x", "nombre": "X", "seccion": "S", "unidad": "personas", "enlace": "https://c/x", "fuente": "f"}
        a = {"periodo": "2026-11", "valor": 120.0, "texto": "120", "serie": self.serie(120.0, -1.0, -5.0)}
        b = {**self.B, "texto": "100", "edicion": "2026-11-30"}
        fs = L.filas([c], {"x": b}, {"x": a}, {}, None, frozenset({"x"}))
        self.assertEqual(fs[0]["val"], "mejor")
        html = L.render_indicador(fs[0])
        self.assertIn("Serie estacional: se valora el ritmo interanual", html)
        self.assertIn("Interanual ahora: -5,0 %", html)
        self.assertIn("Interanual en la línea base: -1,0 %", html)
        fila = list(csv.DictReader(io.StringIO(L.render_csv(fs))))[0]
        self.assertEqual((fila["interanual_base"], fila["interanual_ahora"], fila["valoracion"]), ("-1,0 %", "-5,0 %", "mejor"))
        self.assertNotIn("Serie estacional", L.render_indicador(L.filas([c], {"x": b}, {"x": a}, {})[0]))

    def test_territorio_estacional_sin_valorar(self):
        base = {"x": {"id": "x", "nombre": "X", "seccion": "S", "unidad": "%", "mejor_si": "baja", "decimales": 1, "periodo": "2026-10", "valor": 5.0}}
        t = lambda per, v: {"comunidades": {"periodo": per, "orden": "o", "de": 2, "espana": None, "territorios": {"A": {"puesto": 1, "valor": v, "texto": str(v)}}}}
        tb, th = {"x": t("2026-10", 5.0)}, {"x": t("2026-11", 4.0)}
        f = L.balance_territorio("comunidades", "A", ["x"], base, tb, th, frozenset({"x"}))[0]
        self.assertEqual(f["val"], "sin_valorar")
        self.assertEqual(f["a"]["puesto"], 1)  # el puesto sigue
        self.assertEqual(L.balance_territorio("comunidades", "A", ["x"], base, tb, th)[0]["val"], "mejor")  # no estacional: como siempre
        mismo = {"x": t("2027-10", 4.0)}
        self.assertEqual(L.balance_territorio("comunidades", "A", ["x"], base, tb, mismo, frozenset({"x"}))[0]["val"], "mejor")
        por_id = {"x": {"c": {"id": "x", "nombre": "X", "enlace": "https://c/x"}}}
        self.assertIn("Serie estacional", L.render_fila_territorio("comunidades", f, por_id))

    def test_municipio_estacional_sin_valorar(self):
        base = {"00001": {"datos": {"x": ["2026-10", 5.0, "t", None]}}}
        hoy = {"00001": {"datos": {"x": ["2026-11", 4.0, "t", None]}}}
        cat = {"x": {"mejor_si": "baja", "decimales": 1, "nombre": "X"}}
        self.assertEqual(M.filas_municipio("00001", base, hoy, cat, frozenset({"x"}))[0]["val"], "sin_valorar")
        self.assertEqual(M.filas_municipio("00001", base, hoy, cat)[0]["val"], "mejor")


class RevisionBase(unittest.TestCase):
    B = {"periodo": "2026-Q2", "valor": 1.23, "decimales": 2, "unidad": "%", "mejor_si": "baja", "nombre": "X", "edicion": "2026-11-30", "texto": "1,23 %"}

    def a(self, periodo, valor, serie):
        return {"periodo": periodo, "valor": valor, "texto": f"{valor} %", "serie": serie}

    def test_periodo_ausente_o_igual_al_redondear(self):
        self.assertIsNone(L.revision_base(self.B, self.a("2026-Q3", 1.5, [["2026-Q3", 1.5]])))  # el periodo de la base no está
        self.assertIsNone(L.revision_base(self.B, self.a("2026-Q3", 1.5, [["2026-Q2", 1.2300001], ["2026-Q3", 1.5]])))
        self.assertIsNone(L.revision_base(self.B, self.a("2026-Q3", 1.5, [["2026-Q2", None], ["2026-Q3", 1.5]])))

    def test_tipos(self):
        r = L.revision_base(self.B, self.a("2026-Q2", 1.30, [["2026-Q2", 1.30]]))
        self.assertEqual((r["tipo"], r["antes"], r["revisado"], r["parte_revision"], r["parte_dato_nuevo"]),
                         ("solo_revision", Decimal("1.23"), Decimal("1.30"), Decimal("0.07"), Decimal("0.00")))
        r = L.revision_base(self.B, self.a("2026-Q3", 1.40, [["2026-Q2", 1.30], ["2026-Q3", 1.40]]))
        self.assertEqual((r["tipo"], r["parte_revision"], r["parte_dato_nuevo"]), ("en_parte", Decimal("0.07"), Decimal("0.10")))
        r = L.revision_base(self.B, self.a("2026-Q3", 1.36, [["2026-Q2", 1.30], ["2026-Q3", 1.36]]))
        self.assertEqual((r["tipo"], r["parte_revision"], r["parte_dato_nuevo"]), ("sobre_todo_revision", Decimal("0.07"), Decimal("0.06")))
        r = L.revision_base(self.B, self.a("2026-Q3", 1.37, [["2026-Q2", 1.30], ["2026-Q3", 1.37]]))
        self.assertEqual(r["tipo"], "sobre_todo_revision")  # empate: la revisión pesa al menos lo mismo

    def test_negativos(self):
        b = {**self.B, "valor": -2.0, "decimales": 1}
        r = L.revision_base(b, self.a("2026-Q3", -3.5, [["2026-Q2", -2.6], ["2026-Q3", -3.5]]))
        self.assertEqual((r["parte_revision"], r["parte_dato_nuevo"], r["tipo"]), (Decimal("-0.6"), Decimal("-0.9"), "en_parte"))

    def fila(self, ahora):
        c = {"id": "x", "nombre": "X", "seccion": "S", "unidad": "%", "enlace": "https://c/x", "fuente": "f"}
        return L.filas([c], {"x": self.B}, {"x": ahora}, {})[0]

    def test_nota_html_y_csv(self):
        f = self.fila(self.a("2026-Q3", 1.43, [["2026-Q2", 1.30], ["2026-Q3", 1.43]]))
        nota = L.nota_revision(f)
        self.assertIn("el de 2026-Q2 era 1,23 % y ahora es 1,30 % (+0,07 %)", nota)
        self.assertIn("Del cambio total (+0,20 %), +0,07 % viene de esa revisión y +0,13 % del dato nuevo.", nota)
        html = L.render_indicador(f)
        self.assertIn("Revisión del dato de la base", html)
        self.assertIn('href="../memoria/revisiones.html"', html)
        fila = list(csv.DictReader(io.StringIO(L.render_csv([f]))))[0]
        self.assertEqual((fila["valor_base_revisado"], fila["parte_revision"], fila["tipo_revision"]), ("1.30", "0.07", "en_parte"))
        s = self.fila(self.a("2026-Q2", 1.30, [["2026-Q2", 1.30]]))
        self.assertIn("No hay dato nuevo: todo el cambio es una revisión del mismo periodo.", L.nota_revision(s))
        self.assertEqual(s["val"], "sin_dato_nuevo")  # la valoración no cambia
        sin = self.fila(self.a("2026-Q3", 1.5, [["2026-Q2", 1.23], ["2026-Q3", 1.5]]))
        self.assertNotIn("Revisión del dato", L.render_indicador(sin))
        fila = list(csv.DictReader(io.StringIO(L.render_csv([sin]))))[0]
        self.assertEqual((fila["valor_base_revisado"], fila["parte_revision"], fila["tipo_revision"]), ("", "", ""))

    def test_partes_suman_el_total_redondeado(self):
        # cruceristas: 1655,32 → 1189,882 con la base revisada a 1657,6: se ve 1.655 → 1.658 y la parte es +3, no +2; todo sale de lo redondeado
        b = {**self.B, "periodo": "2026-10", "valor": 1655.32, "decimales": 0, "unidad": "personas"}
        r = L.revision_base(b, self.a("2026-11", 1189.882, [["2026-10", 1657.6], ["2026-11", 1189.882]]))
        self.assertEqual((r["antes"], r["revisado"]), (Decimal("1655"), Decimal("1658")))
        self.assertEqual((r["parte_revision"], r["parte_dato_nuevo"]), (Decimal("3"), Decimal("-468")))
        self.assertEqual(r["parte_revision"] + r["parte_dato_nuevo"], Decimal("1190") - Decimal("1655"))
        # el empate exacto cae en sobre_todo_revision
        r = L.revision_base(self.B, self.a("2026-Q3", 1.37, [["2026-Q2", 1.30], ["2026-Q3", 1.37]]))
        self.assertEqual((r["parte_revision"], r["parte_dato_nuevo"], r["tipo"]), (Decimal("0.07"), Decimal("0.07"), "sobre_todo_revision"))

    def test_unidad_en_nota_y_tabla(self):
        c = {"id": "x", "nombre": "X", "seccion": "S", "unidad": "personas", "enlace": "https://c/x", "fuente": "f"}
        b = {**self.B, "unidad": "personas", "valor": 22598276, "decimales": 0}
        f = L.filas([c], {"x": b}, {"x": self.a("2026-Q3", 22613129, [["2026-Q2", 22624165], ["2026-Q3", 22613129]])}, {})[0]
        nota = L.nota_revision(f)
        self.assertIn("era 22.598.276 personas y ahora es 22.624.165 personas (+25.889 personas)", nota)
        self.assertIn("Del cambio total (+14.853 personas), +25.889 personas viene de esa revisión y -11.036 personas del dato nuevo.", nota)
        _, tabla = L.render_revisiones_base([f])
        for t in ("<td>22.598.276 personas</td>", "<td>+25.889 personas</td>", "<td>+14.853 personas</td>"):
            self.assertIn(t, tabla)

    def test_cero_sin_signo(self):
        for d in (Decimal("0"), Decimal("0.00"), Decimal("-0.0")):
            self.assertEqual(L.num_es(d, True), L.num_es(d))
            self.assertNotIn("-", L.num_es(d, True))
            self.assertNotIn("+", L.num_es(d, True))
        self.assertEqual(L.num_es(Decimal("0.00"), True), "0,00")

    def test_cambio_resta_lo_redondeado(self):
        b = {**self.B, "unidad": "u", "decimales": 0, "valor": 1655.32}
        a = {"periodo": "2026-11", "valor": 1189.882}
        self.assertEqual(L.cambio(b, a), "-465 u")  # 1190 - 1655, no -465,438 redondeado
        self.assertEqual(L.cambio({**b, "valor": 10.4}, {"periodo": "x", "valor": 10.6}), "+1 u")  # 11 - 10; con la resta en bruto salía +0
        self.assertEqual(L.cambio({**b, "valor": 10.1}, {"periodo": "x", "valor": 9.9}), "0 u")  # el cero no lleva signo

    def test_cambio_sin_decimales_no_falla(self):
        b = {k: v for k, v in self.B.items() if k != "decimales"}
        self.assertEqual(L.cambio({**b, "unidad": "u", "valor": 1.25}, {"periodo": "x", "valor": 1.5}), "+0,25 u")
        self.assertEqual(L.diferencia(2.0, 2.0), "0.0".replace(".", ","))
        self.assertEqual(L.diferencia(10.6, 10.4, 0), "+1")
        self.assertEqual(L.diferencia(9.9, 10.1, 0), "0")

    def test_miles(self):
        self.assertEqual(L.num_es(Decimal("22598276")), "22.598.276")
        self.assertEqual(L.num_es(Decimal("25889"), True), "+25.889")
        self.assertEqual(L.num_es(Decimal("-1234.50"), True), "-1.234,50")
        self.assertEqual(L.num_es(Decimal("0.07")), "0,07")

    def test_portada(self):
        fs = [self.fila(self.a("2026-Q2", 1.30, [["2026-Q2", 1.30]])), self.fila(self.a("2026-Q3", 1.36, [["2026-Q2", 1.30], ["2026-Q3", 1.36]]))]
        linea, tabla = L.render_revisiones_base(fs)
        self.assertIn("En 2 indicadores el cambio viene sobre todo de una revisión del dato de la base (1 sin dato nuevo)", linea)
        self.assertIn('href="#revisiones"', linea)
        self.assertIn('<h2 id="revisiones">', tabla)
        self.assertIn("Parte de la revisión", tabla)
        self.assertEqual(L.render_revisiones_base([self.fila(self.a("2026-Q3", 1.5, [["2026-Q2", 1.23]]))]), ("", ""))


class Enlaces(unittest.TestCase):
    def test_sin_enlaces_absolutos(self):
        self.assertNotIn('href="/', L.PAGE)
        self.assertNotIn('href="/', L.TERR_PAGE)


class CargarCopias(unittest.TestCase):
    """cargar_copias comparte los campos que no cambian entre copias, sin cambiar nunca un valor."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def escribir(self, dia, datos):
        p = self.root / "data" / dia
        p.mkdir(parents=True, exist_ok=True)
        (p / "indicadores.json").write_text(json.dumps(datos), encoding="utf-8")

    def ind(self, valor, serie=None, **extra):
        return {"periodo": "2026-10", "valor": valor, "serie": serie if serie is not None else [["2026-09", 1], ["2026-10", valor]],
                "contexto_historico": {"texto": "x"}, **extra}

    def test_sin_copias_lista_vacia(self):
        self.assertEqual(L.cargar_copias(self.root), [])

    def test_resultado_igual_al_de_leer_cada_fichero(self):
        self.escribir("2026-12-01", {"a": self.ind(5), "b": self.ind(7)})
        self.escribir("2026-12-02", {"a": self.ind(5), "b": self.ind(8)})
        self.escribir("2026-12-03", {"a": self.ind(5, serie=[["2026-10", 5]]), "b": "no es un dict", "c": self.ind(1)})
        esperado = [(p.parent.name, json.loads(p.read_text(encoding="utf-8"))) for p in sorted((self.root / "data").glob("????-??-??/indicadores.json"))]
        r = L.cargar_copias(self.root)
        self.assertEqual(json.dumps(r), json.dumps(esperado))
        self.assertEqual([f for f, _ in r], ["2026-12-01", "2026-12-02", "2026-12-03"])

    def test_la_serie_repetida_es_el_mismo_objeto_y_el_indicador_igual_tambien(self):
        self.escribir("2026-12-01", {"a": self.ind(5), "b": self.ind(7)})
        self.escribir("2026-12-02", {"a": self.ind(5), "b": self.ind(8)})
        r = dict(L.cargar_copias(self.root))
        self.assertIs(r["2026-12-02"]["a"], r["2026-12-01"]["a"])
        self.assertIsNot(r["2026-12-02"]["b"], r["2026-12-01"]["b"])
        self.assertEqual(r["2026-12-02"]["b"]["valor"], 8)

    def test_cero_y_cero_negativo_no_se_confunden(self):
        self.escribir("2026-12-01", {"a": self.ind(0.0)})
        self.escribir("2026-12-02", {"a": self.ind(-0.0)})
        r = dict(L.cargar_copias(self.root))
        self.assertEqual(repr(r["2026-12-01"]["a"]["valor"]), "0.0")
        self.assertEqual(repr(r["2026-12-02"]["a"]["valor"]), "-0.0")

    def test_serie_igual_con_otro_valor_comparte_la_serie(self):
        self.escribir("2026-12-01", {"a": self.ind(5, serie=[["2026-10", 5]])})
        self.escribir("2026-12-02", {"a": self.ind(6, serie=[["2026-10", 5]])})
        r = dict(L.cargar_copias(self.root))
        self.assertIs(r["2026-12-02"]["a"]["serie"], r["2026-12-01"]["a"]["serie"])
        self.assertEqual(r["2026-12-02"]["a"]["valor"], 6)

    def test_indicador_que_falta_un_dia_reutiliza_la_ultima_aparicion(self):
        self.escribir("2026-12-01", {"a": self.ind(5)})
        self.escribir("2026-12-02", {"b": self.ind(1)})
        self.escribir("2026-12-03", {"a": self.ind(5)})
        r = dict(L.cargar_copias(self.root))
        self.assertNotIn("a", r["2026-12-02"])
        self.assertIs(r["2026-12-03"]["a"], r["2026-12-01"]["a"])

    def test_6_y_6_0_no_se_confunden(self):
        self.escribir("2026-12-01", {"a": self.ind(6, serie=[["2026-10", 6]])})
        self.escribir("2026-12-02", {"a": self.ind(6.0, serie=[["2026-10", 6.0]])})
        self.escribir("2026-12-03", {"a": self.ind(True, serie=[["2026-10", True]])})
        r = dict(L.cargar_copias(self.root))
        for dia, esperado in (("2026-12-01", "6"), ("2026-12-02", "6.0"), ("2026-12-03", "true")):
            self.assertEqual(json.dumps(r[dia]["a"]["valor"]), esperado)
            self.assertEqual(json.dumps(r[dia]["a"]["serie"][0][1]), esperado)
        self.assertIsNot(r["2026-12-02"]["a"]["serie"], r["2026-12-01"]["a"]["serie"])

    def test_orden_de_claves_nuevas_y_campo_nuevo(self):
        self.escribir("2026-12-01", {"a": self.ind(5)})
        self.escribir("2026-12-02", {"a": {"valor": 5, "extra": 1, "periodo": "2026-10"}})
        r = dict(L.cargar_copias(self.root))
        self.assertEqual(list(r["2026-12-02"]["a"]), ["valor", "extra", "periodo"])


if __name__ == "__main__":
    unittest.main()


class GobiernoXvi(unittest.TestCase):
    """Días hasta tener Gobierno, marcador y quién gobierna cada comunidad."""

    def resp_seg(self, **cambios):
        r = {"situacion": "En funciones", "pasos_hasta_el_gobierno": [{"paso": "A", "fecha": None, "estado": "hecho"}], "dias_en_funciones": 25,
             "dias_hasta_tener_gobierno": {"ahora": {"elecciones": "2026", "dias": 25, "terminado": False},
                                           "antes": [{"elecciones": "2019 (nov)", "dias": 70, "nota": "<nota>"}, {"elecciones": "2015-16", "dias": 315, "nota": "bloqueo"},
                                                     {"elecciones": "2023", "dias": 68}],  # el orden de la fuente: de más a menos días
                                           "como_se_cuenta": "Desde las elecciones <hasta> la investidura.", "fuente": {"nombre": "Congreso", "url": "https://x/c"}},
             "marcador": {"que_es": "Empieza a contar cuando tome posesión el presidente.",
                          "datos": [{"id": "tasa-paro", "nombre": "Tasa de paro", "texto": "10,18 %", "valor": 10.18, "unidad": "%", "periodo": "2026-Q3", "fuente": "INE"},
                                    {"id": "otro-dato", "nombre": "Otro <dato>", "texto": "5 personas", "valor": 5, "unidad": "personas", "periodo": "2026", "fuente": "X"}]},
             "aviso": "Aviso <fuente>"}
        r.update(cambios)
        return r

    def seg(self, r):
        with mock.patch("legislatura.call_tool", return_value=r):
            return L.seguimiento()

    def test_seguimiento_guarda_lo_nuevo_y_valida(self):
        s = self.seg(self.resp_seg())
        self.assertEqual(s["dias_en_funciones"], 25)
        self.assertEqual(s["dias_hasta_tener_gobierno"]["antes"][0], {"elecciones": "2019 (nov)", "dias": 70, "nota": "<nota>"})
        self.assertEqual(s["dias_hasta_tener_gobierno"]["fuente"], {"nombre": "Congreso", "url": "https://x/c"})
        self.assertEqual(s["marcador"]["datos"][0]["id"], "tasa-paro")
        self.assertEqual(s["aviso"], "Aviso <fuente>")
        for roto in ({"dias_en_funciones": "25"}, {"dias_hasta_tener_gobierno": None}, {"marcador": {"que_es": "x", "datos": [{"id": "a"}]}},
                     {"dias_hasta_tener_gobierno": {**self.resp_seg()["dias_hasta_tener_gobierno"], "antes": [{"elecciones": "2019", "dias": "70"}]}}):
            with self.assertRaises(ValueError):
                self.seg(self.resp_seg(**roto))

    def hoy(self, investido=False, terminado=False):
        s = self.seg(self.resp_seg())
        s["dias_hasta_tener_gobierno"]["ahora"]["terminado"] = terminado
        return {"seguimiento": s, "gobierno": {"situacion": "s", "investido": investido, "presidente": {"nombre": "P"}, "ministros": []}}

    def test_dias_en_orden_cronologico_y_en_curso(self):
        html = L.render_xvi(self.hoy(), "2026-12-10")
        anios = re.findall(r"<td>(\d{4}[^<]*)</td><td>\d+</td>", html)
        self.assertEqual(anios, ["2015-16", "2019 (nov)", "2023", "2026 (en curso)"])
        self.assertIn("<td>25</td>", html)
        self.assertIn("&lt;nota&gt;", html)
        self.assertIn("Desde las elecciones &lt;hasta&gt; la investidura.", html)
        self.assertIn('href="https://x/c"', html)
        self.assertNotIn("2026 (en curso)", L.render_xvi(self.hoy(True, True), "2026-12-10"))

    def test_clave_cronologica(self):
        k = L.clave_cronologica
        self.assertEqual(k("2015-16"), (2015, 0))
        for orden in (["2019 (nov)", "2019 (abr)"], ["2019 (abr)", "2019 (nov)"]):
            self.assertEqual(sorted(orden, key=k), ["2019 (abr)", "2019 (nov)"])
        self.assertEqual(sorted(["abril de 2019", "1979"], key=k), ["1979", "abril de 2019"])
        self.assertEqual(sorted(["2019 (sept)", "2019 (Mar)", "2019"], key=k), ["2019", "2019 (Mar)", "2019 (sept)"])
        self.assertEqual(sorted(["sin año", "2023", "1979"], key=k), ["1979", "2023", "sin año"])  # sin año, al final

    def test_marcador_con_datos_incompletos_no_lanza_keyerror(self):
        r = self.resp_seg(marcador={"que_es": "x", "datos": [{"id": "a", "nombre": "A"}]})
        with self.assertRaises(ValueError):
            self.seg(r)

    def test_marcador_con_ids_dentro_y_fuera_de_la_base(self):
        base = {"tasa-paro": {"texto": "10,18 % (tercer trimestre de 2026)"}}
        actual = {"tasa-paro": {"texto": "10,3 % (cuarto trimestre de 2026)"}}
        html = L.render_xvi(self.hoy(), "2026-12-10", base, actual)
        self.assertIn("Marcador: punto de partida provisional", html)
        self.assertIn("Aviso &lt;fuente&gt;", html)
        self.assertIn("<td>10,18 % (2026-Q3)</td><td>10,18 % (tercer trimestre de 2026)</td><td>10,3 % (cuarto trimestre de 2026)</td>", html)
        self.assertIn("Otro &lt;dato&gt;</td><td>5 personas (2026)</td><td>no está en la línea base</td><td>sin dato</td>", html)
        self.assertNotIn('class="mejor"', html)
        final = L.render_xvi(self.hoy(True, True), "2026-12-10", base, actual)
        self.assertIn("<h3>Marcador desde la toma de posesión</h3>", final)
        self.assertNotIn("provisional", final)

    def test_copia_antigua_sin_los_campos_nuevos_sigue_pintando(self):
        html = L.render_xvi({"seguimiento": {"situacion": "s", "pasos": []}}, "2026-12-10")
        self.assertNotIn("Días hasta tener Gobierno", html)

    GOB = [{"comunidad": "Principado de Asturias", "presidente": "Ana <P>", "partido": "PSOE", "preside_desde": "2023-07-20", "partidos_en_el_gobierno": ["PSOE", "IU"],
            "tipo_de_gobierno": "coalición", "ultimas_elecciones": "2023-05-28", "fuente_toma_de_posesion": "https://x/toma", "como_gobierna": "texto libre"}]

    def com(self, gobiernos=None):
        r = {"gobiernos_autonomicos": self.GOB if gobiernos is None else gobiernos, "presidencias_por_partido": {}, "comprobado_el": "2026-12-20", "fuente": {"nombre": "Fuente", "url": "https://x/f"}, "como_citar": "c"}
        with mock.patch("legislatura.call_tool", return_value=r) as m:
            out = L.comunidades()
        self.assertEqual(m.call_args[0], ("gobierno", {"ver": "comunidades"}))
        return out

    def test_comunidades_guarda_la_lista_blanca(self):
        c = self.com()
        self.assertNotIn("como_gobierna", c["gobiernos"][0])
        self.assertEqual(c["gobiernos"][0]["partidos_en_el_gobierno"], ["PSOE", "IU"])
        self.assertEqual((c["comprobado_el"], c["fuente"]["url"]), ("2026-12-20", "https://x/f"))
        with self.assertRaises(ValueError):
            self.com([{"comunidad": "X", "presidente": "Y"}])
        with self.assertRaises(ValueError):
            self.com([])

    # Los nombres con que la fuente llama a las comunidades (no verificados contra la respuesta real) y las 19 páginas.
    FUENTE = ["Andalucía", "Aragón", "Principado de Asturias", "Illes Balears", "Canarias", "Cantabria", "Castilla y León", "Castilla-La Mancha", "Cataluña",
              "Comunitat Valenciana", "Extremadura", "Galicia", "La Rioja", "Comunidad de Madrid", "Región de Murcia", "Comunidad Foral de Navarra", "País Vasco",
              "Ciudad de Ceuta", "Ciudad de Melilla"]
    PAGINAS = ["Andalucía", "Aragón", "Asturias", "Baleares", "Canarias", "Cantabria", "Castilla y León", "Castilla-La Mancha", "Cataluña", "Ceuta", "Comunidad Valenciana",
               "Extremadura", "Galicia", "La Rioja", "Madrid", "Melilla", "Murcia", "Navarra", "País Vasco"]

    def test_mapeo_de_comunidades_completo(self):
        casadas = [L.comunidad_de_pagina(n) for n in self.FUENTE]
        self.assertNotIn(None, casadas, [n for n, c in zip(self.FUENTE, casadas) if c is None])  # ninguna de la fuente se queda sin página
        self.assertEqual(sorted(casadas), sorted(self.PAGINAS))  # y ninguna página se queda sin fuente
        self.assertEqual(L.comunidad_de_pagina("  CASTILLA - LA   MANCHA "), "Castilla-La Mancha")
        self.assertIsNone(L.comunidad_de_pagina("Atlantis"))
        real = pathlib.Path("data/legislatura/territorios-balance-base.json")
        if real.exists():
            nombres = set()
            for d in json.loads(real.read_text(encoding="utf-8")).values():
                nombres |= set(((d or {}).get("comunidades") or {}).get("territorios", {}))
            self.assertEqual(nombres, set(self.PAGINAS))  # las páginas que generamos son estas

    def test_bloque_en_la_pagina_de_la_comunidad(self):
        quien = L.quien_gobierna(self.com())
        self.assertEqual(quien[3], [])
        html = L.render_territorio("comunidades", "Asturias", [], {}, "aviso", quien=quien)
        h1 = html.index("</h1>")
        self.assertLess(h1, html.index("Quién gobierna"))
        self.assertLess(html.index("Quién gobierna"), html.index("Todos los territorios"))  # justo debajo del h1
        for t in ("Ana &lt;P&gt; (PSOE)", "desde el 20-7-2023", "coalición", "PSOE, IU", "Últimas elecciones: 28-5-2023", 'href="https://x/toma"', 'href="https://x/f"',
                  "Contexto: no se relaciona con los datos de esta página"):
            self.assertIn(t, html)
        self.assertNotIn("Ana <P>", html)
        self.assertEqual(L.fecha_o_texto("2023"), "2023")  # sin formato AAAA-MM-DD, el texto tal cual
        self.assertEqual(L.fecha_o_texto(2023), 2023)
        self.assertIn("La fuente no incluye el gobierno de Ceuta", L.render_territorio("comunidades", "Ceuta", [], {}, "a", quien=quien))
        self.assertNotIn("Quién gobierna", L.render_territorio("provincias", "Madrid", [], {}, "a", quien=quien))
        self.assertNotIn("Quién gobierna", L.render_territorio("comunidades", "Asturias", [], {}, "a"))  # sin datos, sin bloque
