#!/usr/bin/env python3
"""Fuente Atom (site/feed.xml) con lo que ya hay en data/: no pide nada a la red.

Entradas, solo de los últimos 30 días:
  novedades   por día: indicadores cuyo dato cambió entre dos copias diarias, con su valoración frente a la línea base
  records     una por récord (contexto_historico) que no estaba en la copia anterior
  titulares   por día de verificación (`verificado_el` en data/titulares/verificados/; si falta, la fecha del titular)
  revisiones  por día: periodos ya publicados cuyo valor cambió entre copias (memoria.py)
  boe         por día: leyes, leyes orgánicas y reales decretos-ley estatales y nombramientos o ceses por real decreto (oficial.py)
  parametros  por día de copia con cambios frente a la copia anterior (la primera, frente a la base) (oficial.py)
  gobierno    por día: personas que entran, salen o cambian de cargo entre dos copias de `gobierno` (legislatura.py)
Uso: python3 feed.py   (sin red; estado.py se ejecuta después)
"""
import datetime
import pathlib
from collections import Counter
from html import escape

from legislatura import cargar_copias, leer, novedades, slug, valoracion
from memoria import revisiones
from oficial import ESTATALES, cargar_boe, clasificar, copias_parametros, diferencias, enlace, fecha_es
from titulares import cargar_candidatos, ficheros

BASE_URL = "https://skaidan.github.io/cunadeitor/"
TAG = "tag:skaidan.github.io,2026:cunadeitor"
DIAS = 30
MAX_LISTA = 30  # filas por entrada


def url_indicador(id_, base):
    b = base.get(id_)
    return f"{BASE_URL}legislatura/{slug(b['seccion'])}.html#{id_}" if b else f"https://comovaespana.es/indicador/{id_}/"


def entrada(tipo, fecha, id_, titulo, enlace, html):
    return {"id": f"{TAG}/{tipo}/{fecha}" + (f"/{id_}" if id_ else ""), "titulo": titulo, "fecha": fecha,
            "enlace": enlace, "html": html}


def lista(items, total):
    mas = f"<p>Se muestran {MAX_LISTA} de {total}.</p>" if total > MAX_LISTA else ""
    return f"<ul>{''.join(items[:MAX_LISTA])}</ul>{mas}"


def entradas_novedades(copias, base, estac=frozenset()):
    out = []
    for (_, a), (fecha, b) in zip(copias, copias[1:]):
        nov = novedades(a, b)
        if not nov:
            continue
        items = []
        for i, antes, ahora in nov:
            val = valoracion(base[i], ahora, i in estac)[0] if i in base else "sin_valorar"
            nombre = base[i]["nombre"] if i in base else i
            items.append(f'<li><a href="{escape(url_indicador(i, base))}">{escape(nombre)}</a>: {escape(antes["texto"])} → '
                         f'{escape(ahora["texto"])} (frente a la línea base: {escape(val.replace("_", " "))})</li>')
        html = ("<p>Indicadores cuyo dato ha cambiado desde la copia anterior; la valoración es frente a la línea base del 29-N "
                "y solo dice cómo se movió el indicador.</p>" + lista(items, len(items)))
        out.append(entrada("novedades", fecha, None, f"Novedades del {fecha}: {len(nov)} indicadores con dato nuevo",
                           f"{BASE_URL}legislatura/", html))
    return out


def entradas_records(copias, base):
    out = []
    for (_, a), (fecha, b) in zip(copias, copias[1:]):
        if not any(d.get("contexto_historico") for d in a.values()):
            continue  # la copia anterior no guardaba récords: no se sabe cuáles son nuevos
        for i, d in b.items():
            ch = d.get("contexto_historico")
            if not ch or (a.get(i, {}).get("contexto_historico") or {}).get("texto") == ch.get("texto"):
                continue
            nombre = base[i]["nombre"] if i in base else i
            html = (f'<p><a href="{escape(url_indicador(i, base))}">{escape(nombre)}</a>: {escape(d["texto"])}.</p>'
                    f'<p>{escape(ch.get("texto", ""))}</p><p>{escape(ch.get("aviso", ""))}</p>')
            out.append(entrada("record", fecha, i, f"{nombre}: {ch.get('corto') or ch.get('texto', '')}", url_indicador(i, base), html))
    return out


