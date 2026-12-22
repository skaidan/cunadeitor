#!/usr/bin/env python3
"""Genera el informe diario y guarda una copia de los datos de comovaespana.es/mcp.

Uso: python3 cunadeitor.py [directorio_salida]   (por defecto, el directorio actual)
Crea data/AAAA-MM-DD/<tool>.json, site/index.html, y regenera site/informes/ (un HTML por cada día guardado y su índice).
"""
import datetime
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
from html import escape
import pagina

URL = "https://comovaespana.es/mcp"
SNAPSHOT_TOOLS = ["resumen_de_espana", "ultimos_datos", "proximas_publicaciones"]


def parse_sse(body):
    """Devuelve el primer mensaje JSON-RPC de una respuesta SSE (o JSON plano)."""
    for line in body.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return json.loads(body)


ESPERAS = (2, 5)  # segundos de pausa antes del reintento 1 y 2
REINTENTABLES = (502, 503, 504)


def rpc(method, params, reintentar=True, esperar=None):
    """Una llamada JSON-RPC. Con `reintentar`, ante 502/503/504, error de red o timeout reintenta hasta len(ESPERAS) veces con esas pausas;
    cualquier otro error (4xx, 500, JSON inválido) sube sin reintentar. `esperar` (por defecto time.sleep) se puede inyectar en los tests."""
    esperar = esperar or time.sleep
    for pausa in (*ESPERAS, None) if reintentar else (None,):
        try:
            return _rpc(method, params)
        except urllib.error.HTTPError as e:
            if pausa is None or e.code not in REINTENTABLES:
                raise
            e.close()
        except (urllib.error.URLError, TimeoutError):  # URLError cubre los fallos de red; el timeout puede llegar sin envolver
            if pausa is None:
                raise
        esperar(pausa)


