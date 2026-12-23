import posixpath
import re
import tempfile
import unittest
from unittest import mock
import pathlib

import cunadeitor
import estado
import legislatura as L
import memoria
import metodologia as M
import municipios
import bolsillo as B
import oficial
import promesas
import titulares
import verificar


class Metodologia(unittest.TestCase):
    def generar(self, root):
        with mock.patch("builtins.print"):
            M.main(root)
        return (root / "site" / "metodologia.html").read_text(encoding="utf-8")

    def test_sin_data_genera_las_diez_secciones_con_las_constantes(self):
        with tempfile.TemporaryDirectory() as t:
            html = self.generar(pathlib.Path(t))
        for ancla in ("linea-base", "valoracion", "verificacion", "ia", "datos-guardados", "limitaciones", "bolsillo", "afondo", "presupuestos", "contratos", "presidentes", "europeo", "calendario", "accesibilidad", "fuentes"):
            self.assertIn(f'id="{ancla}"', html)
            self.assertIn(f'href="#{ancla}"', html)
        for texto in (oficial.fecha_es(L.BASE_DIA), oficial.fecha_es(L.BASE_LIMITE), oficial.fecha_es(oficial.BOE_DESDE),
                      M.num(L.UMBRAL_ESTACIONAL), M.num(L.CORRELACION_MINIMA), M.miles(municipios.UMBRAL),
                      str(oficial.LIMITE), str(oficial.DIAS_RECIENTES), str(titulares.MAX_CIFRAS_TITULAR),
                      M.pct(verificar.TOLERANCIA["exacta"]), M.pct(verificar.TOLERANCIA["aproximada"]),
                      M.miles(B.IMPORTE), M.miles(B.HIPOTECA["capital"]), "bolsillo-base.json", "CC BY 4.0", "https://github.com/skaidan/cunadeitor", "no por qué ni quién lo causó", "No calcula"):
            self.assertIn(texto, html)
        self.assertNotIn("indicadores tienen línea base", html)  # sin linea-base.json se omite la frase

    def test_titulares_lista_los_temas_y_las_palabras_que_se_buscan(self):
        import titulares
        h = M.seccion_verificacion()
        for p in titulares.CONSULTAS:
            self.assertIn(p, h)
        self.assertIn("se leen como mucho 25 noticias por petición (menos si la respuesta es demasiado grande)", h)

    def test_con_linea_base_dice_cuantos_y_el_rango(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            L.guardar(root / "data/legislatura/linea-base.json", {"a": {"edicion": "2026-11-30"}, "b": {"edicion": "2026-12-05"}})
            L.guardar(root / "data/legislatura/sin-linea-base.json", {"c": "fallo pasajero"})
            L.guardar(root / "data/legislatura/sin-base.json", {"d": "2026-12-20", "e": "2026-12-21"})
            html = self.generar(root)
        self.assertIn("Hoy 2 indicadores tienen línea base, con ediciones del 30-11-2026 al 5-12-2026", html)
        self.assertIn("2 indicadores tienen un historial que empieza después del 6-12-2026: se muestran con su dato actual, sin línea base ni valoración.", html)
        self.assertIn("Otros 1 no se han podido pedir por un fallo pasajero del MCP", html)

    def test_calendario_explica_mes_y_por_confirmar(self):
        h = M.seccion_calendario()
        self.assertIn("Si el organismo solo ha anunciado el mes, sale el mes; si la fecha no está confirmada, se indica «por confirmar».", h)
        self.assertNotIn("son el mes habitual", h)

    def test_enlaces_internos_relativos(self):
        with tempfile.TemporaryDirectory() as t:
            html = self.generar(pathlib.Path(t))
        for h in re.findall(r'href="([^"]+)"', html):
            if not h.startswith(("http://", "https://", "#")):
                self.assertFalse(h.startswith("/"), h)


def destino(pagina_en, html):
    """Rutas (normalizadas desde la raíz del sitio) de los enlaces a metodologia.html de una página que vive en la carpeta pagina_en."""
    return [posixpath.normpath(posixpath.join(pagina_en, h)) for h in re.findall(r'href="([^"]*metodologia\.html)"', html)]


class Enlaces(unittest.TestCase):
    """Cada plantilla enlaza a site/metodologia.html con la ruta relativa que le corresponde a su nivel."""

    def comprobar(self, carpeta, html):
        destinos = destino(carpeta, html)
        self.assertTrue(destinos, carpeta)
        self.assertEqual(set(destinos), {"metodologia.html"}, carpeta)

    def test_pies_por_nivel(self):
        self.comprobar("legislatura", L.PAGE.format(title="t", body="b"))
        self.comprobar("legislatura/territorios", L.TERR_PAGE.format(title="t", body="b"))
        self.comprobar("legislatura/municipios", L.TERR_PAGE.format(title="t", body="b"))  # municipios usa TERR_PAGE
        self.comprobar("memoria", memoria.PAGE.format(title="t", body="b", extra=""))
        self.comprobar("promesas", promesas.PAGE.format(body="b"))
        self.comprobar("titulares", titulares.PAGE.format(body="b", cita=""))
        self.comprobar("verificaciones", verificar.PAGE.format(title="t", body="b"))

    def test_navegacion_de_la_raiz_y_de_informes(self):
        self.comprobar("", estado.PAGE.format(body="b", hoy="2026-12-13"))
        datos = {t: {} for t in cunadeitor.SNAPSHOT_TOOLS}
        self.comprobar("", cunadeitor.render("2026-12-13", datos))
        self.comprobar("informes", cunadeitor.render("2026-12-13", datos, "../"))
        self.comprobar("", oficial.PAGE.format(title="t", body="b", fuente="f"))
        self.comprobar("", M.PAGE.format(body="b", repo="r"))

    def test_municipios_usa_terr_page(self):
        with mock.patch.object(L, "TERR_PAGE", "<html>{title}{body}<a href=\"MARCA\">x</a></html>"):
            html = municipios.render_indice([], "2026-12-13", "aviso")
        self.assertIn("MARCA", html)

    def test_portada_y_xvi_enlazan_boe_y_parametros(self):
        datos = {t: {} for t in cunadeitor.SNAPSHOT_TOOLS}
        self.assertIn('href="../boe.html"', cunadeitor.render("2026-12-13", datos, "../"))
        self.assertIn('href="parametros.html"', cunadeitor.render("2026-12-13", datos))
        xvi = L.render_xvi({}, "2026-12-13")
        self.assertEqual(posixpath.normpath(posixpath.join("legislatura", re.search(r'href="([^"]*boe\.html)"', xvi).group(1))), "boe.html")
        self.assertEqual(posixpath.normpath(posixpath.join("legislatura", re.search(r'href="([^"]*parametros\.html)"', xvi).group(1))), "parametros.html")


if __name__ == "__main__":
    unittest.main()
