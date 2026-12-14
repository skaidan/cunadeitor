import datetime
import json
import pathlib
import tempfile
import unittest
import xml.etree.ElementTree as ET

import feed_territorios as FT

NS = {"a": "http://www.w3.org/2005/Atom"}
HOY = datetime.date(2026, 12, 13)
BASE = {i: {"id": i, "nombre": n, "seccion": "Empleo", "mejor_si": "baja", "decimales": 1, "unidad": "%", "periodo": "2026-Q1", "valor": 10.0}
        for i, n in (("x", "Paro <alto>"), ("y", "Otro dato"))}
LISTA = [{"codigo_ine": "28079", "nombre": "Madrid", "provincia": "Madrid", "comunidad": "Madrid", "poblacion": 3000000}]


def escribir(root, ruta, datos):
    p = root / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos), encoding="utf-8")


def terr(periodo, **v):
    """{nivel: {...}} de un indicador; v: nombre -> (puesto, valor)."""
    t = {"periodo": periodo, "orden": "de mayor a menor", "de": 19, "espana": "10 %",
         "territorios": {n: {"puesto": p, "valor": x, "texto": f"{x} %"} for n, (p, x) in v.items()}}
    return {"comunidades": t, "provincias": t}


def ficha_m(**datos):
    return {"recogido_el": "2026-12-10", "enlace": "https://e/x", "datos": datos}


