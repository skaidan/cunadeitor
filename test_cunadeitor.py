import json
import pathlib
import tempfile
import unittest
from cunadeitor import SNAPSHOT_TOOLS, generar_informes, parse_sse, render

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

    def test_generar_informes_sin_red(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            for day, tools in [("2026-12-08", SNAPSHOT_TOOLS), ("2026-12-10", SNAPSHOT_TOOLS), ("2026-12-09", SNAPSHOT_TOOLS[:2])]:
                (root / "data" / day).mkdir(parents=True)
                for tool in tools:
                    (root / "data" / day / f"{tool}.json").write_text(json.dumps({}))
            self.assertEqual(generar_informes(root), ["2026-12-10", "2026-12-08"])
            informes = root / "site" / "informes"
            self.assertTrue((informes / "2026-12-08.html").exists())
            self.assertFalse((informes / "2026-12-09.html").exists())
            indice = (informes / "index.html").read_text()
            self.assertLess(indice.index("2026-12-10"), indice.index("2026-12-08"))
            self.assertIn('href="../legislatura/"', (informes / "2026-12-10.html").read_text())

    def test_sin_enlaces_absolutos(self):
        vacio = {t: {} for t in SNAPSHOT_TOOLS}
        for html in (render("2026-12-10", vacio), render("2026-12-10", vacio, "../")):
            self.assertNotIn('href="/', html)
        self.assertIn('href="legislatura/"', render("2026-12-10", vacio))

if __name__ == "__main__":
    unittest.main()
