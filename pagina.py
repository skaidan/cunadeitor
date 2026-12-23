"""Estilo, menú y estructura comunes de todas las páginas de site/. Sin red y sin importar otros scripts del repo.

Cada plantilla se construye con `plantilla(...)` (cadena para `.format` con `{body}`) y se envuelve en `Plantilla`, cuyo `.format` devuelve la página
ya preparada: cada <table> dentro de un <div class="tabla"> (que desplaza en horizontal en vez de ensanchar la página) y con `scope` en los <th>.
"""
import datetime
import re
import zoneinfo

SECCIONES = [("Inicio", ""), ("Legislatura", "legislatura/"), ("Verificaciones", "verificaciones/"), ("Promesas", "promesas/"), ("Memoria", "memoria/"),
             ("Titulares", "titulares/"), ("Semanal", "semanal/"), ("Calendario", "calendario.html"), ("Bolsillo", "bolsillo.html"), ("Votaciones", "votaciones.html"), ("Presupuestos", "presupuestos.html"), ("Contratos", "contratos.html"), ("Presidentes", "presidentes.html"), ("Europa", "europeo.html"), ("Luz", "luz.html"), ("A fondo", "fondo/"), ("Buscar", "buscar.html"),
             ("BOE", "boe.html"), ("Parámetros", "parametros.html"), ("Estado", "estado.html"), ("Informes anteriores", "informes/"), ("Metodología", "metodologia.html")]

# (descripción, texto o línea, fondo, mínimo): el test calcula el ratio de contraste de cada par
BLANCO, GRIS_AVISO = "#fff", "#f4f4f4"
ENLACE, MEJOR, PEOR, NEUTRO, CITA, BORDE = "#0b57a4", "#060", "#a00", "#666", "#333", "#666"
CONTRASTES = [("texto", "#000", BLANCO, 4.5), ("enlace", ENLACE, BLANCO, 4.5), ("enlace sobre aviso", ENLACE, GRIS_AVISO, 4.5),
              ("mejor", MEJOR, BLANCO, 4.5), ("peor", PEOR, BLANCO, 4.5), ("sin cambio", NEUTRO, BLANCO, 4.5), ("cita", CITA, BLANCO, 4.5),
              ("texto sobre aviso", "#000", GRIS_AVISO, 4.5), ("salto al contenido", "#fff", "#000", 4.5), ("borde del aviso", BORDE, BLANCO, 3.0),
              ("gráfica: línea de España", "#036", BLANCO, 3.0), ("gráfica: media de la UE", "#888", BLANCO, 3.0), ("gráfica: línea base", "#a60", BLANCO, 3.0),
              ("gráfica: texto", "#222", BLANCO, 4.5), ("gráfica: texto secundario", "#555", BLANCO, 4.5), ("gráfica: barras de hombres", "#1a73b8", BLANCO, 3.0),
              ("gráfica: barras de mujeres", "#c0562b", BLANCO, 3.0)]
DECORATIVOS = {"#ddd"}  # la rejilla de la pirámide: no transmite información

ESTILO = f"""body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5;overflow-wrap:break-word}}
a{{color:{ENLACE}}}a:focus-visible,input:focus-visible,button:focus-visible,select:focus-visible,summary:focus-visible{{outline:3px solid {ENLACE};outline-offset:2px}}
.salto{{position:absolute;left:-999px;top:0;background:#000;color:#fff;padding:.5rem 1rem;z-index:10}}.salto:focus{{left:0}}
nav a{{display:inline-block;padding:.3rem .5rem;min-height:1.5rem}}nav a[aria-current=page]{{font-weight:bold;text-decoration:none;border-bottom:3px solid {ENLACE}}}
.tabla{{overflow-x:auto;margin:.5rem 0}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
article{{border-top:1px solid #ccc;padding:.5rem 0}}svg{{max-width:100%;height:auto}}img{{max-width:100%;height:auto}}
.aviso{{background:{GRIS_AVISO};padding:.5rem 1rem;border-left:4px solid {BORDE}}}
input,button,select{{font:inherit;padding:.3rem}}input[type=search]{{max-width:100%}}"""


