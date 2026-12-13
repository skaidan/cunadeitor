import json
import pathlib
import tempfile
import unittest
from unittest import mock

import memoria as M


def copia(**series):
    return {i: {"serie": s} for i, s in series.items()}


class Revisiones(unittest.TestCase):
    def test_entre_copias(self):
        c = [("2026-12-09", copia(p=[["2026-Q1", 10.0, 5], ["2026-Q2", 9.0, None], ["2026-Q3", None]], q=[["2026-Q1", 1.0]])),
             ("2026-12-10", copia(p=[["2026-Q1", 10.0, 5], ["2026-Q2", 9.5, None], ["2026-Q3", 3.0], ["2026-Q4", 4.0]], q=[["2026-Q1", 0.5]], nuevo=[["2026-Q1", 1]])),
             ("2026-12-11", copia(p=[["2026-Q2", 9.5]], q=[["2026-Q1", 0.5]]))]
        r = M.revisiones(c)
        self.assertEqual([(x["id"], x["periodo"], x["antes"], x["ahora"], x["diferencia"], x["visto"]) for x in r],
                         [("p", "2026-Q2", 9.0, 9.5, 0.5, "2026-12-10"), ("q", "2026-Q1", 1.0, 0.5, -0.5, "2026-12-10")])
        # un indicador que falta un día y vuelve revisado no pierde la revisión
        c2 = [("2026-12-09", copia(p=[["2026-Q1", 10.0]])), ("2026-12-10", copia(q=[["2026-Q1", 1.0]])), ("2026-12-11", copia(p=[["2026-Q1", 11.0]]))]
        self.assertEqual([(x["id"], x["antes"], x["ahora"], x["visto"]) for x in M.revisiones(c2)], [("p", 10.0, 11.0, "2026-12-11")])
        self.assertEqual(M.revisiones(c[:1]), [])
        self.assertEqual(M.revisiones([]), [])

    def test_decimales_con_notacion_cientifica(self):
        self.assertEqual((M.decimales(2e-05), M.decimales(3.337), M.decimales(101), M.decimales(28050.0), M.decimales(1e22)), (5, 3, 0, 0, 0))
        base = {"e": {"edicion": "x", "serie": [["p", 2e-05]]}}
        self.assertEqual(len(M.revisiones_base(base, copia(e=[["p", 5e-05]]), "d")), 1)
        self.assertEqual(M.revisiones_base(base, copia(e=[["p", 2.4e-05]]), "d"), [])

    def test_base_ignora_redondeo(self):
        base = {"e": {"edicion": "2026-11-30", "serie": [["2023-01", 3.337], ["2023-02", 101], ["2023-03", 101], ["2023-04", 45]]}}
        actual = copia(e=[["2023-01", 3.3370455], ["2023-02", 101.5], ["2023-03", 101.6], ["2023-04", 46.2]], otro=[["x", 1]])
        r = M.revisiones_base(base, actual, "2026-12-10")
        self.assertEqual([(x["periodo"], x["desde"]) for x in r], [("2023-03", "2026-11-30"), ("2023-04", "2026-11-30")])