def _rpc(method, params):
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    req = urllib.request.Request(URL, json.dumps(payload).encode(), headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2025-06-18",
        "User-Agent": "cunadeitor/0.1",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return parse_sse(r.read().decode())


def call_tool(name, arguments=None):
    msg = rpc("tools/call", {"name": name, "arguments": arguments or {}})
    if "error" in msg or msg["result"].get("isError"):
        raise RuntimeError(f"{name}: {msg}")
    return json.loads(msg["result"]["content"][0]["text"])


def read_resource(uri):
    msg = rpc("resources/read", {"uri": uri})
    if "error" in msg:
        raise RuntimeError(f"{uri}: {msg}")
    return json.loads(msg["result"]["contents"][0]["text"])


def link(text, url):
    return f'<a href="{escape(url)}">{escape(text)}</a>' if url else escape(text)


def bloque_semana(proximas, hoy, p=""):
    """«Esta semana se publica»: lo que queda desde `hoy` (el día de la ejecución, un date) hasta el domingo, una línea cada una, con enlace al calendario. Sin publicaciones guardadas, nada."""
    pubs = (proximas or {}).get("publicaciones")
    if not pubs:
        return ""
    domingo = pagina.semana_de(hoy)[1]
    quedan = sorted((x for x in pubs if hoy.isoformat() <= x["fecha"] <= domingo.isoformat()), key=lambda x: (x["fecha"], x.get("hora") or ""))
    lineas = "".join(f"<li>{escape('-'.join(reversed(x['fecha'].split('-'))))} {escape(x.get('hora') or '')} · {escape(x['que_se_publica'])} ({escape(x['organismo'])})</li>" for x in quedan)
    return (f'<h2>Esta semana se publica</h2><ul>{lineas}</ul>' if quedan else '<h2>Esta semana se publica</h2><p>No quedan publicaciones previstas esta semana.</p>') \
        + f'<p><a href="{p}calendario.html">Calendario completo y páginas que cambiarán</a></p>'


def render(day, data, p="", hoy=None):
    # hoy: el día en Madrid que decide «esta semana» en la portada (por defecto, el del informe)
    # p: prefijo para llegar a la raíz del sitio desde la página ("" en la portada, "../" en informes/)
    resumen, ultimos, proximas = (data[t] for t in SNAPSHOT_TOOLS)
    rows = "".join(
        f"<tr><td>{link(c['nombre'], c.get('enlace'))}</td><td>{escape(c['ultimo_dato'])}</td>"
        f"<td>{escape(c.get('en_un_anio', ''))}</td><td>{escape(c['fuente'])}</td></tr>"
        for c in resumen.get("cifras_principales", []))
    publicado = "".join(
        f"<li>{escape(p['fecha'])} · {escape(p['que_se_publico'])} ({escape(p['periodo'])}, {escape(p['organismo'])}): "
        + "; ".join(f"{escape(i['nombre'])}: {escape(i.get('ultimo_dato', ''))}" for i in p.get("indicadores", []))
        + "</li>" for p in ultimos.get("publicaciones", []))
    agenda = "".join(
        f"<li>{escape(p['fecha'])} {escape(p.get('hora', ''))} · {escape(p['que_se_publica'])} "
        f"({escape(p['periodo'])}, {escape(p['organismo'])})</li>" for p in proximas.get("publicaciones", []))
    cuerpo = f"""<h1>¿Cómo va España? · {day}</h1>
<form action="{p}buscar.html" method="get" role="search"><label for="q">Buscar indicadores, territorios y páginas</label> <input id="q" name="q" type="search"> <button type="submit">Buscar</button></form>
<h2>Cifras principales</h2>
<table><tr><th>Indicador</th><th>Último dato</th><th>En un año</th><th>Fuente</th></tr>{rows}</table>
<h2>Publicado en los últimos días</h2><ul>{publicado}</ul>
{bloque_semana(proximas, hoy or datetime.date.fromisoformat(day), p)}
<h2>Próximas publicaciones</h2><ul>{agenda}</ul>
<p>Seguimiento oficial: <a href="{p}boe.html">BOE diario</a> · <a href="{p}parametros.html">Parámetros oficiales</a></p>"""
    pie = f'<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="{p}feed.xml">Suscríbete (RSS/Atom)</a> · <a href="{p}erratas.html">Erratas</a></p>'
    cabecera = pagina.abrir(p, "Informes anteriores" if p else "Inicio", f"Cuñadeitor · {day}", head=f'<link rel="alternate" type="application/atom+xml" title="Cuñadeitor" href="{p}feed.xml">\n')
    return pagina.preparar(cabecera + cuerpo + pagina.cerrar(pie))


def render_indice(days):
    items = "".join(f'<li><a href="{d}.html">{d}</a></li>' for d in days)
    pie = '<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="../erratas.html">Erratas</a></p>'
    return pagina.abrir("../", "Informes anteriores", "Cuñadeitor · Informes") + f"<h1>Informes anteriores</h1><ul>{items}</ul>" + pagina.cerrar(pie)


def generar_informes(out):
    """Render sin red de site/informes/<día>.html para cada data/<día>/ completo, más su índice."""
    informes = out / "site" / "informes"
    informes.mkdir(parents=True, exist_ok=True)
    days = []
    for d in sorted((out / "data").glob("????-??-??"), reverse=True):
        files = [d / f"{t}.json" for t in SNAPSHOT_TOOLS]
        if all(f.exists() for f in files):
            data = {t: json.loads(f.read_text()) for t, f in zip(SNAPSHOT_TOOLS, files)}
            (informes / f"{d.name}.html").write_text(render(d.name, data, "../"))
            days.append(d.name)
    (informes / "index.html").write_text(render_indice(days))
    return days


def main(out):
    day = datetime.date.today().isoformat()
    data = {t: call_tool(t) for t in SNAPSHOT_TOOLS}
    snap = out / "data" / day
    snap.mkdir(parents=True, exist_ok=True)
    for name, d in data.items():
        (snap / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    days = generar_informes(out)
    (out / "site" / "index.html").write_text(render(day, data, hoy=pagina.hoy_madrid()))
    print(f"ok {day}: {snap}, {len(days)} informes en {out / 'site' / 'informes'}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."))
