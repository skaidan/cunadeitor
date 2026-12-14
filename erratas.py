#!/usr/bin/env python3
"""Fe de erratas (site/erratas.html): los errores que Cuñadeitor llegó a publicar y ya están corregidos. No pide nada a la red.

Lee data/erratas.json, escrito a mano: lista de {id, titulo, publicado, corregido, que, correcto, como, paginas: [[nombre, url relativa]]}.
Si el fichero no es válido, sale con error y no escribe la página. feed.py (una entrada por errata), semanal.py, buscador.py y
metodologia.py leen la misma lista.
Uso: python3 erratas.py
"""
import datetime
import json
import pathlib
import re
import sys
from html import escape

ISSUES = "https://github.com/skaidan/cunadeitor/issues"
PAGINA = "erratas.html"
TEXTOS = ("id", "titulo", "que", "correcto", "como")
RE_ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def fecha_es(iso):
    return "-".join(reversed(iso.split("-")))


def validar(datos):
    """La lista de erratas, ordenada por fecha de corrección descendente; ValueError con el motivo si algo no cuadra."""
    if not isinstance(datos, list):
        raise ValueError("erratas.json debe ser una lista")
    ids = set()
    for n, e in enumerate(datos, 1):
        donde = f"errata {n}"
        if not isinstance(e, dict):
            raise ValueError(f"{donde}: no es un objeto")
        for k in TEXTOS:
            if not isinstance(e.get(k), str) or not e[k].strip():
                raise ValueError(f"{donde}: falta «{k}» o no es texto")
        donde = f"errata «{e['id']}»"
        if not RE_ID.fullmatch(e["id"]):
            raise ValueError(f"{donde}: el id solo puede llevar minúsculas, números y guiones")
        if e["id"] in ids:
            raise ValueError(f"{donde}: id repetido")
        ids.add(e["id"])
        for k in ("publicado", "corregido"):
            try:
                if not isinstance(e.get(k), str) or datetime.date.fromisoformat(e[k]).isoformat() != e[k]:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{donde}: «{k}» no es una fecha AAAA-MM-DD")
        if e["publicado"] > e["corregido"]:
            raise ValueError(f"{donde}: se publicó ({e['publicado']}) después de corregirse ({e['corregido']})")
        paginas = e.get("paginas")
        if not isinstance(paginas, list):
            raise ValueError(f"{donde}: «paginas» debe ser una lista")
        for p in paginas:
            if not (isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) and x.strip() for x in p)):
                raise ValueError(f"{donde}: cada página es [nombre, url]")
            if re.match(r"[a-z][a-z0-9+.-]*:|//|/", p[1]) or ".." in p[1].split("/"):
                raise ValueError(f"{donde}: la URL «{p[1]}» debe ser interna y relativa a la raíz del sitio")
    return sorted(datos, key=lambda e: (e["corregido"], e["id"]), reverse=True)


def cargar(root):
    """Las erratas validadas de data/erratas.json (ValueError si no es válido; sin fichero, ninguna)."""
    path = root / "data" / "erratas.json"
    if not path.exists():
        return []
    try:
        datos = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise ValueError(f"{path} no es JSON válido: {e}")
    return validar(datos)


def cuando(e):
    return f"el {fecha_es(e['publicado'])}" if e["publicado"] == e["corregido"] else f"del {fecha_es(e['publicado'])} al {fecha_es(e['corregido'])}"


PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Erratas</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}article{{margin:1.5rem 0;padding-top:.5rem;border-top:1px solid #ccc}}</style>
</head><body><nav><a href="./">Inicio</a> · <a href="legislatura/">Legislatura</a> · <a href="verificaciones/">Verificaciones</a> · <a href="promesas/">Promesas</a> · <a href="memoria/">Memoria</a> · <a href="titulares/">Titulares</a> · <a href="semanal/">Semanal</a> · <a href="bolsillo.html">Bolsillo</a> · <a href="fondo/">A fondo</a> · <a href="buscar.html">Buscar</a> · <a href="boe.html">BOE</a> · <a href="parametros.html">Parámetros</a> · <a href="estado.html">Estado</a> · <a href="metodologia.html">Metodología</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="metodologia.html">Metodología</a> · <a href="erratas.html">Erratas</a></p></footer></body></html>
"""


def render_errata(e):
    paginas = " · ".join(f'<a href="{escape(u)}">{escape(n)}</a>' for n, u in e["paginas"])
    return (f'<article id="{escape(e["id"])}"><h2>{escape(e["titulo"])}</h2>'
            f"<p>Publicado {cuando(e)}.</p>"
            f"<p><strong>Qué estaba mal.</strong> {escape(e['que'])}</p>"
            f"<p><strong>Lo correcto.</strong> {escape(e['correcto'])}</p>"
            f"<p><strong>Cómo se corrigió.</strong> {escape(e['como'])}</p>"
            + (f"<p><strong>Páginas.</strong> {paginas}</p>" if paginas else "") + "</article>")


def render(erratas):
    cuerpo = ("<h1>Erratas</h1><p>Los errores que Cuñadeitor llegó a publicar y que ya están corregidos, con lo que estaba mal, lo correcto y cómo se "
              "corrigió. Las más recientes, primero.</p>"
              + ("".join(render_errata(e) for e in erratas) if erratas else "<p>Todavía no hay ninguna.</p>")
              + "<h2>Qué no se incluye</h2><p>Las revisiones que hacen las propias fuentes de un dato ya publicado están en "
                "<a href=\"memoria/\">Memoria</a>; los fallos de recogida de datos, en <a href=\"estado.html\">Estado de los datos</a>.</p>"
              f"<h2>Cómo avisar de un error</h2><p>Abre una incidencia en <a href=\"{ISSUES}\">{ISSUES}</a>.</p>")
    return PAGE.format(body=cuerpo)


def main(root=pathlib.Path(".")):
    try:
        erratas = cargar(root)
    except ValueError as e:
        print(f"error: erratas.json no es válido: {e}", file=sys.stderr)
        return 1
    out = root / "site" / PAGINA
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(erratas), encoding="utf-8")
    print(f"ok: {len(erratas)} erratas en {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
