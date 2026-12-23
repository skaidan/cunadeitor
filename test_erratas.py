import datetime
import json
import pathlib
import posixpath
import re
import tempfile
import unittest
from unittest import mock

import afondo
import bolsillo
import buscador
import cunadeitor
import erratas as E
import estado
import feed as F
import legislatura as L
import memoria
import metodologia as M
import oficial
import promesas
import semanal
import titulares
import verificar

RAIZ = pathlib.Path(__file__).parent


def errata(**kw):
    return {"id": "uno", "titulo": "Un error", "publicado": "2026-12-10", "corregido": "2026-12-12", "que": "Decía A & B.", "correcto": "Es C.",
            "como": "Se cambió.", "paginas": [["Informe", "legislatura/"]], **kw}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def escribir(self, datos):
        (self.root / "data").mkdir(exist_ok=True)
        (self.root / "data" / "erratas.json").write_text(json.dumps(datos), encoding="utf-8")


class Validar(unittest.TestCase):
    def malo(self, e, texto):
        with self.assertRaisesRegex(ValueError, texto):
            E.validar([e])

    def test_valida_y_ordena_por_correccion_descendente(self):
        r = E.validar([errata(id="a", corregido="2026-12-11"), errata(id="b", corregido="2026-12-13"), errata(id="c", corregido="2026-12-12")])
        self.assertEqual([e["id"] for e in r], ["b", "c", "a"])

    def test_errores(self):
        self.malo(errata(titulo=""), "falta «titulo»")
        self.malo(errata(que=3), "falta «que»")
        self.malo(errata(id="Mal Id"), "id solo puede")
        self.malo(errata(publicado="12-10-2026"), "fecha AAAA-MM-DD")
        self.malo(errata(corregido="2026-02-30"), "fecha AAAA-MM-DD")
        self.malo(errata(publicado="2026-12-13", corregido="2026-12-12"), "después de corregirse")
        self.malo(errata(paginas="x"), "lista")
        self.malo(errata(paginas=[["solo nombre"]]), r"\[nombre, url\]")
        for url in ("https://x.es/", "/legislatura/", "../x.html", "//x.es"):
            self.malo(errata(paginas=[["P", url]]), "interna y relativa")
        with self.assertRaisesRegex(ValueError, "id repetido"):
            E.validar([errata(), errata()])
        with self.assertRaisesRegex(ValueError, "lista"):
            E.validar({})

    def test_los_datos_reales_son_validos(self):
        r = E.cargar(RAIZ)
        self.assertEqual({e["id"] for e in r}, {"records-falsos", "estacionales", "esperanza-vida", "legislatura-xv", "cambio-redondeado"})


class Pagina(Base):
    def test_render(self):
        h = E.render(E.validar([errata(), errata(id="dos", publicado="2026-12-13", corregido="2026-12-13", titulo="Otro")]))
        self.assertIn('id="uno"', h)
        self.assertIn("Publicado del 10-12-2026 al 12-12-2026.", h)
        self.assertIn("Publicado el 13-12-2026.", h)
        self.assertLess(h.index('id="dos"'), h.index('id="uno"'))
        for t in ("Qué estaba mal.", "Lo correcto.", "Cómo se corrigió.", "Decía A &amp; B.", 'href="legislatura/"', "Qué no se incluye", E.ISSUES):
            self.assertIn(t, h)
        self.assertNotIn("@", h)  # sin correos

    def test_lista_vacia(self):
        self.assertIn("Todavía no hay ninguna", E.render([]))

    def test_main_escribe_la_pagina(self):
        self.escribir([errata()])
        with mock.patch("builtins.print"):
            self.assertEqual(E.main(self.root), 0)
        self.assertIn('id="uno"', (self.root / "site" / "erratas.html").read_text(encoding="utf-8"))

    def test_sin_fichero_pagina_vacia(self):
        with mock.patch("builtins.print"):
            self.assertEqual(E.main(self.root), 0)
        self.assertIn("Todavía no hay ninguna", (self.root / "site" / "erratas.html").read_text(encoding="utf-8"))

    def test_fichero_invalido_sale_con_error_y_no_escribe(self):
        self.escribir([errata(publicado="2026-12-20")])
        with mock.patch("sys.stderr") as err:
            self.assertEqual(E.main(self.root), 1)
        self.assertTrue(err.write.called)
        self.assertFalse((self.root / "site" / "erratas.html").exists())
        (self.root / "data" / "erratas.json").write_text("{no", encoding="utf-8")
        with mock.patch("sys.stderr"):
            self.assertEqual(E.main(self.root), 1)


