import datetime
import json
import pathlib
import tempfile
import unittest
import unittest.mock
import xml.etree.ElementTree as ET

import feed as F

NS = {"a": "http://www.w3.org/2005/Atom"}
BASE = {"id": "x", "nombre": "Paro <alto>", "seccion": "Empleo", "mejor_si": "baja", "decimales": 1,
        "periodo": "2026-Q2", "valor": 10.0}
REC = {"texto": "Es el dato más alto desde 2007.", "corto": "Máximo desde 2007", "aviso": "Sin causas."}


def dato(periodo, valor, **extra):
    return {"periodo": periodo, "valor": valor, "texto": f"{valor} % & más", "serie": [[periodo, valor]], **extra}


def escribir(root, ruta, datos):
    p = root / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos))


def montar(root, copias):
    escribir(root, "data/legislatura/linea-base.json", {"x": BASE})
    for dia, d in copias.items():
        escribir(root, f"data/{dia}/indicadores.json", d)


HOY = datetime.date(2026, 12, 12)


class Feed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def ids(self, hoy=HOY):
        return [e["id"] for e in F.entradas(self.root, hoy)]

    def test_sin_nada_es_un_feed_valido_sin_entradas(self):
        xml = ET.fromstring(F.render(F.entradas(self.root, HOY), HOY))
        self.assertEqual(xml.findall("a:entry", NS), [])
        self.assertEqual(xml.find("a:updated", NS).text, "2026-12-12T00:00:00Z")

    def test_novedad_y_record_con_ids_estables(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "Antes."})},
                           "2026-12-11": {"x": dato("2026-Q3", 9.0, contexto_historico=REC)}})
        ids = self.ids()
        self.assertEqual(ids, ["tag:skaidan.github.io,2026:cunadeitor/record/2026-12-11/x",
                               "tag:skaidan.github.io,2026:cunadeitor/novedades/2026-12-11"])
        self.assertEqual(ids, self.ids())
        html = F.entradas(self.root, HOY)[1]["html"]
        self.assertIn("frente a la línea base: mejor", html)

    def test_novedad_estacional_usa_el_ritmo_interanual(self):
        base = {**BASE, "periodo": "2026-10", "unidad": "personas"}
        escribir(self.root, "data/legislatura/linea-base.json", {"x": base})
        escribir(self.root, "data/legislatura/estacionales.json", {"x": {"fuerza": 0.9, "estacional": True, "frecuencia": "mensual"}})
        serie = [["2025-10", 100.0], ["2025-11", 100.0], ["2026-10", 99.0], ["2026-11", 90.0]]  # interanual -1 % → -10 %: baja más
        escribir(self.root, "data/2026-12-10/indicadores.json", {"x": dato("2026-10", 99.0)})
        escribir(self.root, "data/2026-12-11/indicadores.json", {"x": {**dato("2026-11", 90.0), "serie": serie}})
        self.assertIn("frente a la línea base: mejor", F.entradas(self.root, HOY)[0]["html"])

    def test_record_ya_visto_no_se_repite(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0, contexto_historico=REC)},
                           "2026-12-11": {"x": dato("2026-Q2", 10.0, contexto_historico=REC)}})
        self.assertEqual(self.ids(), [])

    def test_record_sin_records_en_la_copia_anterior_no_se_emite(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0)},
                           "2026-12-11": {"x": dato("2026-Q2", 10.0, contexto_historico=REC)}})
        self.assertEqual(self.ids(), [])

    def test_record_con_texto_distinto_se_emite(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0, contexto_historico=REC)},
                           "2026-12-11": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "Otro."})}})
        self.assertEqual(self.ids(), ["tag:skaidan.github.io,2026:cunadeitor/record/2026-12-11/x"])

    def test_titulares_usan_verificado_el(self):
        montar(self.root, {})
        escribir(self.root, "data/titulares/verificados/2026-01-05.json",
                 {"a": {"cifras": [{"veredicto": "coincide", "veredicto_texto": None}], "verificado_el": "2026-12-11"},
                  "b": {"cifras": [{"veredicto": "coincide", "veredicto_texto": None}]}})  # b: sin fecha, cae fuera de la ventana
        es = F.entradas(self.root, HOY)
        self.assertEqual([e["id"] for e in es], ["tag:skaidan.github.io,2026:cunadeitor/titulares/2026-12-11"])
        self.assertEqual(es[0]["fecha"], "2026-12-11")

    def test_ventana_de_30_dias(self):
        montar(self.root, {"2026-10-01": {"x": dato("2026-Q1", 10.0)}, "2026-10-02": {"x": dato("2026-Q2", 9.0)},
                           "2026-12-01": {"x": dato("2026-Q2", 9.0)}, "2026-12-02": {"x": dato("2026-Q3", 8.0)}})
        # la semana 2026-W49 (30-11 a 6-12) ya está completa y su entrada lleva la fecha del lunes siguiente (7-12); las de octubre quedan fuera
        self.assertEqual(self.ids(), ["tag:skaidan.github.io,2026:cunadeitor/semanal/2026-W49",
                                      "tag:skaidan.github.io,2026:cunadeitor/novedades/2026-12-02"])

    def test_titulares_y_revisiones(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0)}, "2026-12-11": {"x": dato("2026-Q2", 11.0)}})
        escribir(self.root, "data/titulares/candidatos/2026-12-11.json",
                 [{"id": "a1", "medio": "Medio <1>", "titular": "Titular & <b>", "url": "https://m.es/a"}])
        escribir(self.root, "data/titulares/verificados/2026-12-11.json",
                 {"a1": {"cifras": [{"veredicto": "coincide", "veredicto_texto": "Coincide"}]}})
        es = {e["id"].split("/")[1]: e for e in F.entradas(self.root, HOY)}
        self.assertEqual(set(es), {"titulares", "revisiones", "novedades"})
        self.assertIn("Titular &amp; &lt;b&gt;", es["titulares"]["html"])
        self.assertIn('href="https://m.es/a"', es["titulares"]["html"])
        self.assertEqual(es["titulares"]["enlace"], F.BASE_URL + "titulares/")

    def test_xml_valido_con_escapado_y_enlaces_absolutos(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "Antes."})},
                           "2026-12-11": {"x": dato("2026-Q3", 9.0, contexto_historico=REC)}})
        xml = ET.fromstring(F.render(F.entradas(self.root, HOY), HOY))
        entradas = xml.findall("a:entry", NS)
        self.assertEqual(len(entradas), 2)
        for e in entradas:
            self.assertTrue(e.find("a:link", NS).get("href").startswith("https://skaidan.github.io/cunadeitor/"))
            self.assertEqual(e.find("a:content", NS).get("type"), "html")
            self.assertRegex(e.find("a:updated", NS).text, r"^\d{4}-\d{2}-\d{2}T00:00:00Z$")
        contenido = "".join(e.find("a:content", NS).text for e in entradas)
        self.assertIn("Paro &lt;alto&gt;", contenido)  # el HTML llega escapado dentro del XML y escapado dentro del HTML
        self.assertNotIn("Paro <alto>", contenido)

    def test_boe_solo_leyes_estatales_y_nombramientos(self):
        base = {"identificador": "BOE-A-1", "epigrafe": "e", "enlace": "https://www.boe.es/1"}
        escribir(self.root, "data/boe/2026-12-10.json", {"fecha": "2026-12-10", "seccion_i": [
            {**base, "titulo": "Ley 3/2026 & <b>", "departamento": "JEFATURA DEL ESTADO"},
            {**base, "identificador": "BOE-A-2", "titulo": "Ley 5/2026", "departamento": "COMUNIDAD AUTÓNOMA DE CANTABRIA"},
            {**base, "identificador": "BOE-A-3", "titulo": "Orden HAC/1/2026", "departamento": "MINISTERIO DE HACIENDA"}],
            "nombramientos": [{**base, "identificador": "BOE-A-4", "titulo": "Real Decreto 9/2026, por el que se cesa", "departamento": "JEFATURA DEL ESTADO"}]})
        escribir(self.root, "data/boe/2026-12-11.json", {"sin_boe": True})
        escribir(self.root, "data/boe/2026-12-09.json", {"fecha": "2026-12-09", "seccion_i": [
            {**base, "titulo": "Orden HAC/2/2026", "departamento": "MINISTERIO DE HACIENDA"}], "nombramientos": []})
        es = F.entradas(self.root, HOY)
        self.assertEqual([e["id"] for e in es], ["tag:skaidan.github.io,2026:cunadeitor/boe/2026-12-10"])
        html = es[0]["html"]
        self.assertIn("Ley 3/2026 &amp; &lt;b&gt;", html)
        self.assertIn("Real Decreto 9/2026", html)
        self.assertNotIn("Ley 5/2026", html)
        self.assertNotIn("Orden HAC/1", html)
        self.assertEqual(es[0]["fecha"], "2026-12-10")

    def test_parametros_compara_con_la_base_y_la_copia_anterior(self):
        def p(valor, texto, norma="RD 1"):
            return {"grupos": [{"grupo": "Salario", "id": "s", "parametros": [
                {"id": "smi", "nombre": "SMI <x>", "valor": valor, "unidad": "€", "texto": texto, "norma": norma, "enlace": "https://x/smi"}]}]}
        escribir(self.root, "data/legislatura/parametros-base.json", {"recogido": "2026-12-08", **p(1184, "1184 €")})
        escribir(self.root, "data/2026-12-08/parametros.json", p(1184, "1184 €"))  # es la propia base: sin entrada
        escribir(self.root, "data/2026-12-10/parametros.json", p(1250, "1250 €", "RD 2"))
        es = F.entradas(self.root, HOY)
        self.assertEqual([e["id"] for e in es], ["tag:skaidan.github.io,2026:cunadeitor/parametros/2026-12-10"])
        self.assertIn("SMI &lt;x&gt;: 1184 € → 1250 €", es[0]["html"])
        self.assertIn("RD 2", es[0]["html"])
        self.assertIn('href="https://x/smi"', es[0]["html"])

    def test_parametros_sin_base_no_inventa_cambios(self):
        escribir(self.root, "data/2026-12-10/parametros.json", {"grupos": []})
        self.assertEqual(self.ids(), [])

    def test_gobierno_compara_con_la_anterior_que_tenga_el_bloque(self):
        def g(*ministros, presidente="Pedro <S>"):
            return {"gobierno": {"presidente": {"nombre": presidente, "cargo": "Presidente del Gobierno"},
                                 "ministros": [{"nombre": n, "cargo": c} for n, c in ministros]}}
        escribir(self.root, "data/2026-12-08/politica.json", g(("Ana", "Hacienda"), ("Luis", "Interior")))
        escribir(self.root, "data/2026-12-09/politica.json", {"escanos": {}})  # sin bloque: no es un cambio
        escribir(self.root, "data/2026-12-10/politica.json", g(("Ana", "Hacienda"), ("Luis", "Interior")))  # igual que la 08: sin entrada
        escribir(self.root, "data/2026-12-11/politica.json", g(("Ana", "Economía"), ("Eva", "Interior"), presidente="Otro"))
        es = [e for e in F.entradas(self.root, HOY) if "/gobierno/" in e["id"]]
        self.assertEqual([e["fecha"] for e in es], ["2026-12-11"])
        html = es[0]["html"]
        self.assertIn("Entra: Eva", html)
        self.assertIn("Entra: Otro", html)
        self.assertIn("Sale: Luis", html)
        self.assertIn("Sale: Pedro &lt;S&gt;", html)
        self.assertIn("Cambia de cargo: Ana (Hacienda → Economía)", html)

    def test_gobiernos_autonomicos_cambio_de_presidente_o_partido(self):
        def c(*gs):
            return {"comunidades": {"gobiernos": [{"comunidad": n, "presidente": p, "partido": pt} for n, p, pt in gs]}}
        escribir(self.root, "data/2026-12-08/politica.json", c(("Asturias", "Ana", "PSOE"), ("Galicia", "Luis", "PP")))
        escribir(self.root, "data/2026-12-09/politica.json", {"escanos": {}})  # sin el bloque: no cuenta como cambio
        escribir(self.root, "data/2026-12-10/politica.json", c(("Asturias", "Ana", "PSOE"), ("Galicia", "Luis", "PP")))  # igual: sin entrada
        escribir(self.root, "data/2026-12-11/politica.json", c(("Asturias", "Eva <X>", "PSOE"), ("Galicia", "Luis", "BNG"), ("Murcia", "Pepe", "PP")))
        es = [e for e in F.entradas(self.root, HOY) if "/gobierno/" in e["id"]]
        self.assertEqual([(e["fecha"], e["id"].rsplit("/", 1)[1]) for e in es], [("2026-12-11", "autonomicos")])
        html = es[0]["html"]
        self.assertIn("Asturias: Ana (PSOE) → Eva &lt;X&gt; (PSOE)", html)
        self.assertIn("Galicia: Luis (PP) → Luis (BNG)", html)
        self.assertNotIn("Murcia", html)  # una comunidad nueva en la lista no es un cambio de presidente
        self.assertIn("2 cambios", es[0]["titulo"])

    def test_gobiernos_autonomicos_el_nombre_de_la_fuente_cambia(self):
        def c(nombre, presidente):
            return {"comunidades": {"gobiernos": [{"comunidad": nombre, "presidente": presidente, "partido": "PSOE"}]}}
        escribir(self.root, "data/2026-12-10/politica.json", c("Asturias", "Ana"))
        escribir(self.root, "data/2026-12-11/politica.json", c("Principado de Asturias", "Eva"))
        escribir(self.root, "data/2026-12-12/politica.json", c("Asturias", "Eva"))  # solo cambia el nombre: no es un cambio
        es = [e for e in F.entradas(self.root, HOY) if e["id"].endswith("/autonomicos")]
        self.assertEqual([e["fecha"] for e in es], ["2026-12-11"])
        self.assertIn("Asturias: Ana (PSOE) → Eva (PSOE)", es[0]["html"])

    def test_dia_con_solo_parametros_no_rompe_las_demas_entradas(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0)}, "2026-12-11": {"x": dato("2026-Q3", 9.0)}})
        escribir(self.root, "data/2026-12-12/parametros.json", {"grupos": []})
        self.assertEqual(self.ids(), ["tag:skaidan.github.io,2026:cunadeitor/novedades/2026-12-11"])

    def test_main_escribe_el_fichero(self):
        montar(self.root, {"2026-12-10": {"x": dato("2026-Q2", 10.0)}})
        with unittest.mock.patch("builtins.print"):
            F.main(self.root, HOY)
        ET.parse(self.root / "site" / "feed.xml")


if __name__ == "__main__":
    unittest.main()
