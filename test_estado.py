import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import estado as E
import legislatura as L

HOY = datetime.date(2026, 12, 12)


def sobre(descarga=True, titulares=True, hora="06:28"):
    return {"datos_actualizados": "2026-12-12T14:30:57.000Z",
            "control_de_calidad": {"datos_retenidos_ahora": 0, "indicadores_que_no_estan_al_dia": 9,
                                   "recogida": {"ultima_descarga_completa": {"el": f"12 de diciembre a las {hora}", "hace_horas": 8.9, "al_dia": descarga},
                                                "titulares_recogidos": {"el": "x", "hace_horas": 1, "al_dia": titulares},
                                                "comprobado": "12 de diciembre a las 15:22", "que_es": "Cada hora..."}}}


def cand(id_, fecha):
    return {"id": id_, "fecha": fecha, "noticia": "n" + id_, "medio": "M", "titular": "Sube un 5 %", "url": "u"}


class Estado(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def test_resumen_sin_horas_y_tolerante(self):
        r = E.resumen_mcp(sobre(), HOY)
        self.assertEqual(r["consultado_el"], "2026-12-12")
        self.assertNotIn("hace_horas", json.dumps(r))
        self.assertNotIn("comprobado", json.dumps(r))
        self.assertEqual(E.resumen_mcp({}, HOY)["recogida"]["titulares_recogidos"], {"el": None, "al_dia": None})

    def test_mcp_solo_se_reescribe_si_cambia_el_dia_o_al_dia(self):
        previo = E.resumen_mcp(sobre(), HOY)
        self.assertIs(E.actualizar_mcp(previo, sobre(hora="09:00"), HOY), previo)
        self.assertEqual(E.actualizar_mcp(previo, sobre(descarga=False), HOY)["recogida"]["ultima_descarga_completa"]["al_dia"], False)
        self.assertEqual(E.actualizar_mcp(previo, sobre(), datetime.date(2026, 12, 13))["consultado_el"], "2026-12-13")

    def test_main_guarda_mcp_y_conserva_scripts(self):
        L.anotar(self.root, "memoria", {"previsiones": {}}, HOY)
        with mock.patch("estado.call_tool", return_value=sobre()), mock.patch("builtins.print"):
            E.main(self.root, HOY)
        d = json.loads((self.root / "data" / "estado.json").read_text())
        self.assertEqual(d["mcp"]["consultado_el"], "2026-12-12")
        self.assertIn("memoria", d["scripts"])
        self.assertTrue((self.root / "site" / "estado.html").exists())

    def test_mcp_caido_conserva_el_anterior_y_lo_dice(self):
        L.guardar(self.root / "data" / "estado.json", {"mcp": E.resumen_mcp(sobre(), datetime.date(2026, 12, 10))})
        with mock.patch("estado.call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"):
            E.main(self.root, HOY)
        html = (self.root / "site" / "estado.html").read_text()
        self.assertIn("No se pudo consultar hoy; último dato del 2026-12-10", html)
        self.assertEqual(json.loads((self.root / "data" / "estado.json").read_text())["mcp"]["consultado_el"], "2026-12-10")

    def test_mcp_no_consultable_y_data_vacio(self):
        with mock.patch("estado.call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"):
            E.main(self.root, HOY)  # no revienta sin data/ ni estado.json
        html = (self.root / "site" / "estado.html").read_text()
        self.assertIn("no hay ningún dato anterior", html)
        self.assertIn("sin copias", html)
        self.assertIn("sin registro", html)
        self.assertNotIn("va con retraso", html)

    def test_aviso_si_la_recogida_no_esta_al_dia(self):
        mala = E.resumen_mcp(sobre(descarga=False), HOY)
        self.assertIn("puede no serlo", E.render_mcp(mala, HOY))
        self.assertNotIn("puede no serlo", E.render_mcp(E.resumen_mcp(sobre(), HOY), HOY))

    def test_bloques_con_y_sin_fallos_esperados_y_escape(self):
        L.anotar(self.root, "legislatura", {"actual": {}, "linea_base": {"x": "a"}, "contexto": {"y": "<b>mal</b>"}}, HOY)
        L.anotar(self.root, "memoria", {"previsiones": {}}, datetime.date(2026, 12, 11))
        html = E.render_bloques(L.leer(self.root / "data" / "estado.json")["scripts"], HOY)
        self.assertIn("&lt;b&gt;mal&lt;/b&gt;", html)
        self.assertNotIn("<b>mal", html)
        self.assertEqual(html.count("esperado:"), 1)  # solo linea_base
        self.assertEqual(html.count("no se ha ejecutado hoy"), 1)  # memoria/previsiones, de ayer (los bloques sin registro no cuentan)
        L.anotar(self.root, "legislatura", {"actual": {}}, datetime.date(2026, 12, 13))
        self.assertIn("2026-12-12", E.render_bloques(L.leer(self.root / "data" / "estado.json")["scripts"], HOY + datetime.timedelta(days=1)))

    def test_copias_con_retraso_salvo_previsiones(self):
        for dia, f in (("2026-12-11", "indicadores"), ("2026-12-12", "ue"), ("2026-12-10", "previsiones")):
            L.guardar(self.root / "data" / dia / f"{f}.json", {})
        L.guardar(self.root / "data" / "2026-12-09" / "indicadores.json", {})
        c = E.copias_diarias(self.root)
        self.assertEqual((c["indicadores"], c["ue"], c["politica"]), ("2026-12-11", "2026-12-12", None))
        html = E.render_copias(c, HOY)
        self.assertEqual(html.count("con retraso"), 1)
        self.assertIn("solo se guarda cuando cambia", html)

    def test_parametros_solo_se_guarda_si_cambia_y_oficial_esta_en_bloques(self):
        self.assertIn("parametros", E.SOLO_SI_CAMBIA)
        self.assertIsInstance(E.SOLO_SI_CAMBIA, (set, frozenset))
        L.guardar(self.root / "data" / "2026-12-10" / "parametros.json", {})  # un día con solo parametros.json
        c = E.copias_diarias(self.root)
        self.assertEqual(c["parametros"], "2026-12-10")
        self.assertEqual(c["indicadores"], None)
        html = E.render_copias(c, HOY)
        self.assertIn("Parámetros oficiales", html)
        self.assertIn("solo se guarda cuando cambia", html)
        self.assertNotIn("con retraso", html.split("Parámetros oficiales")[1].split("</tr>")[0])
        L.anotar(self.root, "oficial", {"boe": {"2026-12-09": "<i>caído</i>"}, "parametros_base": {}, "parametros": {}}, HOY)
        html = E.render_bloques(L.leer(self.root / "data" / "estado.json")["scripts"], HOY)
        self.assertIn("BOE diario", html)
        self.assertIn("&lt;i&gt;caído", html)

    def test_titulares_aviso_solo_con_mas_de_un_dia(self):
        L.guardar(self.root / "data/titulares/candidatos/2026-12-11.json", [cand("a", "2026-12-11")])
        t = E.estado_titulares(self.root)
        self.assertEqual((t["pendientes"], t["mas_antiguo"], t["ultima_verificacion"]), (1, "2026-12-11", None))
        self.assertNotIn("va con retraso", E.render_titulares(t, HOY))
        self.assertIn("no hay verificación, y eso es normal", E.render_titulares(t, HOY))
        L.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("b", "2026-12-10")])
        t = E.estado_titulares(self.root)
        self.assertIn("va con retraso", E.render_titulares(t, HOY))
        self.assertNotIn("va con retraso", E.render_titulares({**t, "mas_antiguo": None, "pendientes": 0}, HOY))

    def test_titulares_ultimas_fechas(self):
        L.guardar(self.root / "data/titulares/candidatos/2026-12-10.json", [cand("a", "2026-12-10")])
        L.guardar(self.root / "data/titulares/extraccion/2026-12-10.json", {"a": {"cifras": []}})
        L.guardar(self.root / "data/titulares/verificados/2026-12-10.json", {"a": {"cifras": [], "verificado_el": "2026-12-11"}})
        t = E.estado_titulares(self.root)
        self.assertEqual((t["pendientes"], t["ultima_extraccion"], t["ultima_verificacion"]), (0, "2026-12-10", "2026-12-11"))


if __name__ == "__main__":
    unittest.main()
