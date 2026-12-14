import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import buscador as B
import legislatura as L
import municipios
import oficial


def escribir(root, ruta, datos):
    p = root / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def terr(nombres):
    return {"tasa-paro": {n: {"periodo": "2026-Q3", "orden": "de mayor a menor", "de": len(v), "espana": "10 %",
                              "territorios": {x: {"puesto": 1, "valor": 1, "texto": "1"} for x in v}} for n, v in nombres.items()}}


def montar(root):
    leg = "data/legislatura/"
    escribir(root, leg + "linea-base.json", {
        "tasa-paro": {"id": "tasa-paro", "nombre": "Tasa de paro", "seccion": "Empleo"},
        "ipc": {"id": "ipc", "nombre": "Inflación <b>(IPC)</b>", "seccion": "Cuentas públicas"}})
    escribir(root, leg + "territorios-balance-base.json", terr({"comunidades": ["Madrid", "Andalucía"], "provincias": ["Madrid", "Málaga"]}))
    escribir(root, "data/2026-12-13/territorios-balance.json", terr({"comunidades": ["Madrid", "Ceuta"], "provincias": ["Madrid"]}))
    escribir(root, leg + "municipios.json", [
        {"nombre": "Málaga", "provincia": "Málaga", "comunidad": "Andalucía", "codigo_ine": "29067", "poblacion": 600000},
        {"nombre": "Sin base", "provincia": "Madrid", "comunidad": "Madrid", "codigo_ine": "28999", "poblacion": 60000}])
    escribir(root, leg + "municipios-base.json", {"29067": {"recogido_el": "2026-12-13"}})
    escribir(root, leg + "parametros-base.json", {"recogido": "2026-12-13", "grupos": [
        {"grupo": "Salario y alquiler", "id": "salario-y-alquiler", "parametros": [{"id": "salario-minimo", "nombre": "Salario mínimo"}]}]})


class Indice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def test_contenido_por_tipo(self):
        montar(self.root)
        por_tipo = {}
        for e in B.construir(self.root):
            por_tipo.setdefault(e["g"], []).append(e)
        self.assertEqual({"Indicador", "Comunidad", "Provincia", "Municipio", "Parámetro", "Página"}, set(por_tipo))
        self.assertEqual({("Tasa de paro", "legislatura/empleo.html#tasa-paro", "Empleo"),
                          ("Inflación <b>(IPC)</b>", "legislatura/cuentas-publicas.html#ipc", "Cuentas públicas")},
                         {(e["t"], e["u"], e["d"]) for e in por_tipo["Indicador"]})
        self.assertEqual(["Andalucía", "Ceuta", "Madrid"], sorted(e["t"] for e in por_tipo["Comunidad"]))  # base y última copia
        self.assertIn("legislatura/territorios/ccaa-madrid.html", {e["u"] for e in por_tipo["Comunidad"]})
        self.assertEqual(["Madrid", "Málaga"], sorted(e["t"] for e in por_tipo["Provincia"]))
        self.assertIn("legislatura/territorios/prov-madrid.html", {e["u"] for e in por_tipo["Provincia"]})
        self.assertEqual([("Málaga", "legislatura/municipios/" + municipios.pagina({"nombre": "Málaga", "codigo_ine": "29067"}), "Málaga, Andalucía")],
                         [(e["t"], e["u"], e["d"]) for e in por_tipo["Municipio"]])  # el que no tiene base no tiene página
        self.assertEqual([("Salario mínimo", "parametros.html#salario-y-alquiler-salario-minimo", "Salario y alquiler")],
                         [(e["t"], e["u"], e["d"]) for e in por_tipo["Parámetro"]])
        paginas = {e["u"] for e in por_tipo["Página"]}
        self.assertTrue({"legislatura/", "metodologia.html", "legislatura/empleo.html", "legislatura/cuentas-publicas.html"} <= paginas)

    def test_urls_relativas(self):
        montar(self.root)
        for e in B.construir(self.root):
            self.assertEqual({"t", "g", "u", "d"}, set(e))
            self.assertFalse(re.match(r"([a-z]+:|/)", e["u"]), e["u"])

    def test_ficheros_ausentes_se_omiten(self):
        solo_paginas = B.construir(self.root)
        self.assertEqual({"Página"}, {e["g"] for e in solo_paginas})
        self.assertEqual(len(B.PAGINAS), len(solo_paginas))
        escribir(self.root, "data/legislatura/linea-base.json", {"tasa-paro": {"nombre": "Tasa de paro", "seccion": "Empleo"}})
        self.assertEqual({"Indicador", "Página"}, {e["g"] for e in B.construir(self.root)})  # sin municipios, territorios ni parámetros

    def test_parametros_usan_la_ultima_copia(self):
        montar(self.root)
        escribir(self.root, "data/2026-12-13/parametros.json", {"grupos": [{"grupo": "G", "id": "g", "parametros": [{"id": "x", "nombre": "Nuevo"}]}]})
        self.assertEqual(["Nuevo"], [e["t"] for e in B.construir(self.root) if e["g"] == "Parámetro"])

    def test_main_escribe_json_valido_y_pagina(self):
        montar(self.root)
        with mock.patch("builtins.print"):
            indice = B.main(self.root)
        datos = json.loads((self.root / "site" / "buscar.json").read_text(encoding="utf-8"))
        self.assertEqual(indice, datos)
        self.assertIn("Málaga", (self.root / "site" / "buscar.json").read_text(encoding="utf-8"))  # sin escapes \u
        self.assertTrue((self.root / "site" / "buscar.html").exists())


class Anclas(unittest.TestCase):
    def test_cada_parametro_del_indice_tiene_ancla_en_su_pagina(self):
        base = {"recogido": "2026-12-13", "grupos": [{"grupo": "Salario y alquiler", "id": "salario-y-alquiler", "parametros": [
            {"id": "salario-minimo", "nombre": "Salario mínimo", "valor": 1, "texto": "1", "norma": None, "enlace": None}]}]}
        self.assertIn('<tr id="salario-y-alquiler-salario-minimo">', oficial.render_parametros(base, []))


class Pagina(unittest.TestCase):
    def setUp(self):
        self.html = B.render_pagina()

    def test_sin_innerhtml_ni_datos_incrustados(self):
        for peligroso in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
            self.assertNotIn(peligroso, self.html)
        self.assertNotIn("%%", self.html)
        self.assertIn("textContent", self.html)

    def test_accesibilidad_y_enlaces(self):
        self.assertIn('<label for="q">', self.html)
        self.assertIn('id="q"', self.html)
        self.assertIn('aria-live="polite"', self.html)
        self.assertIn("<noscript>", self.html)
        self.assertIn('href="metodologia.html"', self.html)
        self.assertIn('href="buscar.html" aria-current="page">Buscar</a>', self.html)
        self.assertIn(f"var MAX = {B.MAX_RESULTADOS};", self.html)
        self.assertIn("replaceState", self.html)
        self.assertIn('fetch("buscar.json")', self.html)

    def test_el_bolsillo_esta_en_el_indice_y_en_el_menu(self):
        self.assertIn("bolsillo.html", {u for _, u, _ in B.PAGINAS})
        self.assertIn('href="bolsillo.html">Bolsillo</a>', self.html)

    def test_nav_enlaza_paginas_del_indice(self):
        paginas = {u for _, u, _ in B.PAGINAS} | {"./", "buscar.html"}
        for href in re.findall(r'href="([^"]+)"', re.search(r"<nav[^>]*>(.*?)</nav>", self.html, re.S)[1]):
            self.assertIn(href, paginas)


if __name__ == "__main__":
    unittest.main()