def entradas_titulares(root):
    """Una entrada por día de verificación (`verificado_el`; si falta, la fecha del titular)."""
    cands = {c["id"]: c for c in cargar_candidatos(root)}
    por_dia = {}
    for f in ficheros(root, "verificados"):
        for i, v in leer(f).items():
            por_dia.setdefault(v.get("verificado_el") or f.stem, []).append((i, v))
    out = []
    for fecha, vs in por_dia.items():
        items = []
        for i, v in sorted(vs, key=lambda t: t[0]):
            c = cands.get(i, {})
            veredictos = Counter(x["veredicto_texto"] or x["veredicto"] or "sin veredicto" for x in v["cifras"])
            resumen = ", ".join(f"{escape(k)}: {n}" for k, n in sorted(veredictos.items()))
            url = c.get("url") or ""
            titular = escape(c.get("titular", i))
            enlace = f'<a href="{escape(url)}">{titular}</a>' if url.startswith(("http://", "https://")) else titular
            items.append(f"<li>{enlace} ({escape(c.get('medio', ''))}): {resumen}</li>")
        html = ("<p>Cifras de titulares comparadas con el dato oficial. Las extrae un modelo de IA y pueden estar mal interpretadas; "
                "cada veredicto es sobre una cifra, no sobre el medio.</p>" + lista(items, len(items)))
        out.append(entrada("titulares", fecha, None, f"Titulares verificados el {fecha}: {len(vs)}", f"{BASE_URL}titulares/", html))
    return out


def entradas_revisiones(copias, base):
    por_dia = {}
    for r in revisiones(copias):
        por_dia.setdefault(r["visto"], []).append(r)
    out = []
    for fecha, rs in por_dia.items():
        items = [f'<li>{escape(base[r["id"]]["nombre"] if r["id"] in base else r["id"])} ({escape(r["periodo"])}): '
                 f'{escape(str(r["antes"]))} → {escape(str(r["ahora"]))}</li>' for r in rs]
        html = "<p>Periodos ya publicados cuyo valor ha cambiado desde la copia anterior. No se valora.</p>" + lista(items, len(items))
        out.append(entrada("revisiones", fecha, None, f"Revisiones de datos del {fecha}: {len(rs)} periodos", f"{BASE_URL}memoria/revisiones.html", html))
    return out


def entradas_boe(root):
    out = []
    for fecha, d in cargar_boe(root):
        leyes = [x for x in d.get("seccion_i", []) if clasificar(x["titulo"], x["departamento"])[0] in ESTATALES and not clasificar(x["titulo"], x["departamento"])[1]]
        nombr = d.get("nombramientos", [])
        if not leyes and not nombr:
            continue
        items = [f"<li>{enlace(x['enlace'], x['titulo'] or x['identificador'] or '')} ({escape(x['departamento'] or '')})</li>" for x in leyes + nombr]
        html = ("<p>Del BOE de ese día: leyes, leyes orgánicas y reales decretos-ley estatales, y nombramientos y ceses por real decreto. "
                "No se valora.</p>" + lista(items, len(items)))
        out.append(entrada("boe", fecha, None, f"BOE del {fecha_es(fecha)}: {len(leyes)} normas y {len(nombr)} nombramientos o ceses por real decreto",
                           f"{BASE_URL}boe.html", html))
    return out


def entradas_parametros(root):
    base = leer(root / "data" / "legislatura" / "parametros-base.json")
    previo, out = base or None, []
    for fecha, datos in copias_parametros(root):
        dif = diferencias(previo, datos) if previo else []
        previo = datos
        if not dif:
            continue
        items = []
        for antes, ahora in dif:
            p = ahora or antes
            cambio = (f"{escape(antes['texto'] or '')} → {escape(ahora['texto'] or '')}" if antes and ahora
                      else f"nuevo: {escape(ahora['texto'] or '')}" if ahora else "ya no aparece")
            items.append(f"<li>{escape(p['nombre'])}: {cambio}. Norma: {escape(p['norma'] or '')} {enlace(p['enlace'], 'Fuente')}</li>")
        html = "<p>Parámetros oficiales cuyo valor, texto o norma ha cambiado desde la copia anterior. No se valora.</p>" + lista(items, len(items))
        out.append(entrada("parametros", fecha, None, f"Parámetros oficiales del {fecha_es(fecha)}: {len(dif)} cambios", f"{BASE_URL}parametros.html", html))
    return out


