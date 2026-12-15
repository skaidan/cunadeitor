#!/usr/bin/env python3
"""Calendario de publicaciones (site/calendario.html): qué publican los organismos oficiales esta semana, la siguiente y más adelante, y qué páginas nuestras cambiarán.

Sin red: usa la última copia de data/AAAA-MM-DD/proximas_publicaciones.json (la guarda cunadeitor.py cada día). Las publicaciones de días pasados no salen.
«Páginas que cambiarán» sale de lo que ya sabemos de cada indicador, sin inventar relaciones (véase `paginas_de`): el área del informe de la legislatura, el balance por territorio,
el bolsillo. «A fondo» no tiene relación por indicador (se pide cada semana con `datos_a_fondo`), así que no se enlaza.
Un dato puede retrasarse: la página cambia cuando la web de origen lo recoge y se vuelve a generar, no a la hora de la publicación.
Uso: python3 calendario.py   (sin red, antes de buscador.py)
"""
import datetime
from collections import Counter
import pathlib
from html import escape

import bolsillo
import pagina
from legislatura import leer, slug

PAGINA = "calendario.html"
LEG = "legislatura/"
TERRITORIOS = LEG + "territorios/"
BOLSILLO = "bolsillo.html"
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
SIN_PAGINAS = "—"

PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de los calendarios de los organismos oficiales. '
       '<a href="metodologia.html#calendario">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Calendario", "Calendario de publicaciones", PIE))


def fecha_es(iso):
    return "-".join(reversed(iso.split("-")))


def dia_mes(d):
    return f"{d.day}-{d.month}"


def ultima_copia(root):
    """(día, datos) de la copia más reciente de proximas_publicaciones.json, o None."""
    ps = sorted((root / "data").glob("????-??-??/proximas_publicaciones.json"), key=lambda p: p.parent.name)
    return (ps[-1].parent.name, leer(ps[-1])) if ps else None


def contexto(root):
    """Lo que hace falta para ligar un indicador con nuestras páginas."""
    leg = root / "data" / "legislatura"
    return {"base": leer(leg / "linea-base.json"), "balance": leer(leg / "territorios-balance-base.json")}


def paginas_de(indicador_id, ctx):
    """[(título, url relativa a site/)] de las páginas que cambian cuando se publica el indicador, sin repetir y en este orden:
    el área del informe de la legislatura (si tiene línea base), el balance por territorio (si está en el balance territorial) y el bolsillo (si lo alimenta).
    Sin relación clara, ninguna: A fondo no se enlaza porque no hay relación por indicador."""
    out = []
    b = ctx["base"].get(indicador_id)
    if isinstance(b, dict) and b.get("seccion"):
        out.append((f"Informe de la legislatura: {b['seccion']}", f"{LEG}{slug(b['seccion'])}.html#{indicador_id}"))
    t = ctx["balance"].get(indicador_id) or {}
    niveles = [n for n in ("comunidades", "provincias") if t.get(n)]
    if niveles:
        nombre = {("comunidades",): "comunidades autónomas", ("provincias",): "provincias"}.get(tuple(niveles), "comunidades autónomas y provincias")
        out.append((f"Balance por territorio ({nombre})", TERRITORIOS))
    if bolsillo.alimenta(indicador_id):
        out.append(("El bolsillo", BOLSILLO))
    return list(dict.fromkeys(out))


def rango(pagina_):
    """Orden fijo: áreas del informe, balance por territorio y bolsillo; dentro de cada grupo, por título."""
    t, u = pagina_
    return (2 if u == BOLSILLO else 1 if u == TERRITORIOS else 0, t)


def paginas_de_publicacion(p, ctx):
    """Las páginas de todos sus indicadores, una por título: si varios indicadores caen en la misma área se enlaza el área entera, sin ancla."""
    por_titulo = {}
    for i in p.get("indicadores") or []:
        for t, u in paginas_de(i["id"], ctx):
            por_titulo.setdefault(t, []).append(u)
    return sorted(((t, us[0] if len(set(us)) == 1 else us[0].split("#")[0]) for t, us in por_titulo.items()), key=rango)