def menu(p="", actual=None):
    """Menú completo y único; p es el prefijo relativo para llegar a la raíz del sitio ("" en la raíz, "../" un nivel más abajo)."""
    actual_ = ' aria-current="page"'
    enlaces = "".join(f'<a href="{p + destino or "./"}"{actual_ if nombre == actual else ""}>{nombre}</a>' for nombre, destino in SECCIONES)
    return f'<nav aria-label="Secciones">{enlaces}</nav>'


def abrir(p="", actual=None, titulo="", css="", head=""):
    """Desde <!DOCTYPE> hasta <main id="contenido"> (HTML tal cual; css es el estilo propio de la página, solo lo que no sea común)."""
    return ('<!DOCTYPE html>\n<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>{titulo}</title>\n{head}<style>{ESTILO}{css}</style>\n</head><body>\n"
            f'<a class="salto" href="#contenido">Saltar al contenido</a>\n{menu(p, actual)}\n<main id="contenido">\n')


def cerrar(pie):
    return f"\n</main>\n<footer>{pie}</footer></body></html>\n"


def plantilla(p="", actual=None, titulo="{title}", pie="", css="", head=""):
    """Cadena para `.format` con {body}; titulo, pie y head ya vienen listos para `.format` (con sus campos y las llaves dobladas)."""
    def seguro(x):
        return x.replace("{", "{{").replace("}", "}}")
    ini = abrir(p, actual, "\x00T", css, "\x00H")
    ini = seguro(ini).replace("\x00T", titulo).replace("\x00H", head)
    return ini + "{body}" + cerrar(pie)


RE_TABLA = re.compile(r'(<div class="tabla">\s*)?(<table\b.*?</table>)', re.S)
RE_FILA = re.compile(r"<tr\b[^>]*>.*?</tr>", re.S)
RE_CELDA = re.compile(r"<(th|td)\b([^>]*)>", re.S)


def _scope_fila(m):
    fila = m.group(0)
    celdas = RE_CELDA.findall(fila)
    tipo = "col" if all(t == "th" for t, _ in celdas) else "row"

    def poner(c):
        if c.group(1) != "th" or "scope=" in c.group(2):
            return c.group(0)
        return f'<th scope="{tipo}"{c.group(2)}>'
    return RE_CELDA.sub(poner, fila)


RE_PROTEGIDO = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->)", re.S | re.I)


def _tablas(html):
    html = RE_TABLA.sub(lambda m: m.group(0) if m.group(1) else f'<div class="tabla">{m.group(2)}</div>', html)
    return RE_TABLA.sub(lambda m: (m.group(1) or "") + RE_FILA.sub(_scope_fila, m.group(2)), html)


def hoy_madrid(ahora=None):
    """El día en Madrid (el runner de Actions está en UTC). `ahora` (un datetime con zona) se pasa en los tests."""
    ahora = ahora or datetime.datetime.now(datetime.timezone.utc)
    return ahora.astimezone(zoneinfo.ZoneInfo("Europe/Madrid")).date()


def sin_comillas(texto, reemplazos=()):
    """Un texto de la fuente que nombra campos entre comillas invertidas: se dice con palabras (reemplazos: pares campo, texto) y se quitan las que queden."""
    for campo, palabras in reemplazos:
        texto = texto.replace(f"`{campo}`", palabras)
    return texto.replace("`", "")


def semana_de(dia):
    """(lunes, domingo) de la semana ISO del día: la única definición de «esta semana» (calendario y portada)."""
    lunes = dia - datetime.timedelta(days=dia.weekday())
    return lunes, lunes + datetime.timedelta(days=6)


def preparar(html):
    """Cada <table> en <div class="tabla"> (sin duplicarlo) y scope en los <th> que no lo tengan: col en las filas solo de cabecera, row en las demás.
    Idempotente. No toca lo que esté dentro de <script>, <style> o comentarios. No admite tablas anidadas (no las hay; test_pagina falla si aparece una)."""
    partes = RE_PROTEGIDO.split(html)  # las posiciones impares son lo protegido
    return "".join(x if i % 2 else _tablas(x) for i, x in enumerate(partes))


class Plantilla(str):
    """Plantilla de página: `.format` devuelve la página ya preparada."""

    def format(self, *args, **kwargs):
        return preparar(super().format(*args, **kwargs))


def luminancia(color):
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    canales = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in canales]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contraste(a, b):
    """Ratio de contraste WCAG entre dos colores #rgb o #rrggbb."""
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
