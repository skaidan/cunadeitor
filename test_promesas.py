import json
import pathlib
import tempfile
import unittest
from unittest import mock

import promesas as P

HOY = "2026-12-10"


def obj(valor, sentido, limite=None):
    return {"valor": valor, "sentido": sentido, **({"fecha_limite": limite} if limite else {})}


class Estado(unittest.TestCase):
    def test_baja(self):
        e = P.estado_indicador
        self.assertEqual(e(10, 8, obj(8, "baja"), HOY), ("cumplida", 1.0))
        self.assertEqual(e(10, 7, obj(8, "baja"), HOY)[0], "cumplida")
        self.assertEqual(e(10, 9, obj(8, "baja"), HOY), ("en_camino", 0.5))
        self.assertEqual(e(10, 10, obj(8, "baja"), HOY), ("sin_avance", 0.0))
        self.assertEqual(e(10, 11, obj(8, "baja"), HOY), ("en_contra", -0.5))

    def test_sube_y_alcanzar(self):
        e = P.estado_indicador
        self.assertEqual(e(10, 12, obj(14, "sube"), HOY), ("en_camino", 0.5))
        self.assertEqual(e(10, 9, obj(14, "sube"), HOY)[0], "en_contra")
        self.assertEqual(e(10, 14, obj(14, "alcanzar"), HOY)[0], "cumplida")
        self.assertEqual(e(10, 15, obj(14, "alcanzar"), HOY)[0], "cumplida")  # llega desde abajo y lo supera
        self.assertEqual(e(10, 6, obj(14, "alcanzar"), HOY)[0], "en_contra")
        self.assertEqual(e(10, 9, obj(8, "alcanzar"), HOY)[0], "en_camino")  # desde arriba

    def test_sin_datos_y_vencida(self):
        e = P.estado_indicador
        self.assertEqual(e(None, 8, obj(8, "baja"), HOY), ("sin_datos", None))
        self.assertEqual(e(10, None, obj(8, "baja"), HOY)[0], "sin_datos")
        self.assertEqual(e(10, 9, obj(8, "baja", "2026-12-09"), HOY)[0], "vencida")
        self.assertEqual(e(10, 9, obj(8, "baja", "2026-12-10"), HOY)[0], "en_camino")  # el día límite aún cuenta
        self.assertEqual(e(10, 8, obj(8, "baja", "2026-12-09"), HOY)[0], "cumplida")  # cumplida gana a vencida

    def test_objetivo_igual_a_la_base_sin_cumplir(self):
        self.assertEqual(P.estado_indicador(10, 11, obj(10, "baja"), HOY)[0], "en_contra")

    def test_veredicto_manual_sustituye(self):
        p = {"tipo": "indicador", "indicador": "x", "objetivo": obj(8, "baja"), "veredicto": "en_contra"}
        self.assertEqual(P.estado(p, {"x": {"valor": 10}}, {"x": {"valor": 9}}, HOY)[0], "en_contra")
        self.assertEqual(P.estado({"tipo": "ley"}, {}, {}, HOY), ("pendiente", None))
        self.assertEqual(P.estado({"tipo": "otra", "veredicto": "cumplida"}, {}, {}, HOY)[0], "cumplida")


class Salida(unittest.TestCase):
    def test_vacio(self):
        html = P.render_index([], {}, {}, {}, HOY)
        self.assertIn("Todavía no hay promesas registradas", html)
        self.assertIn('href="../"', html)
        self.assertNotIn('href="/', html)

    def test_agrupa_escapa_y_cuenta(self):
        ps = [("a", {"partido": "P<1>", "fuente": "https://f", "cita": "x <b>", "fecha": "2026-11-01", "tipo": "indicador",
                     "indicador": "x", "objetivo": obj(8, "baja")}),
              ("b", {"partido": "P<1>", "fuente": "https://f", "cita": "y", "fecha": "2026-11-01", "tipo": "ley", "consulta": "q"}),
              ("c", {"partido": "Q", "fuente": "https://f", "cita": "z", "fecha": "2026-11-01", "tipo": "otra"})]
        base, actual = {"x": {"valor": 10, "texto": "10"}}, {"x": {"valor": 9, "texto": "9"}}
        ev = {"b": {"encontradas": 1, "normas": [{"titulo": "Ley <2>", "fecha": "2026-12-01", "enlace": "https://boe"}]}}
        html = P.render_index(ps, base, actual, ev, HOY)
        self.assertIn("P&lt;1&gt;", html)
        self.assertNotIn("<b>", html)
        self.assertIn("Ley &lt;2&gt;", html)
        self.assertIn("en camino: 1", html)
        self.assertIn("pendiente de revisar: 2", html)
        self.assertIn("Progreso: 50 %", html)

    def test_cargar_salta_las_invalidas(self):
        ok = {"partido": "P", "fuente": "f", "cita": "c", "fecha": "d", "tipo": "indicador", "indicador": "x", "objetivo": obj(8, "baja")}
        malas = {"a": {"partido": "P", "tipo": "ley"}, "b": {**ok, "objetivo": obj("8", "baja")}, "c": {**ok, "objetivo": obj(8, "bajar")},
                 "d": {**ok, "objetivo": obj(True, "baja")}, "e": {**ok, "objetivo": 8}, "f": [1]}
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for k, v in malas.items():
                (d / f"{k}.json").write_text(json.dumps(v))
            (d / "g.json").write_text("{no es json")
            (d / "z.json").write_text(json.dumps(ok))
            with mock.patch("sys.stderr") as err:
                self.assertEqual([i for i, _ in P.cargar(d)], ["z"])
            self.assertGreaterEqual(err.write.call_count, 7)

    def test_main_genera_pagina_con_una_mala(self):
        with tempfile.TemporaryDirectory() as d, mock.patch("builtins.print"):
            d = pathlib.Path(d)
            (d / "promesas").mkdir()
            (d / "promesas" / "m.json").write_text("{")
            self.assertEqual(P.main(d, HOY), {})
            self.assertIn("Todavía no hay", (d / "site" / "promesas" / "index.html").read_text())

    def test_main_guarda_evidencia_una_vez(self):
        with tempfile.TemporaryDirectory() as d, mock.patch("builtins.print"):
            d = pathlib.Path(d)
            (d / "promesas").mkdir()
            (d / "promesas" / "l.json").write_text(json.dumps({"partido": "P", "fuente": "f", "cita": "c", "fecha": "d", "tipo": "ley", "consulta": "q"}))
            r = {"encontradas": 1, "leyes": [{"titulo": "T", "fecha": "2026-12-01", "enlace": "e", "otro": 1}]}
            with mock.patch("promesas.call_tool", return_value=r) as m:
                self.assertEqual(P.main(d, HOY), {})
                P.main(d, HOY)
            self.assertEqual(m.call_count, 1)
            self.assertEqual(json.loads((d / "data" / HOY / "promesas.json").read_text())["l"]["normas"][0], {"titulo": "T", "fecha": "2026-12-01", "enlace": "e"})
            with mock.patch("promesas.call_tool", side_effect=RuntimeError("caído")):
                (d / "data" / HOY / "promesas.json").unlink()
                self.assertEqual(list(P.main(d, HOY)), ["l"])


if __name__ == "__main__":
    unittest.main()
