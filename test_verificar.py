import unittest
from unittest import mock
import verificar
from verificar import contraste_actual, escala, periodo_desde, render_decl

NC = lambda v: {"veredicto": "no_comprobable", "dato_actual": {"valor": v}}

class T(unittest.TestCase):
    def test_contraste(self):
        madrid = {"valor": 3, "unidad": "millones de personas", "matiz": "mas_de"}
        self.assertTrue(contraste_actual(madrid, NC(3486621)))
        self.assertFalse(contraste_actual(madrid, NC(2900000)))
        self.assertTrue(contraste_actual({"valor": 10, "unidad": "%", "matiz": "menos_de"}, NC(9.5)))
        self.assertTrue(contraste_actual({"valor": 3.5, "unidad": "millones", "matiz": "aproximada"}, NC(3486621)))
        self.assertFalse(contraste_actual({"valor": 3.4, "unidad": "millones"}, NC(3486621)))  # exacta: 1 %

    def test_contraste_no_aplica(self):
        self.assertIsNone(contraste_actual({"valor": 3}, {"veredicto": "coincide", "dato_actual": {"valor": 3}}))
        self.assertIsNone(contraste_actual({"valor": 3, "tipo": "variacion"}, NC(3)))
        self.assertIsNone(contraste_actual({"valor": 3}, {"veredicto": "no_comprobable"}))

    def test_escala(self):
        for u, f in [("mil euros", 1e3), ("miles", 1e3), ("millón de personas", 1e6), ("millones", 1e6),
                     ("mil millones de euros", 1e9), ("miles de millones", 1e9), ("billones", 1e12),
                     ("milímetros", 1), ("%", 1), (None, 1)]:
            self.assertEqual(escala(u), f, u)

    def test_escala_dato_oficial(self):
        pib = {"veredicto": "no_comprobable", "dato_actual": {"valor": 1600000}, "dato": {"unidad": "millones de euros"}}
        self.assertTrue(contraste_actual({"valor": 1.6, "unidad": "billones de euros"}, pib))

    def test_variacion(self):
        r = {"veredicto": "no_comprobable", "variacion_actual": {"diferencia": -0.3, "diferencia_pct": 0.84}}
        self.assertTrue(contraste_actual({"valor": 1, "unidad": "%", "tipo": "variacion"}, r))  # 1 redondea 0,84
        self.assertFalse(contraste_actual({"valor": 0.5, "unidad": "%", "tipo": "variacion"}, r))
        self.assertFalse(contraste_actual({"valor": 1, "unidad": "%", "tipo": "variacion", "sentido": "baja"}, r))
        self.assertTrue(contraste_actual({"valor": 0.3, "unidad": "puntos", "tipo": "variacion", "sentido": "baja"}, r))
        self.assertTrue(contraste_actual({"valor": 0.5, "unidad": "%", "tipo": "variacion", "matiz": "mas_de"}, r))
        self.assertIsNone(contraste_actual({"valor": 1, "tipo": "variacion"}, NC(3)))

    def test_periodo_desde(self):
        self.assertEqual(periodo_desde("hace un año", "2026-Q4"), "2025-T4")
        self.assertEqual(periodo_desde("en 5 años", "2026-03"), "2021-03")
        self.assertEqual(periodo_desde("2019-Q1", "2026"), "2019-T1")
        self.assertIsNone(periodo_desde("desde que gobiernan", "2026"))

    def test_votacion(self):
        resp = {"encontradas": 1, "votaciones": [{"id": "1", "fecha": "2026-10-02", "asunto": "RDL 27/2026",
                "voto_de_cada_grupo": {"PP": "no", "PSOE": "sí"}}]}
        with mock.patch.object(verificar, "call_tool", return_value=resp) as call:
            v = lambda g, voto: verificar.verificar_votacion(
                {"tipo": "votacion", "cita": "c", "consulta": "27/2026", "grupo": g, "voto": voto})
            v("PP", "no")
            call.assert_called_with("buscar_votaciones", {"consulta": "27/2026", "limite": 5})
            self.assertEqual(v("pp", "no")["veredicto"], "coincide")
            self.assertEqual(v("PSOE", "si")["veredicto"], "coincide")
            self.assertEqual(v("PSOE", "no")["veredicto"], "no_coincide")
        with mock.patch.object(verificar, "call_tool", return_value={**resp, "encontradas": 73}):
            self.assertEqual(v("PP", "no")["veredicto"], "no_comprobable")

    def test_ley_veredicto_de_la_declaracion(self):
        decl = {"persona": "p", "fecha": "2026-01-01", "afirmaciones": [
            {"tipo": "ley", "cita": "esa ley sube el IVA", "ley": "x", "veredicto": "no_coincide", "explicacion": "no toca el IVA"},
            {"tipo": "ley", "cita": "otra", "ley": "y"}]}
        res = {"cifras": [], "afirmaciones": [{"cita": "esa ley sube el IVA", "evidencia": {"titulo": "RDL"}}, {"cita": "otra"}]}
        html = render_decl(decl, res)
        self.assertIn("no toca el IVA", html)
        self.assertIn("Pendiente de revisar", html)
        self.assertEqual(dict(verificar.recuento(decl, res)), {"no_coincide": 1, "no_comprobable": 1})

    def test_render_escapa(self):
        decl = {"persona": "<x>", "fecha": "2026-01-01", "texto": "t", "cifras": [{"valor": 1}]}
        res = {"cifras": [{"cita": "c", "veredicto": "coincide", "veredicto_texto": "Coincide"}]}
        self.assertIn("&lt;x&gt;", render_decl(decl, res))

class Enlaces(unittest.TestCase):
    def test_sin_enlaces_absolutos(self):
        self.assertNotIn('href="/', verificar.render_index([]))

if __name__ == "__main__":
    unittest.main()
