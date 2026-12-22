import io
import json
import pathlib
import tempfile
import unittest
import urllib.error
from unittest import mock
import cunadeitor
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

class Rpc(unittest.TestCase):
    """rpc reintenta los fallos pasajeros (502, 503, 504, red, timeout) con las pausas de ESPERAS y nada más."""

    def http(self, codigo):
        return urllib.error.HTTPError("u", codigo, "x", {}, io.BytesIO(b""))

    def respuesta(self):
        r = mock.MagicMock()
        r.__enter__.return_value.read.return_value = b'{"result": {"ok": 1}}'
        return r

    def llamar(self, efectos, **kw):
        esperas = []
        with mock.patch("cunadeitor.urllib.request.urlopen", side_effect=efectos) as u:
            try:
                r = cunadeitor.rpc("m", {}, esperar=esperas.append, **kw)
            except Exception as e:
                r = e
        return r, esperas, u.call_count

    def test_502_se_reintenta_y_acaba_bien(self):
        r, esperas, n = self.llamar([self.http(502), self.http(503), self.respuesta()])
        self.assertEqual(r, {"result": {"ok": 1}})
        self.assertEqual((esperas, n), ([2, 5], 3))

    def test_un_solo_reintento_basta(self):
        r, esperas, n = self.llamar([self.http(504), self.respuesta()])
        self.assertEqual((r, esperas, n), ({"result": {"ok": 1}}, [2], 2))

    def test_tres_502_acaban_en_error(self):
        r, esperas, n = self.llamar([self.http(502), self.http(502), self.http(502)])
        self.assertIsInstance(r, urllib.error.HTTPError)
        self.assertEqual((r.code, esperas, n), (502, [2, 5], 3))

    def test_404_500_y_400_no_se_reintentan(self):
        for codigo in (404, 500, 400):
            r, esperas, n = self.llamar([self.http(codigo), self.respuesta()])
            self.assertEqual((r.code, esperas, n), (codigo, [], 1), codigo)

    def test_red_y_timeout_se_reintentan(self):
        r, esperas, n = self.llamar([urllib.error.URLError("sin red"), TimeoutError("t"), self.respuesta()])
        self.assertEqual((r, esperas, n), ({"result": {"ok": 1}}, [2, 5], 3))
        r, esperas, n = self.llamar([TimeoutError("t")] * 3)
        self.assertIsInstance(r, TimeoutError)
        self.assertEqual((esperas, n), ([2, 5], 3))

    def test_sin_reintentar(self):
        r, esperas, n = self.llamar([self.http(503), self.respuesta()], reintentar=False)
        self.assertEqual((r.code, esperas, n), (503, [], 1))

    def test_contrato_desactiva_el_reintento_de_rpc(self):
        import contrato
        with mock.patch("cunadeitor.urllib.request.urlopen", side_effect=[self.http(503)] * 20) as u, mock.patch("cunadeitor.time.sleep") as dormir:
            contrato.ejecutar(tabla=[], esperar=lambda s: None)
        self.assertEqual(u.call_count, contrato.REINTENTOS + 1)  # los reintentos son solo los de contrato.pedir
        dormir.assert_not_called()


if __name__ == "__main__":
    unittest.main()
