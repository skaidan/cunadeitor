#!/usr/bin/env python3
"""Un feed Atom por comunidad, provincia y municipio con página (sin red; solo con lo que hay en data/).

Cada feed está junto a su página, con el mismo nombre y extensión .xml (site/legislatura/territorios/ccaa-madrid.xml,
site/legislatura/municipios/muni-madrid-28079.xml). Una entrada por día y territorio con los indicadores cuyo periodo o valor ha cambiado
frente a su última aparición anterior para ese territorio (no solo frente a la copia de la víspera): uno que no había aparecido nunca no es
una novedad. Un cambio solo de puesto no cuenta. La valoración es frente a la línea base y sale de las mismas funciones que la página
(`balance_territorio` y `filas_municipio`).
Se leen los últimos DIAS días de copias más otros DIAS de margen para encontrar la aparición anterior; un indicador cuya aparición
anterior es aún más antigua se trata como nuevo (no sale).
Uso: python3 feed_territorios.py   (después de feed.py)
"""
import datetime
import pathlib
import re
from html import escape

import municipios as M
from feed import BASE_URL, DIAS, MAX_LISTA, TAG, etiqueta, lista, render
from legislatura import NIVELES_BALANCE, balance_territorio, leer, pagina_territorio

TRIMESTRES = {"primer": 1, "segundo": 2, "tercer": 3, "cuarto": 4}
MESES = {m: n for n, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
                                     "noviembre", "diciembre"], 1)}
RE_MES = re.compile(r"(\w+) de (\d{4})")
RE_TRIM = re.compile(r"(\w+) trimestre de (\d{4})")
TIPO = {"comunidades": "comunidad autónoma", "provincias": "provincia"}


def norm_periodo(p):
    """Periodo comparable: «noviembre de 2026» -> 2026-11 y «segundo trimestre de 2026» -> 2026-Q2; lo demás, tal cual. Así un cambio de
    formato no es un cambio de dato."""
    p = "" if p is None else str(p).strip()
    m = RE_TRIM.fullmatch(p)
    if m and m[1].lower() in TRIMESTRES:
        return f"{m[2]}-Q{TRIMESTRES[m[1].lower()]}"
    m = RE_MES.fullmatch(p)
    if m and m[1].lower() in MESES:
        return f"{m[2]}-{MESES[m[1].lower()]:02d}"
    return p


def clave(periodo, valor, texto):
    return (norm_periodo(periodo), valor if valor is not None else texto)


def dias_necesarios(root, hoy):
    """[(fecha, carpeta)] de los últimos DIAS días y otros DIAS de margen, hasta hoy."""
    desde = (hoy - datetime.timedelta(days=2 * DIAS)).isoformat()
    return sorted((p.name, p) for p in (root / "data").glob("????-??-??") if p.is_dir() and desde <= p.name <= hoy.isoformat())


def puesto_texto(p, de):
    return f"{p}.º de {de}" if p is not None and de else "sin puesto"


def con_periodo(texto, periodo):
    """«texto (periodo)»; los textos de los municipios ya llevan el periodo."""
    return texto if str(periodo) in texto else f"{texto} ({periodo})"


def fila_html(url, id_, nombre, antes, ahora, val, revisado, extra=""):
    """antes y ahora: (texto, periodo, puesto, de) con el texto ya sin escapar."""
    cambio = (f"{escape(antes[0])} → {escape(con_periodo(ahora[0], ahora[1]))}, revisado: mismo periodo, otro valor" if revisado
              else f"{escape(con_periodo(antes[0], antes[1]))} → {escape(con_periodo(ahora[0], ahora[1]))}")
    pa, pn = puesto_texto(antes[2], antes[3]), puesto_texto(ahora[2], ahora[3])
    pos = f"; puesto {escape(pa)} → {escape(pn)}" if pa != pn else f"; puesto {escape(pn)}, igual"
    if antes[2] is None and ahora[2] is None:
        pos = ""
    return (f'<li><a href="{escape(url)}#{escape(id_)}">{escape(nombre)}</a>: {cambio}{pos}{extra} '
            f"(frente a la línea base: {escape(etiqueta(val))})</li>")


