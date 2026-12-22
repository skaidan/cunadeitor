import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import feed
import informes as I


def proximo(organismo="Banco de España", fecha="2027-02-04", informe="Informe", **kw):
    return {"fecha": fecha, "fecha_texto": "4 de febrero de 2027", "organismo": organismo, "informe": informe,
            "enlace_del_organismo": f"https://example.org/{informe}", "datos_relacionados": ["https://comovaespana.es/indicador/tasa-paro/"], **kw}


def publicado(organismo="Banco de España", enlace="https://example.org/a", visto="2026-12-22T10:31:12Z", **kw):
    return {"organismo": organismo, "informe": f"Informe {enlace[-1]}", "visto": visto, "enlace": enlace, "articulo": "Texto hecho con IA",
            "datos_relacionados": ["https://comovaespana.es/indicador/tasa-paro/"], **kw}


def respuesta(proximos=(), ultimos=()):
    return {"proximos": list(proximos), "ultimos_publicados": list(ultimos), "articulos": [{"generado_con_ia": True}], "organismos_vigilados": [],
            "aviso": "A", "hora": "Hora peninsular española.", "como_citar": "Cita."}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, r, hoy=datetime.date(2026, 12, 22)):
        with mock.patch.object(I, "call_tool", side_effect=r if isinstance(r, Exception) else None, return_value=None if isinstance(r, Exception) else r) as m, \
                mock.patch("builtins.print"):
            self.codigo = I.main(self.root, hoy)
        self.llamada = m.call_args
        return self.codigo

    def copias(self):
        return sorted(p.name for p in (self.root / "data" / "informes").glob("????-??-??.json")) if (self.root / "data" / "informes").exists() else []

    def estado(self):
        p = self.root / "data" / "estado.json"
        return json.loads(p.read_text(encoding="utf-8"))["scripts"]["informes"] if p.exists() else {}

    def acumulado(self):
        return json.loads((self.root / "data" / "informes" / "publicados.json").read_text(encoding="utf-8"))


class Recogida(Base):
    def test_pide_120_dias_y_filtra_organismos(self):
        r = respuesta([proximo("Banco de España"), proximo("OCU", informe="Estudio"), proximo("Funcas", informe="Panel"), proximo("FMI", informe="WEO")],
                      [publicado("OCDE", "https://example.org/o"), publicado("OCU", "https://example.org/u"), publicado("Funcas", "https://example.org/f")])
        self.assertEqual(self.correr(r), 0)
        self.assertEqual(self.llamada.args, ("informes_de_organismos", {"dias": 120}))
        d = json.loads((self.root / "data" / "informes" / "2026-12-22.json").read_text(encoding="utf-8"))
        self.assertEqual([p["organismo"] for p in d["proximos"]], ["Banco de España", "FMI"])
        self.assertEqual([p["organismo"] for p in d["ultimos_publicados"]], ["OCDE"])
        self.assertEqual(d["como_citar"], "Cita.")
        self.assertEqual(self.estado()["organismos"]["n_fallos"], 0)  # OCU y Funcas son conocidos: sin aviso

    def test_organismo_desconocido_se_descarta_y_se_anota(self):
        self.correr(respuesta([proximo("Banco de Francia"), proximo("OCDE")], [publicado("Otro", "https://example.org/x")]))
        d = json.loads((self.root / "data" / "informes" / "2026-12-22.json").read_text(encoding="utf-8"))
        self.assertEqual([p["organismo"] for p in d["proximos"]], ["OCDE"])
        self.assertEqual(d["ultimos_publicados"], [])
        e = self.estado()["organismos"]
        self.assertEqual(e["n_fallos"], 2)
        self.assertIn("Banco de Francia", e["fallos"])
        self.assertEqual(self.estado()["recogida"]["n_fallos"], 0)

    def test_sin_campos_de_ia_en_lo_guardado(self):
        self.correr(respuesta([proximo()], [publicado()]))
        todo = "".join(p.read_text(encoding="utf-8") for p in (self.root / "data" / "informes").glob("*.json"))
        for prohibido in ("articulo", "articulos", "generado_con_ia", "Texto hecho con IA"):
            self.assertNotIn(prohibido, todo)

    def test_copia_solo_si_cambia(self):
        r = respuesta([proximo()], [publicado()])
        self.correr(r, datetime.date(2026, 12, 22))
        self.correr(r, datetime.date(2026, 12, 23))
        self.assertEqual(self.copias(), ["2026-12-22.json"])
        self.correr(respuesta([proximo(), proximo(informe="Otro")], [publicado()]), datetime.date(2026, 12, 24))
        self.assertEqual(self.copias(), ["2026-12-22.json", "2026-12-24.json"])

    def test_acumulado_conserva_el_primer_visto_y_los_que_desaparecen(self):
        self.correr(respuesta([], [publicado(enlace="https://example.org/a", visto="2026-12-22T10:00:00Z")]), datetime.date(2026, 12, 22))
        self.correr(respuesta([], [publicado(enlace="https://example.org/a", visto="2026-12-23T09:00:00Z"), publicado(enlace="https://example.org/b", visto="2026-12-23T09:30:00Z")]),
                    datetime.date(2026, 12, 23))
        self.correr(respuesta([], [publicado(enlace="https://example.org/b", visto="2026-12-24T09:30:00Z")]), datetime.date(2026, 12, 24))  # a ya no viene
        a = self.acumulado()
        self.assertEqual(sorted(a), ["https://example.org/a", "https://example.org/b"])
        self.assertEqual(a["https://example.org/a"]["visto"], "2026-12-22T10:00:00Z")
        self.assertEqual(a["https://example.org/b"]["visto"], "2026-12-23T09:30:00Z")
        self.assertEqual(set(a["https://example.org/a"]), {"organismo", "informe", "visto", "datos_relacionados"})

    def test_fallo_anotado_y_exit_0(self):
        self.assertEqual(self.correr(RuntimeError("informes_de_organismos: HTTP Error 502: Bad Gateway")), 0)
        self.assertEqual(self.copias(), [])
        self.assertEqual(self.estado()["recogida"]["n_fallos"], 1)

    def test_respuesta_mal_formada_es_fallo_y_no_guarda(self):
        for r in ({"proximos": []}, {"proximos": [{"fecha": "2027-01"}], "ultimos_publicados": []}, [], {"proximos": [], "ultimos_publicados": [{"organismo": "OCDE"}]}):
            self.setUp()
            self.assertEqual(self.correr(r), 0)
            self.assertEqual(self.copias(), [])
            self.assertEqual(self.estado()["recogida"]["n_fallos"], 1)

    def test_un_fallo_no_borra_lo_acumulado(self):
        self.correr(respuesta([], [publicado()]))
        self.correr(RuntimeError("caído"), datetime.date(2026, 12, 23))
        self.assertEqual(len(self.acumulado()), 1)


