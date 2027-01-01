import importlib
import json
import pathlib
import re
import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from unittest import mock

import pagina as P

RAIZ = pathlib.Path(__file__).parent
SIN_CIERRE = {"meta", "link", "br", "img", "input", "hr", "col", "wbr"}


class Auditor(HTMLParser):
    """Recorre una página y recoge su estructura: encabezados, <main>, tablas, ids, enlaces y el salto."""

    def __init__(self):
        super().__init__()
        self.pila, self.encabezados, self.mains, self.ids, self.enlaces = [], [], 0, [], []
        self.tablas_sin_contenedor, self.th_sin_scope, self.menu, self.saltos = 0, 0, [], []
        self.en_nav = False
        self.tablas_anidadas, self.scope_mal, self.fila = 0, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if re.fullmatch(r"h[1-6]", tag):
            self.encabezados.append(int(tag[1]))
        if tag == "main":
            self.mains += 1
        if tag == "table" and any(t == "table" for t, _ in self.pila):
            self.tablas_anidadas += 1
        if tag == "tr":
            self.fila = []
        if tag in ("th", "td") and self.fila is not None:
            self.fila.append((tag, a.get("scope")))
        if tag == "table" and not (self.pila and self.pila[-1][0] == "div" and "tabla" in (self.pila[-1][1].get("class") or "").split()):
            self.tablas_sin_contenedor += 1
        if tag == "th" and "scope" not in a:
            self.th_sin_scope += 1
        if tag == "nav":
            self.en_nav = True
        if tag == "a" and a.get("href"):
            self.enlaces.append(a["href"])
            if self.en_nav:
                self.menu.append(a["href"])
            if a["href"].startswith("#") and a.get("class") == "salto":
                self.saltos.append(a["href"][1:])
        if tag not in SIN_CIERRE:
            self.pila.append((tag, a))

    def handle_endtag(self, tag):
        if tag == "tr" and self.fila is not None:
            solo_th = all(t == "th" for t, _ in self.fila)
            self.scope_mal += [s for t, s in self.fila if t == "th" and s != ("col" if solo_th else "row")]
            self.fila = None
        if tag == "nav":
            self.en_nav = False
        for i in range(len(self.pila) - 1, -1, -1):
            if self.pila[i][0] == tag:
                del self.pila[i:]
                break


def auditar(html, destino, raiz_site):
    """Lista de problemas de estructura de una página; destino es su ruta dentro de site/ (con /)."""
    a = Auditor()
    a.feed(html)
    problemas = []
    if a.encabezados.count(1) != 1:
        problemas.append(f"{a.encabezados.count(1)} h1")
    previo = 0
    for h in a.encabezados:
        if h > previo + 1:
            problemas.append(f"salto de encabezado h{previo} -> h{h}")
        previo = h
    if a.mains != 1:
        problemas.append(f"{a.mains} <main>")
    if len(a.saltos) != 1 or a.saltos[0] not in a.ids:
        problemas.append("el enlace de salto no apunta a un id existente")
    if a.tablas_sin_contenedor:
        problemas.append(f"{a.tablas_sin_contenedor} tablas sin contenedor")
    if a.th_sin_scope:
        problemas.append(f"{a.th_sin_scope} th sin scope")
    if a.tablas_anidadas:
        problemas.append(f"{a.tablas_anidadas} tablas anidadas (preparar() no las admite)")
    if a.scope_mal:
        problemas.append(f"scope incorrecto {sorted(set(map(str, a.scope_mal)))}: col en filas solo de th, row si la fila tiene td")
    repetidos = sorted({i for i in a.ids if a.ids.count(i) > 1})
    if repetidos:
        problemas.append(f"ids repetidos {repetidos[:3]}")
    carpeta = (raiz_site / destino).parent
    for href in a.menu:
        ruta = (carpeta / href.split("#")[0]).resolve()
        if not (ruta.is_file() or (ruta / "index.html").is_file()):
            problemas.append(f"enlace del menú que no resuelve: {href}")
    if len(a.menu) != len(P.SECCIONES):
        problemas.append(f"menú con {len(a.menu)} enlaces")
    return problemas, a.enlaces