def posicion(frase):
    """Lo que dice la frase de en_espana sin el número de municipios con dato, que varía solo."""
    return frase[:2] if isinstance(frase, list) else frase


def entrada_dia(pagina, nombre, fecha, filas):
    url = f"{BASE_URL}legislatura/{pagina}.html"
    html = ("<p>Indicadores cuyo periodo o valor ha cambiado desde la última vez que aparecieron en este territorio; la valoración es "
            "frente a la línea base y solo dice cómo se movió el indicador.</p>" + lista(filas, len(filas), MAX_LISTA))
    return {"id": f"{TAG}/territorio/{pagina.split('/')[-1]}/{fecha}", "titulo": f"{nombre}: {len(filas)} {'indicador' if len(filas) == 1 else 'indicadores'} con dato nuevo o revisado el {fecha}",
            "fecha": fecha, "enlace": url, "html": html}


def feeds_territorios(dias, desde, base, base_bal, estac, hoy_nombres):
    """{(nivel, nombre): [entradas]}. Una pasada por los días: cada fichero se lee una vez."""
    ultimo, out = {}, {}
    ids_base = set(base)
    for fecha, d in dias:
        bal = leer(d / "territorios-balance.json")
        for nivel in NIVELES_BALANCE:
            cambios = {}
            for i, bi in bal.items():
                t = (bi or {}).get(nivel)
                if not t or i not in ids_base:
                    continue
                for nombre, x in t["territorios"].items():
                    k = (nivel, nombre)
                    ahora = (clave(t["periodo"], x.get("valor"), x.get("texto")), x.get("texto"), t["periodo"], x.get("puesto"), t.get("de"))
                    prev = ultimo.setdefault(k, {}).get(i)
                    if prev and prev[0] != ahora[0] and fecha >= desde:
                        cambios.setdefault(nombre, []).append((i, prev, ahora))
                    ultimo[k][i] = ahora
            for nombre, cs in cambios.items():
                if nombre not in hoy_nombres[nivel]:
                    continue
                pagina = pagina_territorio(nivel, nombre)[:-5]
                por_id = {f["id"]: f for f in balance_territorio(nivel, nombre, [c[0] for c in cs], base, base_bal, bal, estac)}
                filas = [fila_html(f"{BASE_URL}legislatura/territorios/{pagina}.html", i, base[i]["nombre"], (p[1], p[2], p[3], p[4]),
                                   (a[1], a[2], a[3], a[4]), por_id[i]["val"], p[0][0] == a[0][0]) for i, p, a in cs if i in por_id]
                if filas:
                    out.setdefault((nivel, nombre), []).append(entrada_dia(f"territorios/{pagina}", nombre, fecha, filas))
    return out


def feeds_municipios(dias, desde, base, base_m, lista_m, estac):
    """{codigo_ine: [entradas]}."""
    pagina = {m["codigo_ine"]: m for m in lista_m if m["codigo_ine"] in base_m}
    ultimo, out = {}, {}
    for fecha, d in dias:
        hoy_m = leer(d / "municipios.json")
        for codigo, ficha in hoy_m.items():
            if codigo not in pagina:
                continue
            en_base = base_m[codigo]["datos"]
            cs = []
            for i, x in ficha["datos"].items():
                prev = ultimo.setdefault(codigo, {}).get(i)
                if prev and i in en_base and clave(prev[0], prev[1], prev[2]) != clave(x[0], x[1], x[2]) and fecha >= desde:
                    cs.append((i, prev, x))
                ultimo[codigo][i] = x
            if not cs:
                continue
            m = pagina[codigo]
            por_id = {f["id"]: f for f in M.filas_municipio(codigo, base_m, {codigo: ficha}, base, estac)}
            nombre_pagina = M.pagina(m)[:-5]
            filas = []
            for i, p, a in cs:
                if i not in por_id:
                    continue
                pa, aa = M.dato(p), M.dato(a)
                revisado = norm_periodo(pa["periodo"]) == norm_periodo(aa["periodo"])
                extra = ("" if posicion(p[3] if len(p) > 3 else None) == posicion(a[3] if len(a) > 3 else None)
                         else f"; en España: {escape(pa['en_espana'] or 'sin dato')} → {escape(aa['en_espana'] or 'sin dato')}")
                filas.append(fila_html(f"{BASE_URL}legislatura/municipios/{M.pagina(m)}", i, por_id[i]["nombre"],
                                       (pa["texto"], pa["periodo"], None, None), (aa["texto"], aa["periodo"], None, None),
                                       por_id[i]["val"], revisado, extra))
            if filas:
                out.setdefault(codigo, []).append(entrada_dia(f"municipios/{nombre_pagina}", m["nombre"], fecha, filas))
    return out


