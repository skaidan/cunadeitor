import unittest
from cunadeitor import parse_sse, render

class T(unittest.TestCase):
    def test_parse_sse(self):
        self.assertEqual(parse_sse('event: message\ndata: {"id": 1}\n\n'), {"id": 1})
        self.assertEqual(parse_sse('{"id": 2}'), {"id": 2})

    def test_render_escapes_and_includes_data(self):
        data = {
            "resumen_de_espana": {"cifras_principales": [{"nombre": "Paro <b>", "ultimo_dato": "10 %", "fuente": "INE", "enlace": "https://x"}]},
            "ultimos_datos": {"publicaciones": [{"fecha": "2026-12-04", "que_se_publico": "IPC", "periodo": "nov", "organismo": "INE", "indicadores": [{"nombre": "IPC", "ultimo_dato": "4 %"}]}]},
            "proximas_publicaciones": {"publicaciones": [{"fecha": "2026-12-15", "hora": "09:00", "que_se_publica": "EPA", "periodo": "T4", "organismo": "INE"}]},
        }
        html = render("2026-12-10", data)
        self.assertIn("Paro &lt;b&gt;", html)
        self.assertIn("IPC: 4 %", html)
        self.assertIn("09:00 · EPA", html)

if __name__ == "__main__":
    unittest.main()
