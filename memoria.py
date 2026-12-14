#!/usr/bin/env python3
"""Memoria propia: revisiones de los datos, previsiones frente a lo que pasó y encuestas frente al 29-N.

Genera site/memoria/ (index, revisiones, previsiones, encuestas). Fija en data/memoria/ lo que no cambia
(series de la edición base de los indicadores principales, aciertos de las encuestas) y guarda en
data/AAAA-MM-DD/previsiones.json las previsiones del día solo si han cambiado.
Uso: python3 memoria.py
Código de salida: 1 solo si fallan las peticiones del día (previsiones). Los ficheros fijados que
fallen se reintentan en la siguiente ejecución, pero no ponen el job en rojo.
"""
import datetime
import pathlib
import sys
from collections import defaultdict
from decimal import Decimal
from html import escape

from cunadeitor import call_tool
from legislatura import BASE_DIA, anotar, cargar_copias, completar, fijar, guardar, leer, motivo

ANIOS = (2024, 2025, 2026, 2027)
CICLOS = (2026, 2023)

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body><nav><a href="../">Inicio</a> · <a href="./">Memoria</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). {extra} <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a></p></footer></body></html>
"""


def fmt(x, signo=False):
    return (f"{x:+.2f}" if signo else f"{x:.2f}").replace(".", ",")


def decimales(x):
    return max(0, -Decimal(repr(x)).normalize().as_tuple().exponent)  # repr(2e-05) es «2e-05»: Decimal lo entiende


def revisiones_entre(antes, ahora, visto, redondeado=False, **extra):
    """Periodos presentes en dos series [[periodo, valor, ...]] cuyo valor cambia.
    redondeado: las ediciones archivadas vienen redondeadas (3,337 frente a 3,3370455), así que un cambio de
    hasta medio paso de la última cifra del antiguo no cuenta; shortcut: un 4 que era 4,0 pierde ese decimal."""
    previo = {p[0]: p[1] for p in antes}
    out = []
    for p in ahora:
        if p[0] not in previo or previo[p[0]] is None or p[1] is None:
            continue
        margen = 0.5 * 10 ** -decimales(previo[p[0]]) + 1e-9 if redondeado else 0  # medio paso de la última cifra, empates incluidos
        if abs(p[1] - previo[p[0]]) > margen:
            out.append({**extra, "periodo": p[0], "antes": previo[p[0]], "ahora": p[1], "diferencia": round(p[1] - previo[p[0]], 6), "visto": visto})
    return out


def revisiones(copias):
    """copias: [(fecha, {id: {serie}})] por orden de fecha. Cambios de valor de un periodo entre copias consecutivas."""
    out, ultimo = [], {}  # ultimo: última aparición de cada indicador (uno que falta un día no pierde su revisión)
    for f1, b in copias:
        for id_, d in b.items():
            if id_ in ultimo:
                out += revisiones_entre(ultimo[id_].get("serie", []), d.get("serie", []), f1, id=id_)
        ultimo.update(b)
    return out


def revisiones_base(series_base, actual, visto):
    """Serie de la edición base frente a la última copia: [{id, desde, periodo, antes, ahora, ...}]."""
    out = []
    for id_, b in series_base.items():
        if id_ in actual:
            out += revisiones_entre(b["serie"], actual[id_].get("serie", []), visto, redondeado=True, id=id_, desde=b["edicion"])
    return out


def cambio_entre_ediciones(ediciones):
    """Última previsión de un organismo y su cambio (puntos) frente a la edición anterior; None si solo hay una."""
    ult = ediciones[-1]
    ant = ediciones[-2] if len(ediciones) > 1 else None
    return ult, ant, round(ult["prevision"] - ant["prevision"], 6) if ant else None


def serie_base(id_, edicion):
    r = call_tool("consultar_indicador", {"indicador": id_, "publicado_el": edicion, "desde": "2023", "max_puntos": 60})
    return {"edicion": edicion, "serie": r["serie"]["puntos"]}


def pedir_previsiones():
    return {str(a): call_tool("previsiones_economicas", {"anio": a}) for a in ANIOS}  # sin `variable`: una llamada da las cinco


def ultima_previsiones(root):
    copias = sorted((root / "data").glob("????-??-??/previsiones.json"))
    return leer(copias[-1]) if copias else None


def guardar_si_cambia(root, day, nuevas):
    if ultima_previsiones(root) == nuevas:
        return False
    guardar(root / "data" / day / "previsiones.json", nuevas)
    return True


def render_revisiones(rev_copias, rev_base, nombres):
    todas = [{**r, "origen": "copia"} for r in rev_copias] + [{**r, "origen": "base"} for r in rev_base]
    if not todas:
        cuerpo = "<p>Todavía no se ha detectado ninguna revisión.</p>"
    else:
        resumen = defaultdict(lambda: [0, 0, 0])
        for r in todas:
            c = resumen[r["id"]]
            c[0] += 1
            c[1 if r["diferencia"] > 0 else 2] += 1
        filas_r = "".join(f"<tr><td>{escape(nombres.get(i, i))}</td><td>{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td></tr>"
                          for i, c in sorted(resumen.items(), key=lambda t: (-t[1][0], t[0])))
        filas = "".join(
            f"<tr><td>{escape(r['visto'])}</td><td>{escape(nombres.get(r['id'], r['id']))}</td><td>{escape(r['periodo'])}</td>"
            f"<td>{fmt(r['antes'])}</td><td>{fmt(r['ahora'])}</td><td>{fmt(r['diferencia'], True)}</td>"
            f"<td>{('frente a la edición base del ' + escape(r['desde'])) if r['origen'] == 'base' else 'frente a la copia anterior'}</td></tr>"
            for r in sorted(todas, key=lambda r: (r["visto"], r["id"], r["periodo"]), reverse=True))
        cuerpo = (f"<h2>Resumen por indicador</h2><table><tr><th>Indicador</th><th>Revisiones</th><th>Al alza</th><th>A la baja</th></tr>{filas_r}</table>"
                  f"<h2>Revisiones, por fecha en que se vieron</h2><table><tr><th>Visto el</th><th>Indicador</th><th>Periodo</th><th>Antes</th>"
                  f"<th>Ahora</th><th>Diferencia</th><th>Comparación</th></tr>{filas}</table>")
    intro = (f"<p>Un periodo ya publicado cuyo valor cambia: se compara cada copia diaria con la anterior (todos los indicadores) y, "
             f"para los indicadores principales, la serie tal como estaba en su edición base (la del {BASE_DIA}, o la más cercana) con la serie actual. "
             f"Solo se anota si el valor subió o bajó; no se valora.</p>")
    return PAGE.format(title="Revisiones de los datos", body=f"<h1>Revisiones de los datos</h1>{intro}{cuerpo}", extra="")


def render_previsiones(prev):
    if not prev:
        return PAGE.format(title="Previsiones", body="<h1>Previsiones frente a lo que pasó</h1><p>Todavía no hay previsiones guardadas.</p>", extra="")
    primero = next(iter(prev.values()))
    body = (f"<h1>Previsiones frente a lo que pasó</h1><p class=\"aviso\">{escape(primero['aviso'])}</p>"
            f"<p>Desvío = previsión menos dato real, en puntos, tal como lo da la fuente.</p>")
    for anio, r in prev.items():
        body += f"<h2>{escape(anio)}</h2>"
        for v in r["por_variable"]:
            body += f"<h3>{escape(v['variable'])}</h3><p>{escape(v['que_se_compara'])} Unidad: {escape(v['unidad'])}.</p>"
            if "dato_real" in v:
                d = v["dato_real"]
                body += f"<p>Dato real: {escape(d['texto'])}. Fuente: <a href=\"{escape(d['url'])}\">{escape(d['fuente'])}</a>.</p>"
                filas = "".join(f"<tr><td>{escape(o['organismo'])}</td><td>{escape(e['edicion'])}</td><td>{fmt(e['prevision'])}</td>"
                                f"<td>{fmt(e['desvio'], True) if e.get('desvio') is not None else ''}</td></tr>"
                                for o in v["previsiones"] for e in o["ediciones"])
                body += f"<table><tr><th>Organismo</th><th>Edición</th><th>Previsión</th><th>Desvío</th></tr>{filas}</table>"
            else:
                filas = ""
                for o in v["previsiones"]:
                    if not o["ediciones"]:
                        continue
                    ult, ant, c = cambio_entre_ediciones(o["ediciones"])
                    todas = ", ".join(f"{escape(e['edicion'])}: {fmt(e['prevision'])}" for e in o["ediciones"])
                    filas += (f"<tr><td>{escape(o['organismo'])}</td><td>{escape(ult['edicion'])}</td><td>{fmt(ult['prevision'])}</td>"
                              f"<td>{(fmt(c, True) + ' frente a ' + escape(ant['edicion'])) if ant else 'primera edición'}</td>"
                              f"<td><details><summary>Todas ({len(o['ediciones'])})</summary>{todas}</details></td></tr>")
                body += (f"<p>{escape(v.get('aun_sin_dato_real', ''))}</p><table><tr><th>Organismo</th><th>Última edición</th><th>Previsión</th>"
                         f"<th>Cambio entre ediciones</th><th></th></tr>{filas}</table>")
    return PAGE.format(title="Previsiones", body=body, extra=escape(primero.get("como_citar", "")))


def render_encuestas(ciclos):
    body = "<h1>Encuestas frente a las elecciones</h1>"
    extra = ""
    for ciclo, r in ciclos.items():
        filas = ""
        for e in sorted(r["empresas"], key=lambda e: (e.get("error_cuatro_grandes_puntos") is None, e.get("error_cuatro_grandes_puntos") or 0)):
            det = "".join(f"<li>{escape(d)}</li>" for d in e.get("detalle", []))
            medio = escape(f"{e['empresa']} ({e['medio']})" if e.get("medio") else e["empresa"])
            if e.get("url"):
                medio = f"<a href=\"{escape(e['url'])}\">{medio}</a>"
            err = e.get("error_cuatro_grandes_puntos")
            filas += (f"<tr><td>{medio}</td><td>{e.get('dias_antes_de_votar', '')}</td><td>{fmt(err) if err is not None else ''}</td>"
                      f"<td>{fmt(e['error_medio_puntos']) if e.get('error_medio_puntos') is not None else ''}</td>"
                      f"<td>{fmt(e['error_medio_escanos']) if e.get('error_medio_escanos') is not None else ''}</td>"
                      f"<td>{'sí' if e.get('acerto_el_ganador') else 'no' if e.get('acerto_el_ganador') is not None else ''}</td>"
                      f"<td><details><summary>Detalle</summary><ul>{det}</ul></details></td></tr>")
        body += (f"<h2>Elecciones del {escape(r['elecciones'])}</h2><p>{escape(r['que_se_compara'])}</p>"
                 + (f"<p class=\"aviso\">{escape(r['aviso'])}</p>" if r.get("aviso") else "")
                 + f"<table><tr><th>Medio</th><th>Días antes de votar</th><th>Error de los cuatro grandes (puntos)</th><th>Error medio (puntos)</th>"
                   f"<th>Error medio (escaños)</th><th>¿Acertó el ganador?</th><th></th></tr>{filas}</table>")
        extra = escape(r.get("atribucion", ""))
    return PAGE.format(title="Encuestas frente a las elecciones", body=body, extra=extra)


def render_index():
    body = ("<h1>Memoria</h1><ul><li><a href=\"revisiones.html\">Revisiones de los datos</a></li>"
            "<li><a href=\"previsiones.html\">Previsiones frente a lo que pasó</a></li>"
            "<li><a href=\"encuestas.html\">Encuestas frente a las elecciones</a></li></ul>")
    return PAGE.format(title="Memoria", body=body, extra="")


def main(root=pathlib.Path(".")):
    day = datetime.date.today().isoformat()
    leg, mem = root / "data" / "legislatura", root / "data" / "memoria"
    base = leer(leg / "linea-base.json")
    ids = [i["indicador"] for i in leer(leg / "xv-principales.json").get("indicadores", []) if i["indicador"] in base]
    series, f_series = completar(mem / "series-base.json", ids, lambda i: serie_base(i, base[i]["edicion"]))
    f_enc = {}
    ciclos = {c: fijar(mem / f"encuestas-acierto-{c}.json",
                       lambda c=c: call_tool("encuestas_electorales", {"ver": "acierto", "ciclo": c}), f_enc) for c in CICLOS}
    fallos_dia = {}
    try:
        guardar_si_cambia(root, day, pedir_previsiones())
    except Exception as e:
        fallos_dia["previsiones"] = motivo(e)

    copias = cargar_copias(root)
    nombres = {i: b["nombre"] for i, b in base.items()}
    rev_base = revisiones_base(series, copias[-1][1], copias[-1][0]) if copias else []
    out = root / "site" / "memoria"
    out.mkdir(parents=True, exist_ok=True)
    (out / "revisiones.html").write_text(render_revisiones(revisiones(copias), rev_base, nombres))
    (out / "previsiones.html").write_text(render_previsiones(ultima_previsiones(root)))
    (out / "encuestas.html").write_text(render_encuestas({c: r for c, r in ciclos.items() if r}))
    (out / "index.html").write_text(render_index())
    print(f"ok {day}: {len(revisiones(copias))} revisiones entre copias, {len(rev_base)} frente a la edición base, {out}")
    print("fallos fijados:", {**f_series, **f_enc} or "ninguno", "| fallos del día:", fallos_dia or "ninguno")
    anotar(root, "memoria", {"series_base": f_series, "encuestas": f_enc, "previsiones": fallos_dia})
    return fallos_dia


if __name__ == "__main__":
    fallos = main()
    for k, v in fallos.items():
        print(f"error en {k}: {v}", file=sys.stderr)
    sys.exit(1 if fallos else 0)