def feed_xml(pagina, carpeta, titulo, es, hoy, primera):
    """Atom de un territorio. Sin entradas, `updated` es la fecha de la primera recogida (no cambia cada día)."""
    es = sorted(es, key=lambda e: e["fecha"], reverse=True)
    return render(es, hoy, id_=f"{TAG}/territorio/{pagina}", titulo=f"Cuñadeitor: {titulo}",
                  subtitulo=f"Indicadores de {titulo} con dato nuevo, con su valoración frente a la línea base del 29-N (CC BY 4.0)",
                  propio=f"{BASE_URL}legislatura/{carpeta}/{pagina}.xml", alterno=f"{BASE_URL}legislatura/{carpeta}/{pagina}.html", vacio=primera)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    leg = root / "data" / "legislatura"
    base = leer(leg / "linea-base.json")
    base_bal = leer(leg / "territorios-balance-base.json")
    base_m = leer(leg / "municipios-base.json")
    lista_m = leer(leg / "municipios.json") or []
    est = leer(leg / "estacionales.json")
    estac = frozenset(i for i, e in est.items() if e["estacional"])
    dias = dias_necesarios(root, hoy)
    desde = (hoy - datetime.timedelta(days=DIAS)).isoformat()
    todos = sorted(p.name for p in (root / "data").glob("????-??-??") if p.is_dir() and p.name <= hoy.isoformat())
    primera = todos[0] if todos else hoy.isoformat()
    ultimo_bal = leer(dias[-1][1] / "territorios-balance.json") if dias else {}
    nombres = {nivel: {n for t in (base_bal, ultimo_bal) for d in t.values() for n in ((d or {}).get(nivel) or {}).get("territorios", {})}
               for nivel in NIVELES_BALANCE}
    et = feeds_territorios(dias, desde, base, base_bal, estac, nombres)
    em = feeds_municipios(dias, desde, base, base_m, lista_m, estac)
    n = entradas = 0
    for nivel in NIVELES_BALANCE:
        for nombre in sorted(nombres[nivel]):
            pagina = pagina_territorio(nivel, nombre)[:-5]
            es = et.get((nivel, nombre), [])
            escribir(root / "site" / "legislatura" / "territorios" / f"{pagina}.xml",
                     feed_xml(pagina, "territorios", f"{nombre} ({TIPO[nivel]})", es, hoy, primera))
            n, entradas = n + 1, entradas + len(es)
    for m in lista_m:
        if m["codigo_ine"] not in base_m:
            continue
        pagina = M.pagina(m)[:-5]
        es = em.get(m["codigo_ine"], [])
        escribir(root / "site" / "legislatura" / "municipios" / f"{pagina}.xml",
                 feed_xml(pagina, "municipios", f"{m['nombre']} (municipio)", es, hoy, primera))
        n, entradas = n + 1, entradas + len(es)
    print(f"ok {hoy}: {n} feeds, {entradas} entradas en site/legislatura/")
    return n, entradas


def escribir(ruta, texto):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