def destino(carpeta, html):
    """Rutas desde la raíz del sitio de los enlaces a erratas.html que hay en el pie de una página de la carpeta dada."""
    pie = re.search(r"<footer>.*?</footer>", html, re.S).group(0)
    return [posixpath.normpath(posixpath.join(carpeta, h)) for h in re.findall(r'href="([^"]*erratas\.html)"', pie)]


class Pies(unittest.TestCase):
    """El pie de cada plantilla enlaza a site/erratas.html con la ruta que le corresponde a su nivel."""

    def comprobar(self, carpeta, html):
        self.assertEqual(destino(carpeta, html), ["erratas.html"], carpeta)

    def test_pies_por_nivel(self):
        self.comprobar("legislatura", L.PAGE.format(title="t", body="b"))
        self.comprobar("legislatura/territorios", L.TERR_PAGE.format(title="t", body="b"))
        self.comprobar("legislatura/municipios", L.TERR_PAGE.format(title="t", body="b"))
        self.comprobar("memoria", memoria.PAGE.format(title="t", body="b", extra=""))
        self.comprobar("promesas", promesas.PAGE.format(body="b"))
        self.comprobar("titulares", titulares.PAGE.format(body="b", cita=""))
        self.comprobar("verificaciones", verificar.PAGE.format(title="t", body="b"))
        self.comprobar("semanal", semanal.PAGE.format(title="t", body="b"))
        self.comprobar("fondo", afondo.PAGE.format(titulo="t", body="b", pie="p"))

    def test_pies_de_la_raiz(self):
        datos = {t: {} for t in cunadeitor.SNAPSHOT_TOOLS}
        self.comprobar("", estado.PAGE.format(body="b", hoy="2026-12-13"))
        self.comprobar("", cunadeitor.render("2026-12-13", datos))
        self.comprobar("informes", cunadeitor.render("2026-12-13", datos, "../"))
        self.comprobar("", oficial.PAGE.format(title="t", body="b", fuente="f"))
        self.comprobar("", M.PAGE.format(body="b", repo="r"))
        self.comprobar("", bolsillo.PAGE.format(body="b"))
        self.comprobar("", buscador.PAGE)
        self.comprobar("", E.PAGE.format(body="b"))

    def test_no_esta_en_el_menu(self):
        for html in (M.PAGE.format(body="b", repo="r"), E.PAGE.format(body="b")):
            self.assertNotIn("erratas.html", re.search(r"<nav[^>]*>.*?</nav>", html, re.S).group(0))


class Integraciones(Base):
    def test_feed_una_entrada_por_errata_en_su_fecha_de_correccion(self):
        self.escribir([errata(), errata(id="dos", corregido="2026-12-13")])
        es = sorted(F.entradas_erratas(self.root), key=lambda e: e["fecha"])
        self.assertEqual([e["fecha"] for e in es], ["2026-12-12", "2026-12-13"])
        self.assertEqual(es[0]["enlace"], F.BASE_URL + "erratas.html#uno")
        self.assertIn("/errata/2026-12-12/uno", es[0]["id"])
        self.assertIn("Decía A &amp; B.", es[0]["html"])
        self.assertIn("Errata: Un error", es[0]["titulo"])

    def test_feed_entradas_incluye_erratas_de_los_ultimos_dias(self):
        self.escribir([errata(corregido="2026-12-12"), errata(id="vieja", publicado="2026-01-01", corregido="2026-01-02")])
        ids = [e["id"] for e in F.entradas(self.root, datetime.date(2026, 12, 14))]
        self.assertEqual(sum("/errata/" in i for i in ids), 1)

    def test_semanal_seccion_correcciones(self):
        self.escribir([errata(publicado="2026-12-08", corregido="2026-12-09")])
        (self.root / "data" / "2026-12-08").mkdir(parents=True)
        c = F.contenido_semana(self.root, datetime.date(2026, 12, 7))
        s = next(x for x in c["secciones"] if x["clave"] == "erratas")
        self.assertEqual(s["titulo"], "Correcciones")
        self.assertEqual(s["n"], 1)
        self.assertIn("Un error", s["partes"][0][0])

    def test_buscador_pagina_y_cada_errata(self):
        self.escribir([errata()])
        indice = buscador.construir(self.root)
        self.assertIn({"t": "Un error", "g": "Errata", "u": "erratas.html#uno", "d": "Corregida el 12-12-2026"}, indice)
        self.assertTrue(any(e["g"] == "Página" and e["u"] == "erratas.html" for e in indice))

    def test_metodologia_enlaza_la_fe_de_erratas(self):
        self.assertIn('<a href="erratas.html">fe de erratas</a>', M.seccion_fuentes())


if __name__ == "__main__":
    unittest.main()