class Fechas(unittest.TestCase):
    def test_hora_de_madrid(self):
        self.assertEqual(I.fecha_madrid("2026-12-22T23:30:00Z"), "2026-12-23")  # invierno: UTC+1
        self.assertEqual(I.fecha_madrid("2026-12-22T22:30:00Z"), "2026-12-22")
        self.assertEqual(I.fecha_madrid("2026-07-22T22:30:00Z"), "2026-07-23")  # verano: UTC+2

    def test_id_de_indicador(self):
        self.assertEqual(I.id_indicador("https://comovaespana.es/indicador/tasa-paro/"), "tasa-paro")
        self.assertIsNone(I.id_indicador("https://example.org/otra"))


class FeedYSemanal(Base):
    def test_entrada_por_informe_con_id_estable_y_solo_enlace_oficial(self):
        self.correr(respuesta([], [publicado(enlace="https://example.org/a", visto="2026-12-22T23:30:00Z"), publicado("OCDE", "https://example.org/b")]))
        es = feed.entradas_informes(self.root)
        self.assertEqual(len(es), 2)
        a = next(e for e in es if e["enlace"] == "https://example.org/a")
        self.assertEqual(a["fecha"], "2026-12-23")  # hora de Madrid
        self.assertEqual(a["titulo"], "Banco de España: Informe a")
        self.assertIn('href="https://example.org/a"', a["html"])
        self.assertNotIn("IA", a["html"].replace("No se valora", ""))
        self.assertEqual({e["id"] for e in es}, {e["id"] for e in feed.entradas_informes(self.root)})
        self.assertEqual(len({e["id"] for e in es}), 2)

    def test_sin_acumulado_no_hay_entradas(self):
        self.assertEqual(feed.entradas_informes(self.root), [])

    def test_seccion_del_semanal(self):
        self.correr(respuesta([], [publicado(enlace="https://example.org/a", visto="2026-12-02T10:00:00Z"), publicado("OCDE", "https://example.org/b", visto="2026-12-03T10:00:00Z")]))
        ctx = feed.contexto(self.root)
        c = feed.contenido_semana(self.root, datetime.date(2026, 11, 30), ctx)
        s = next(s for s in c["secciones"] if s["clave"] == "informes")
        self.assertEqual((s["n"], len(s["partes"])), (2, 2))
        self.assertIn("informes", [k for k, _ in feed.SECCIONES])


if __name__ == "__main__":
    unittest.main()