class Previsiones(unittest.TestCase):
    def test_cambio_entre_ediciones(self):
        e = [{"edicion": "a", "prevision": 2.0}, {"edicion": "b", "prevision": 2.5}]
        self.assertEqual(M.cambio_entre_ediciones(e), (e[1], e[0], 0.5))
        self.assertEqual(M.cambio_entre_ediciones(e[:1]), (e[0], None, None))

    def test_guarda_solo_si_cambia(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            self.assertTrue(M.guardar_si_cambia(d, "2026-12-10", {"2024": {"a": 1}}))
            self.assertFalse(M.guardar_si_cambia(d, "2026-12-11", {"2024": {"a": 1}}))
            self.assertFalse((d / "data" / "2026-12-11").exists())
            self.assertTrue(M.guardar_si_cambia(d, "2026-12-12", {"2024": {"a": 2}}))
            self.assertEqual(M.ultima_previsiones(d), {"2024": {"a": 2}})

    def test_pide_las_cinco_variables_por_anio_en_serie(self):
        with mock.patch("memoria.call_tool", return_value={}) as m:
            self.assertEqual(list(M.pedir_previsiones()), ["2024", "2025", "2026", "2027"])
        self.assertEqual([c.args[1] for c in m.call_args_list], [{"anio": a} for a in M.ANIOS])

    def test_render_con_y_sin_dato_real(self):
        r = {"aviso": "Son previsiones, no datos: <x>", "como_citar": "cita", "por_variable": [
            {"variable": "Paro", "unidad": "%", "que_se_compara": "q", "dato_real": {"texto": "10 %", "url": "https://u", "fuente": "INE"},
             "previsiones": [{"organismo": "FMI", "ediciones": [{"edicion": "e1", "prevision": 10.8, "desvio": 0.33}]}]},
            {"variable": "PIB<", "unidad": "%", "que_se_compara": "q", "aun_sin_dato_real": "Aún no.",
             "previsiones": [{"organismo": "OCDE", "ediciones": [{"edicion": "o1", "prevision": 2.0}, {"edicion": "o2", "prevision": 2.5}]},
                             {"organismo": "Vacío", "ediciones": []}]}]}
        html = M.render_previsiones({"2025": r})
        self.assertIn("Son previsiones, no datos: &lt;x&gt;", html)
        self.assertIn("+0,33", html)
        self.assertIn("+0,50 frente a o1", html)
        self.assertIn("PIB&lt;", html)
        self.assertIn("Todavía no hay", M.render_previsiones(None))


class Paginas(unittest.TestCase):
    def test_encuestas_ordenadas(self):
        e = lambda n, err, **k: {"empresa": n, "medio": "M", "dias_antes_de_votar": 1, "error_cuatro_grandes_puntos": err,
                                 "error_medio_puntos": 0.5, "error_medio_escanos": 1.5, "acerto_el_ganador": True,
                                 "detalle": ["PP: <x>"], **k}
        r = {"elecciones": "2026-11-29", "que_se_compara": "qs", "aviso": "Comparado con provisional.", "atribucion": "Wikipedia",
             "empresas": [e("Malo", 3.0), e("Sin", None), e("Bueno", 0.4, url="https://u")]}
        html = M.render_encuestas({2026: r})
        self.assertLess(html.index("Bueno"), html.index("Malo"))
        self.assertLess(html.index("Malo"), html.index("Sin"))
        self.assertIn("Comparado con provisional.", html)
        self.assertIn("PP: &lt;x&gt;", html)
        self.assertIn("0,40", html)

    def test_enlaces_relativos_y_portada(self):
        paginas = [M.render_index(), M.render_revisiones([], [], {}), M.render_previsiones(None), M.render_encuestas({})]
        for h in paginas:
            self.assertIn('<a href="../">Inicio</a>', h)
            self.assertNotIn('href="/', h)
        self.assertIn("Todavía no se ha detectado", paginas[1])
        for p in ("revisiones", "previsiones", "encuestas"):
            self.assertIn(f'href="{p}.html"', paginas[0])

    def test_revisiones_resumen(self):
        rb = [{"id": "p", "desde": "2026-11-30", "periodo": "2026-Q1", "antes": 1.0, "ahora": 2.0, "diferencia": 1.0, "visto": "2026-12-10"}]
        rc = [{"id": "p", "periodo": "2026-Q2", "antes": 3.0, "ahora": 2.0, "diferencia": -1.0, "visto": "2026-12-11"}]
        html = M.render_revisiones(rc, rb, {"p": "Paro <b>"})
        self.assertIn("<td>Paro &lt;b&gt;</td><td>2</td><td>1</td><td>1</td>", html)
        self.assertLess(html.index("2026-12-11"), html.index("2026-12-10"))


class Salida(unittest.TestCase):
    def test_fallo_del_dia_es_error_pero_fijados_no(self):
        with tempfile.TemporaryDirectory() as d, mock.patch("builtins.print"):
            d = pathlib.Path(d)
            with mock.patch("memoria.call_tool", side_effect=RuntimeError("caído")):
                self.assertEqual(list(M.main(d)), ["previsiones"])  # las encuestas fijadas fallan pero solo se anotan
            self.assertTrue((d / "site" / "memoria" / "index.html").exists())
            r = {"aviso": "a", "por_variable": [], "elecciones": "e", "que_se_compara": "q", "empresas": []}
            with mock.patch("memoria.call_tool", return_value=r):
                self.assertEqual(M.main(d), {})
            self.assertTrue((d / "data" / "memoria" / "encuestas-acierto-2026.json").exists())
            e = json.loads((d / "data" / "estado.json").read_text())["scripts"]["memoria"]
            self.assertEqual(set(e), {"series_base", "encuestas", "previsiones"})
            self.assertEqual(e["previsiones"]["n_fallos"], 0)


if __name__ == "__main__":
    unittest.main()