def semanas(publicaciones, hoy):
    """[(titulo, [publicaciones])] sin lo pasado: esta semana, la que viene y más adelante, por semana ISO (por su lunes, así que el cambio de año no estorba)."""
    lunes_hoy = pagina.semana_de(hoy)[0]
    grupos = {}
    for p in sorted(publicaciones, key=lambda p: (p["fecha"], p.get("hora") or "")):
        d = datetime.date.fromisoformat(p["fecha"])
        if d < hoy:
            continue
        lunes = pagina.semana_de(d)[0]
        grupos.setdefault(min((lunes - lunes_hoy).days // 7, 2), []).append((lunes, p))
    out = []
    for n, items in sorted(grupos.items()):
        lunes = items[0][0]
        if n == 0:
            titulo = f"Esta semana (del {dia_mes(lunes)} al {dia_mes(lunes + datetime.timedelta(days=6))})"
        elif n == 1:
            titulo = f"La semana que viene (del {dia_mes(lunes)} al {dia_mes(lunes + datetime.timedelta(days=6))})"
        else:
            titulo = "Más adelante"
        out.append((titulo, [p for _, p in items]))
    return out


def etiqueta_dia(fecha, hoy):
    d = datetime.date.fromisoformat(fecha)
    t = f"{DIAS[d.weekday()]} {fecha_es(fecha)}"
    return f"<strong>Hoy</strong>, {t}" if d == hoy else t


def nota_habitual(publicaciones):
    """El texto de `la_web_lo_recoge` que más se repite: se dice una vez en la introducción."""
    textos = Counter(p["la_web_lo_recoge"] for p in publicaciones if p.get("la_web_lo_recoge"))
    return textos.most_common(1)[0][0] if textos else None


def fila(p, hoy, ctx, habitual=None):
    paginas = paginas_de_publicacion(p, ctx)
    enlaces = ("<ul>" + "".join(f'<li><a href="{escape(u)}">{escape(t)}</a></li>' for t, u in paginas) + "</ul>") if paginas else SIN_PAGINAS
    if paginas and p.get("la_web_lo_recoge") and p["la_web_lo_recoge"] != habitual:  # solo la que difiere de la de la introducción
        enlaces += f"<p>La web de origen lo recoge {escape(p['la_web_lo_recoge'])}; nuestras páginas cambian después.</p>"
    cal = f'<a href="{escape(p["calendario_oficial"])}">Calendario oficial</a>' if p.get("calendario_oficial") else SIN_PAGINAS
    return (f"<tr><th scope=\"row\">{etiqueta_dia(p['fecha'], hoy)}</th><td>{escape(p.get('hora') or '')}</td><td>{escape(p['que_se_publica'])}</td>"
            f"<td>{escape(p.get('periodo') or '')}</td><td>{escape(p.get('organismo') or '')}</td><td>{cal}</td><td>{enlaces}</td></tr>")


def render(copia, ctx, hoy):
    """copia: (día, datos) o None."""
    cabecera = ("<h1>Calendario de publicaciones</h1><p>Qué publican los organismos oficiales y qué páginas de esta web cambiarán cuando lo hagan. "
                "Solo sale lo que queda desde hoy; los datos se recogen cuando la web de origen los publica, así que un dato puede retrasarse y la página cambiará entonces.</p>")
    if not copia:
        return PAGE.format(body=cabecera + "<p>Todavía no hay una copia del calendario.</p>")
    dia, datos = copia
    aviso = (f"<p class=\"aviso\">Calendario del {fecha_es(dia)}: es la última copia disponible, no la de hoy ({fecha_es(hoy.isoformat())}).</p>" if dia != hoy.isoformat() else "")
    cuerpo = ""
    grupos = semanas(datos.get("publicaciones") or [], hoy)
    habitual = nota_habitual([p for _, ps in grupos for p in ps])
    for titulo, ps in grupos:
        cuerpo += (f"<h2>{escape(titulo)}</h2><div class=\"tabla\"><table><tr><th>Día</th><th>Hora</th><th>Qué se publica</th><th>Periodo</th><th>Organismo</th>"
                   f"<th>Calendario</th><th>Páginas que cambiarán</th></tr>{''.join(fila(p, hoy, ctx, habitual) for p in ps)}</table></div>")
    if not cuerpo:
        cuerpo = "<p>No hay publicaciones previstas desde hoy en la copia del calendario.</p>"
    cals = "".join(f'<li><a href="{escape(c["url"])}">{escape(c["organismo"])}</a></li>' for c in datos.get("calendarios_oficiales") or [] if c.get("url"))
    pie = (f"<h2>Calendarios oficiales</h2><ul>{cals}</ul>" if cals else "")
    cita = f"<p>{escape(datos['como_citar'])}</p>" if datos.get("como_citar") else ""
    hora = f"<p>{escape(datos['hora'])}</p>" if datos.get("hora") else ""
    nota = (f"<p>La web de origen lo recoge {escape(habitual)}; nuestras páginas cambian después. Si alguna publicación difiere, lo dice en su fila.</p>" if habitual else "")
    return PAGE.format(body=cabecera + nota + aviso + hora + cuerpo + pie + cita)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    copia = ultima_copia(root)
    out = root / "site" / PAGINA
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(copia, contexto(root), hoy), encoding="utf-8")
    n = sum(len(ps) for _, ps in semanas(copia[1].get("publicaciones") or [], hoy)) if copia else 0
    print(f"ok {hoy.isoformat()}: {n} publicaciones desde hoy, copia {copia[0] if copia else 'ninguna'}, {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