class Menu(unittest.TestCase):
    def test_menu_por_nivel(self):
        for p, inicio in (("", "./"), ("../", "../"), ("../../", "../../")):
            m = P.menu(p)
            self.assertIn(f'<a href="{inicio}">Inicio</a>', m)
            self.assertIn(f'<a href="{p}legislatura/">Legislatura</a>', m)
            self.assertIn(f'<a href="{p}metodologia.html">Metodología</a>', m)
            self.assertEqual(m.count("<a "), len(P.SECCIONES))

    def test_aria_current_solo_en_la_actual(self):
        m = P.menu("../", "Memoria")
        self.assertEqual(m.count("aria-current"), 1)
        self.assertIn('<a href="../memoria/" aria-current="page">Memoria</a>', m)
        self.assertNotIn("aria-current", P.menu("../"))

    def test_plantilla_con_salto_main_y_llaves(self):
        t = P.Plantilla(P.plantilla("../", "Promesas", "{title}", "<p>{extra}</p>", css=".a{color:red}"))
        h = t.format(title="T", body="<h1>x</h1>", extra="e")
        self.assertIn('<a class="salto" href="#contenido">Saltar al contenido</a>', h)
        self.assertEqual(h.count('<main id="contenido">'), 1)
        self.assertIn(".a{color:red}", h)
        self.assertIn("<title>T</title>", h)
        self.assertIn("<footer><p>e</p></footer>", h)


class Preparar(unittest.TestCase):
    def test_envuelve_las_tablas_sin_duplicar(self):
        h = '<table><tr><th>a</th></tr></table><div class="tabla"><table><tr><td>1</td></tr></table></div><table class="x"><tr><td>2</td></tr></table>'
        r = P.preparar(h)
        self.assertEqual(r.count('<div class="tabla">'), 3)
        self.assertEqual(r.count("<table"), 3)
        self.assertEqual(P.preparar(r), r)  # idempotente

    def test_scope(self):
        h = '<table><tr><th>Col</th><th scope="row">ya</th></tr><tr><th>Fila</th><td>1</td></tr><tr><th class="n">Otra</th><td>2</td></tr></table>'
        r = P.preparar(h)
        self.assertIn('<th scope="col">Col</th>', r)
        self.assertIn('<th scope="row">ya</th>', r)
        self.assertIn('<th scope="row">Fila</th>', r)
        self.assertIn('<th scope="row" class="n">Otra</th>', r)
        self.assertEqual(P.preparar(r), r)

    def test_no_toca_script_style_ni_comentarios(self):
        t = "<table><tr><th>a</th></tr></table>"
        h = f"<script>var x = '{t}';</script><style>/* {t} */</style><!-- {t} -->{t}"
        r = P.preparar(h)
        self.assertEqual(r.count('<div class="tabla">'), 1)
        self.assertIn(f"var x = '{t}';", r)
        self.assertIn(f"/* {t} */", r)
        self.assertIn(f"<!-- {t} -->", r)
        self.assertEqual(P.preparar(r), r)

    def test_sin_tablas_no_toca_nada(self):
        self.assertEqual(P.preparar("<p>hola</p>"), "<p>hola</p>")


class Metodologia(unittest.TestCase):
    def test_apartado_de_accesibilidad_dice_lo_que_no_se_ha_comprobado(self):
        import metodologia
        h = metodologia.seccion_accesibilidad()
        for texto in ("375 píxeles", "15-12-2026", "280 páginas", "no un test automático", "con el teclado en la portada, el informe de la legislatura y el buscador", "No afirmamos que la web cumpla ninguna norma", "no se ha probado con lectores de pantalla", "auditoría externa",
                      "https://github.com/skaidan/cunadeitor/issues"):
            self.assertIn(texto, h)