def personas(g):
    """{nombre: cargo} del presidente y los ministros de un bloque `gobierno`."""
    out = {m["nombre"]: m.get("cargo") for m in g.get("ministros") or [] if m.get("nombre")}
    p = g.get("presidente") or {}
    if p.get("nombre"):
        out[p["nombre"]] = p.get("cargo")
    return out


def entradas_gobierno(root):
    """Compara el bloque `gobierno` de copias consecutivas que lo tengan: una copia sin él no es un cambio."""
    copias = [(p.parent.name, leer(p).get("gobierno")) for p in sorted((root / "data").glob("????-??-??/politica.json"))]
    copias = [(f, g) for f, g in copias if g]
    out = []
    for (_, a), (fecha, b) in zip(copias, copias[1:]):
        antes, ahora = personas(a), personas(b)
        entran, salen = [n for n in ahora if n not in antes], [n for n in antes if n not in ahora]
        cargo = [n for n in ahora if n in antes and ahora[n] != antes[n]]
        if not (entran or salen or cargo):
            continue
        items = ([f"<li>Entra: {escape(n)} ({escape(ahora[n] or '')})</li>" for n in entran]
                 + [f"<li>Sale: {escape(n)} ({escape(antes[n] or '')})</li>" for n in salen]
                 + [f"<li>Cambia de cargo: {escape(n)} ({escape(antes[n] or '')} → {escape(ahora[n] or '')})</li>" for n in cargo])
        html = "<p>Cambios en el Gobierno entre dos copias diarias. No se valora.</p>" + lista(items, len(items))
        out.append(entrada("gobierno", fecha, None, f"Cambios en el Gobierno el {fecha_es(fecha)}: {len(items)}", f"{BASE_URL}legislatura/", html))
    return out


def entradas(root, hoy):
    """Todas las entradas de los últimos DIAS días, las más recientes primero."""
    copias = cargar_copias(root)
    base = leer(root / "data" / "legislatura" / "linea-base.json")
    est = leer(root / "data" / "legislatura" / "estacionales.json")
    todas = (entradas_novedades(copias, base, frozenset(i for i, e in est.items() if e["estacional"])) + entradas_records(copias, base)
             + entradas_titulares(root) + entradas_revisiones(copias, base)
             + entradas_boe(root) + entradas_parametros(root) + entradas_gobierno(root))
    desde = (hoy - datetime.timedelta(days=DIAS)).isoformat()
    return sorted((e for e in todas if desde <= e["fecha"] <= hoy.isoformat()), key=lambda e: (e["fecha"], e["id"]), reverse=True)


def render(es, hoy):
    actualizado = f"{es[0]['fecha'] if es else hoy.isoformat()}T00:00:00Z"
    items = "".join(
        f"<entry><id>{escape(e['id'])}</id><title>{escape(e['titulo'])}</title><updated>{e['fecha']}T00:00:00Z</updated>"
        f"<link href=\"{escape(e['enlace'])}\"/><content type=\"html\">{escape(e['html'])}</content></entry>\n" for e in es)
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"<id>{TAG}</id><title>Cuñadeitor</title><subtitle>Novedades, récords, titulares verificados y revisiones de los datos de ¿Cómo va España? (CC BY 4.0)</subtitle>\n"
            f'<updated>{actualizado}</updated><link rel="self" href="{BASE_URL}feed.xml"/><link rel="alternate" href="{BASE_URL}"/>'
            f"<author><name>Cuñadeitor</name></author>\n{items}</feed>\n")


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    es = entradas(root, hoy)
    out = root / "site" / "feed.xml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(es, hoy), encoding="utf-8")
    print(f"ok {hoy}: {len(es)} entradas en {out}")
    return es


if __name__ == "__main__":
    main()