class FeedTerritorios(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        escribir(self.root, "data/legislatura/linea-base.json", BASE)
        escribir(self.root, "data/legislatura/territorios-balance-base.json", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        escribir(self.root, "data/legislatura/municipios.json", LISTA)
        escribir(self.root, "data/legislatura/municipios-base.json", {"28079": {**ficha_m(x=["2026-Q1", 10.0, "10,0 %", None, "Paro"])}})

    def dia(self, fecha, balance=None, municipios=None):
        if balance is not None:
            escribir(self.root, f"data/{fecha}/territorios-balance.json", balance)
        if municipios is not None:
            escribir(self.root, f"data/{fecha}/municipios.json", municipios)

    def generar(self):
        FT.main(self.root, HOY)
        return self.root / "site" / "legislatura"

    def entradas(self, ruta):
        x = ET.parse(self.root / "site" / "legislatura" / ruta).getroot()
        return x, x.findall("a:entry", NS)

    def test_indicador_nuevo_en_el_catalogo_no_es_novedad(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q1", Madrid=(3, 10.0)), "y": terr("2026-Q2", Madrid=(1, 5.0))})
        self.generar()
        self.assertEqual(self.entradas("territorios/ccaa-madrid.xml")[1], [])

    def test_falta_un_dia_y_vuelve_igual_o_distinto(self):
        self.dia("2026-12-10", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-11", {})  # el indicador falta
        self.dia("2026-12-12", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.generar()
        self.assertEqual(self.entradas("territorios/ccaa-madrid.xml")[1], [])
        self.dia("2026-12-13", {"x": terr("2026-Q2", Madrid=(2, 9.0))})
        es = self.generar() and self.entradas("territorios/ccaa-madrid.xml")[1]
        self.assertEqual(len(es), 1)
        html = es[0].find("a:content", NS).text
        self.assertIn("10.0 % (2026-Q1) → 9.0 % (2026-Q2)", html)
        self.assertIn("puesto 3.º de 19 → 2.º de 19", html)
        self.assertIn("frente a la línea base: mejor", html)
        self.assertIn("legislatura/territorios/ccaa-madrid.html#x", html)

    def test_entrada_de_un_dia_pasado_se_valora_con_el_dato_de_ese_dia(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q2", Madrid=(3, 9.0))})  # baja: mejor frente a la base (10,0)
        self.dia("2026-12-13", {"x": terr("2026-Q3", Madrid=(3, 12.0))})  # hoy sube: peor
        self.generar()
        por_dia = {e.find("a:updated", NS).text[:10]: e.find("a:content", NS).text for e in self.entradas("territorios/ccaa-madrid.xml")[1]}
        self.assertIn("frente a la línea base: mejor", por_dia["2026-12-12"])
        self.assertIn("9.0 %", por_dia["2026-12-12"])
        self.assertNotIn("peor", por_dia["2026-12-12"])
        self.assertIn("frente a la línea base: peor", por_dia["2026-12-13"])

    def test_solo_cambia_el_puesto_no_es_novedad(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q1", Madrid=(5, 10.0))})
        self.generar()
        self.assertEqual(self.entradas("territorios/ccaa-madrid.xml")[1], [])

    def test_mismo_periodo_otro_valor_es_revisado(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q1", Madrid=(3, 10.4))})
        self.generar()
        html = self.entradas("territorios/prov-madrid.xml")[1][0].find("a:content", NS).text
        self.assertIn("revisado", html)
        self.assertIn("mismo periodo que la línea base, cifra revisada", html)

    def test_estacional_sin_valorar(self):
        escribir(self.root, "data/legislatura/estacionales.json", {"x": {"estacional": True}})
        self.dia("2026-12-11", {"x": terr("2026-Q2", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q3", Madrid=(3, 12.0))})
        self.generar()
        self.assertIn("frente a la línea base: sin valorar", self.entradas("territorios/ccaa-madrid.xml")[1][0].find("a:content", NS).text)

    def test_comunidad_provincia_y_municipio_son_feeds_e_ids_distintos(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))}, {"28079": ficha_m(x=["2026-Q1", 10.0, "10,0 %", None])})
        self.dia("2026-12-12", {"x": terr("2026-Q2", Madrid=(3, 9.0))}, {"28079": ficha_m(x=["2026-Q2", 9.0, "9,0 %", None])})
        self.generar()
        ids = set()
        for ruta in ("territorios/ccaa-madrid.xml", "territorios/prov-madrid.xml", "municipios/muni-madrid-28079.xml"):
            x, es = self.entradas(ruta)
            self.assertEqual(len(es), 1, ruta)
            ids |= {es[0].find("a:id", NS).text, x.find("a:id", NS).text}
        self.assertEqual(len(ids), 6)
        self.assertIn(f"{FT.TAG}/territorio/muni-madrid-28079/2026-12-12", ids)

    def test_municipio_cambio_de_formato_del_periodo_no_es_novedad(self):
        self.dia("2026-12-10", None, {"28079": ficha_m(x=["tercer trimestre de 2026", 10.0, "10,0 %", None])})
        self.dia("2026-12-11", None, {"28079": ficha_m(x=["2026-Q3", 10.0, "10,0 % (2026-Q3)", None])})
        self.generar()
        self.assertEqual(self.entradas("municipios/muni-madrid-28079.xml")[1], [])
        self.dia("2026-12-12", None, {"28079": ficha_m(x=["cuarto trimestre de 2026", 8.0, "8,0 %", ["debajo", 20, 100, None]])})
        self.generar()
        self.assertEqual(len(self.entradas("municipios/muni-madrid-28079.xml")[1]), 1)

    def test_xml_valido_con_nombres_raros_y_feed_vacio_estable(self):
        escribir(self.root, "data/legislatura/territorios-balance-base.json",
                 {"x": terr("2026-Q1", **{"Valencia/València": (1, 1.0), "Castilla & León": (2, 2.0), "Ñora <1>": (3, 3.0)})})
        self.dia("2026-12-11", {"x": terr("2026-Q1", **{"Valencia/València": (1, 1.0), "Castilla & León": (2, 2.0), "Ñora <1>": (3, 3.0)})})
        self.generar()
        x, es = self.entradas("territorios/ccaa-valencia-valencia.xml")
        self.assertEqual((es, x.find("a:updated", NS).text), ([], "2026-12-11T00:00:00Z"))
        self.assertEqual(self.entradas("territorios/prov-castilla-leon.xml")[0].find("a:title", NS).text,
                         "Cuñadeitor: Castilla & León (provincia)")
        antes = (self.root / "site/legislatura/territorios/prov-nora-1.xml").read_bytes()
        self.dia("2026-12-12", {"x": terr("2026-Q1", **{"Valencia/València": (1, 1.0), "Castilla & León": (2, 2.0), "Ñora <1>": (3, 3.0)})})
        self.generar()
        self.assertEqual(antes, (self.root / "site/legislatura/territorios/prov-nora-1.xml").read_bytes())  # sin cambios, mismo updated

    def test_ids_estables_al_regenerar(self):
        self.dia("2026-12-11", {"x": terr("2026-Q1", Madrid=(3, 10.0))})
        self.dia("2026-12-12", {"x": terr("2026-Q2", Madrid=(3, 9.0))})
        self.generar()
        a = (self.root / "site/legislatura/territorios/ccaa-madrid.xml").read_bytes()
        self.generar()
        self.assertEqual(a, (self.root / "site/legislatura/territorios/ccaa-madrid.xml").read_bytes())

    def test_norm_periodo(self):
        self.assertEqual([FT.norm_periodo(p) for p in ("noviembre de 2026", "segundo trimestre de 2026", "2026", None, "2026-Q3")],
                         ["2026-11", "2026-Q2", "2026", "", "2026-Q3"])

    def test_las_paginas_enlazan_su_feed(self):
        import legislatura as L
        import municipios as M
        f = L.balance_territorio("comunidades", "Madrid", ["x"], BASE, {"x": terr("2026-Q1", Madrid=(3, 10.0))}, {"x": terr("2026-Q2", Madrid=(3, 9.0))})
        h = L.render_territorio("comunidades", "Madrid", f, {"x": {"c": {"nombre": "Paro", "enlace": "e"}}}, "aviso")
        self.assertIn('<link rel="alternate" type="application/atom+xml"', h)
        self.assertIn('href="ccaa-madrid.xml">Suscríbete (RSS/Atom)</a>', h)
        h = M.render_municipio(LISTA[0], [], "https://e/x", "2026-12-10", "aviso")
        self.assertIn('href="muni-madrid-28079.xml">Suscríbete (RSS/Atom)</a>', h)
        self.assertIn('href="muni-madrid-28079.xml"></head>', h)


if __name__ == "__main__":
    unittest.main()