class Contraste(unittest.TestCase):
    def test_ratio_conocido(self):
        self.assertAlmostEqual(P.contraste("#000", "#fff"), 21.0, places=1)
        self.assertAlmostEqual(P.contraste("#fff", "#fff"), 1.0, places=2)

    def test_colores_del_estilo(self):
        for nombre, a, b, minimo in P.CONTRASTES:
            self.assertGreaterEqual(P.contraste(a, b), minimo, nombre)

    def test_fill_y_stroke_de_las_graficas_estan_en_la_tabla_o_son_decorativos(self):
        import afondo
        colores = {a for _, a, _, _ in P.CONTRASTES}
        self.assertTrue({afondo.AZUL, afondo.NARANJA} <= colores)
        for f in RAIZ.glob("*.py"):
            if f.name.startswith("test_"):
                continue
            for c in re.findall(r'(?:fill|stroke)=\\?"(#[0-9a-fA-F]{3,6})', f.read_text(encoding="utf-8")):
                self.assertTrue(c in colores or c in P.DECORATIVOS, f"{f.name}: {c} no está en CONTRASTES ni en DECORATIVOS")

    def test_los_colores_de_texto_del_estilo_estan_en_la_tabla(self):
        """Todo `color:#xxx` de las plantillas está en CONTRASTES (texto ≥ 4,5 sobre blanco) y nada depende solo del color."""
        colores = {a for _, a, _, _ in P.CONTRASTES}
        for f in RAIZ.glob("*.py"):
            if f.name.startswith("test_"):
                continue
            for c in re.findall(r"[^-]color:(#[0-9a-fA-F]{3,6})", f.read_text(encoding="utf-8")):
                self.assertIn(c, colores, f"{f.name} usa color:{c}, que no está en pagina.CONTRASTES")


