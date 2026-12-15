#!/usr/bin/env python3
"""Resumen semanal (site/semanal/AAAA-Wnn.html e index.html) con lo que ya hay en data/: no pide nada a la red ni guarda nada.

Una página por semana ISO completa (lunes a domingo, su domingo es anterior a hoy) con alguna copia diaria. La lógica está en feed.py
(`semanas`, `contenido_semana`); aquí solo se escriben las páginas. Los datos dicen qué cambió, no por qué.
Uso: python3 semanal.py   (después de feed.py)
"""
import datetime
import json
import pathlib
import re
from html import escape

from feed import BASE_URL, clave_semana, contenido_semana, contexto, rango_semana, semanas
from oficial import fecha_es
import pagina

PAGE = pagina.Plantilla(pagina.plantilla('../', 'Semanal', '{title}', '<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a> · <a href="../feed.xml">Suscríbete (RSS/Atom)</a></p>',
                                      css='', head='<link rel="alternate" type="application/atom+xml" title="Cuñadeitor" href="../feed.xml">\n'))


def fechas_es(texto):
    """2026-12-11 → 11-12-2026 en los subtítulos (los ids y las fechas del Atom no cambian)."""
    return re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3-\2-\1", texto)


def relativo(html):
    """Los enlaces del feed son absolutos (BASE_URL); la página está en site/semanal/."""
    return html.replace(BASE_URL, "../")


def proximas(root, c):
    """Publicaciones de los 7 días siguientes al domingo, de la última copia de la semana que tenga el calendario; None si no hay fichero."""
    dias = [f"{c['lunes'] + datetime.timedelta(days=i)}" for i in range(7)]
    for dia in reversed(dias):
        p = root / "data" / dia / "proximas_publicaciones.json"
        if p.exists():
            ini = c["domingo"] + datetime.timedelta(days=1)
            rango = {str(ini + datetime.timedelta(days=i)) for i in range(7)}
            pubs = json.loads(p.read_text(encoding="utf-8")).get("publicaciones", [])
            return sorted((x for x in pubs if x.get("fecha") in rango), key=lambda x: (x["fecha"], x.get("hora") or ""))
    return None


def render_semana(root, c, claves):
    i = claves.index(c["clave"])
    nav = " · ".join(x for x in (f'<a href="{claves[i - 1]}.html">← Semana anterior ({claves[i - 1]})</a>' if i else "",
                                 f'<a href="{claves[i + 1]}.html">Semana siguiente ({claves[i + 1]}) →</a>' if i + 1 < len(claves) else "",
                                 '<a href="./">Todas las semanas</a>') if x)
    cuerpo = (f"<h1>Resumen de la semana {rango_semana(c['lunes'])}</h1><p>{nav}</p>"
              "<p class=\"aviso\">Los datos dicen qué cambió, no por qué. Las valoraciones (mejor, peor, sin cambio) comparan cada indicador con "
              "su línea base del 29-N, no con la semana anterior.</p>")
    if c["desde"]:
        cuerpo += (f"<p class=\"aviso\">Las copias diarias empiezan el {fecha_es(c['desde'])} (copias desde el {fecha_es(c['desde'])}): no hay "
                   "copia anterior al lunes, así que los datos nuevos se comparan con la primera copia de la semana.</p>")
    if c["comparacion"]:
        cuerpo += f"<p>Datos nuevos: copia del {fecha_es(c['comparacion'][0])} frente a la del {fecha_es(c['comparacion'][1])}.</p>"
    cuerpo += "<ul>" + "".join(f'<li><a href="#{s["clave"]}">{escape(s["titulo"])}</a>: {s["n"]}</li>' for s in c["secciones"]) + "</ul>"
    for s in c["secciones"]:
        cuerpo += f'<h2 id="{s["clave"]}">{escape(s["titulo"])}</h2>'
        if not s["n"]:
            cuerpo += "<p>No hubo nada esta semana.</p>"
            continue
        for sub, html in s["partes"]:
            cuerpo += (f"<h3>{escape(fechas_es(sub))}</h3>" if sub else "") + relativo(html)
    pubs = proximas(root, c)
    if pubs is not None:
        filas = "".join(f"<tr><td>{escape(fecha_es(x['fecha']))}</td><td>{escape(x.get('hora') or '')}</td><td>{escape(x['que_se_publica'])}</td>"
                        f"<td>{escape(x.get('periodo') or '')}</td><td>{escape(x.get('organismo') or '')}</td></tr>" for x in pubs)
        cuerpo += ('<h2 id="proxima">Qué se publica la semana siguiente</h2>'
                   + (f"<table><tr><th>Fecha</th><th>Hora</th><th>Qué</th><th>Periodo</th><th>Organismo</th></tr>{filas}</table>"
                      if pubs else "<p>No hay publicaciones previstas en el calendario.</p>")
                   + '<p><a href="../calendario.html">Calendario completo y páginas que cambiarán</a></p>')
    return PAGE.format(title=f"Resumen de la semana {rango_semana(c['lunes'])}", body=cuerpo)


def render_indice(lunes):
    if not lunes:
        cuerpo = "<h1>Resumen semanal</h1><p>Todavía no hay ninguna semana completa (de lunes a domingo) con copias diarias.</p>"
    else:
        items = "".join(f'<li><a href="{clave_semana(l)}.html">{clave_semana(l)}</a>: {escape(rango_semana(l))}</li>' for l in reversed(lunes))
        cuerpo = ("<h1>Resumen semanal</h1><p>Una página por semana completa, de lunes a domingo, con lo que cambió en los datos "
                  f"(no por qué).</p><ul>{items}</ul>")
    return PAGE.format(title="Resumen semanal", body=cuerpo)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    out = root / "site" / "semanal"
    out.mkdir(parents=True, exist_ok=True)
    lunes = semanas(root, hoy)
    (out / "index.html").write_text(render_indice(lunes), encoding="utf-8")
    if lunes:
        ctx, claves = contexto(root), [clave_semana(l) for l in lunes]
        for l in lunes:
            c = contenido_semana(root, l, ctx)
            (out / f"{c['clave']}.html").write_text(render_semana(root, c, claves), encoding="utf-8")
    print(f"ok {hoy}: {len(lunes)} semanas en {out}")
    return lunes


if __name__ == "__main__":
    main()