class Paginas(unittest.TestCase):
    """Genera con los datos del repo (copiados, sin red) las páginas de cada script y comprueba su estructura."""

    @classmethod
    def setUpClass(cls):
        if not (RAIZ / "data" / "legislatura" / "linea-base.json").exists():
            raise unittest.SkipTest("sin datos en data/")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.tmp.name)
        for d in ("data", "declaraciones", "resultados", "promesas"):
            shutil.copytree(RAIZ / d, cls.root / d)
        import elecciones, test_elecciones
        ine = json.loads((cls.root / "data/legislatura/municipios.json").read_text(encoding="utf-8"))[0]["codigo_ine"]
        cls.ine = ine
        (cls.root / "data/elecciones").mkdir(exist_ok=True)
        (cls.root / "data/elecciones/2026-11-29.json").write_text(json.dumps({"escrutinio": "provisional", "recogido_el": "2026-12-23", "territorios": {
            "comunidades/Madrid": elecciones.validar(test_elecciones.resp("Madrid"), "comunidades", "Madrid"),
            "provincias/Madrid": elecciones.validar(test_elecciones.resp("Madrid", "provincia"), "provincias", "Madrid"),
            f"municipios/{ine}": elecciones.validar(test_elecciones.resp("Pueblo", "municipio", codigo=ine), "municipios", ine)}}), encoding="utf-8")
        base = json.loads((cls.root / "data/legislatura/linea-base.json").read_text(encoding="utf-8"))
        catalogo = {"indicadores": [{"id": i, "nombre": v["nombre"], "seccion": v["seccion"], "unidad": v["unidad"], "enlace": f"https://comovaespana.es/indicador/{i}/"}
                                    for i, v in base.items()]}

        def sin_red(*a, **k):
            raise RuntimeError("sin red")
        nombres = ("legislatura", "memoria", "oficial", "promesas", "verificar", "titulares", "estado", "bolsillo", "afondo", "votaciones", "presupuestos", "contratos", "presidentes", "europeo", "luz", "desgloses", "cunadeitor", "municipios")
        mods = {n: importlib.import_module(n) for n in nombres}
        with mock.patch("builtins.print"), mock.patch("sys.stderr"):
            parches = [mock.patch.object(m, "call_tool", sin_red) for m in mods.values() if hasattr(m, "call_tool")]
            parches.append(mock.patch.object(mods["legislatura"], "read_resource", lambda u: catalogo))
            for p in parches:
                p.start()
            try:
                mods["legislatura"].main(cls.root)
                mods["memoria"].main(cls.root)
                mods["promesas"].main(cls.root)
                mods["verificar"].main(cls.root)
                mods["titulares"].main([], cls.root)
                mods["afondo"].main(cls.root)
                mods["bolsillo"].main(cls.root)
                importlib.import_module("calendario").main(cls.root)
                mods["votaciones"].main(cls.root)
                mods["presupuestos"].main(cls.root)
                mods["contratos"].main(cls.root)
                mods["presidentes"].main(cls.root)
                mods["europeo"].main(cls.root)
                mods["luz"].main(cls.root)
                mods["oficial"].main(cls.root)
                mods["estado"].main(cls.root)
                mods["cunadeitor"].generar_informes(cls.root)
                dia = max(d for d in (cls.root / "data").glob("????-??-??") if all((d / f"{t}.json").exists() for t in mods["cunadeitor"].SNAPSHOT_TOOLS))
                datos = {t: json.loads((dia / f"{t}.json").read_text(encoding="utf-8")) for t in mods["cunadeitor"].SNAPSHOT_TOOLS}
                (cls.root / "site" / "index.html").write_text(mods["cunadeitor"].render(dia.name, datos), encoding="utf-8")
                for n in ("erratas", "metodologia", "feed", "semanal", "buscador"):
                    importlib.import_module(n).main(cls.root)
            finally:
                for p in parches:
                    p.stop()
        cls.site = cls.root / "site"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_hay_paginas_de_cada_script(self):
        rutas = {p.relative_to(self.site).as_posix() for p in self.site.rglob("*.html")}
        for esperada in ("legislatura/index.html", "memoria/index.html", "promesas/index.html", "verificaciones/index.html", "titulares/index.html", "fondo/index.html",
                         "bolsillo.html", "boe.html", "parametros.html", "estado.html", "metodologia.html", "erratas.html", "buscar.html", "informes/index.html"):
            self.assertIn(esperada, rutas)
        self.assertTrue(any(r.startswith("semanal/20") for r in rutas))
        self.assertTrue(any(r.startswith("legislatura/territorios/") for r in rutas))
        self.assertTrue(any(r.startswith("legislatura/municipios/") for r in rutas))

    def test_seccion_de_elecciones_en_comunidad_provincia_y_municipio(self):
        carpeta = self.site / "legislatura"
        municipio = next((carpeta / "municipios").glob(f"muni-*-{self.ine}.html"))
        for pagina_ in (carpeta / "territorios/ccaa-madrid.html", carpeta / "territorios/prov-madrid.html", municipio):
            html = pagina_.read_text(encoding="utf-8")
            self.assertEqual(html.count('id="elecciones"'), 1, pagina_.name)
            self.assertIn("Elecciones generales del 29-11-2026", html)
        self.assertNotIn('id="elecciones"', (carpeta / "territorios/ccaa-andalucia.html").read_text(encoding="utf-8"))  # sin dato, no sale

    def test_estructura_de_todas_las_paginas(self):
        fallos = []
        for p in sorted(self.site.rglob("*.html")):
            destino = p.relative_to(self.site).as_posix()
            fallos += [f"{destino}: {x}" for x in auditar(p.read_text(encoding="utf-8"), destino, self.site)[0]]
        self.assertEqual(fallos[:15], [], f"{len(fallos)} problemas")

    def test_ninguna_pagina_huerfana(self):
        """Toda página generada (salvo la portada) la enlaza alguna otra: si no, nadie llega a ella."""
        paginas = {p.resolve(): p.relative_to(self.site).as_posix() for p in self.site.rglob("*.html")}
        entrantes = set()
        for p in self.site.rglob("*.html"):
            for href in auditar(p.read_text(encoding="utf-8"), p.relative_to(self.site).as_posix(), self.site)[1]:
                if re.match(r"[a-z][a-z0-9+.-]*:|#", href):
                    continue
                destino = (p.parent / href.split("#")[0].split("?")[0]).resolve()
                destino = destino / "index.html" if destino.is_dir() else destino
                if destino != p.resolve():
                    entrantes.add(destino)
        huerfanas = sorted(n for r, n in paginas.items() if r not in entrantes and n != "index.html")
        self.assertEqual(huerfanas, [])


if __name__ == "__main__":
    unittest.main()
