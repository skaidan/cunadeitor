#!/usr/bin/env python3
"""Fuente Atom (site/feed.xml) con lo que ya hay en data/: no pide nada a la red.

Entradas, solo de los últimos 30 días:
  novedades   por día: indicadores cuyo dato cambió entre dos copias diarias, con su valoración frente a la línea base
  records     una por récord (contexto_historico) que no estaba en la copia anterior
  titulares   por día de verificación (`verificado_el` en data/titulares/verificados/; si falta, la fecha del titular)
  revisiones  por día: periodos ya publicados cuyo valor cambió entre copias (memoria.py)
  boe         por día: leyes, leyes orgánicas y reales decretos-ley estatales y nombramientos o ceses por real decreto (oficial.py)
  parametros  por día de copia con cambios frente a la copia anterior (la primera, frente a la base) (oficial.py)
  bolsillo    por día en que llega un mes nuevo de inflación por tipo de hogar: todos los hogares, antes → ahora (bolsillo.py)
  afondo      por tema y día con dato nuevo: la cifra principal antes → ahora (afondo.py)
  errata      una por errata, en su fecha de corrección: qué estaba mal y lo correcto (erratas.py)
  europeo por día de Pleno del Parlamento Europeo: cuántas votaciones finales (europeo.py);
  presidentes una cuando cambia la lista de presidentes o de mandatos (presidentes.py), no por cifras;
  contratos una por ventana de 12 meses guardada (contratos.py);
  presupuestos cuando cambia el ejercicio o la situación (aprobado o prorrogado) de los Presupuestos del Estado (presupuestos.py); los cambios de importe no generan entrada
  informes    por informe oficial publicado (Banco de España, BCE, OCDE, FMI, Comisión Europea, AIReF, CNMC), en el día en Madrid en que se vio por primera vez (informes.py)
  votaciones  por día de Pleno de la XVI: cuántas votaciones, cuántas aprobadas y cuántas ajustadas (votaciones.py)
  gobierno    por día: personas que entran, salen o cambian de cargo entre dos copias de `gobierno` (legislatura.py)
  semanal     una por semana ISO completa (lunes a domingo) con copias, con fecha del lunes siguiente; la página es semanal.py
Uso: python3 feed.py   (sin red; estado.py se ejecuta después)
"""
import datetime
import hashlib
import pathlib
from collections import Counter
from html import escape

from legislatura import cargar_copias, comunidad_de_pagina, leer, novedades, slug, valoracion
from memoria import revisiones
from erratas import cargar as cargar_erratas, cuando
from afondo import TEMAS, novedades as novedades_afondo
from bolsillo import copias_bolsillo, pct as pct_es, por_clave
from oficial import ESTATALES, cargar_boe, clasificar, copias_parametros, diferencias, enlace, fecha_es
from titulares import cargar_candidatos, ficheros
from votaciones import AJUSTADA, cargar_dias
import informes
import contratos
import europeo
import presidentes
import presupuestos

BASE_URL = "https://skaidan.github.io/cunadeitor/"
TAG = "tag:skaidan.github.io,2026:cunadeitor"
DIAS = 30
MAX_LISTA = 30  # filas por entrada


def url_indicador(id_, base):
    b = base.get(id_)
    return f"{BASE_URL}legislatura/{slug(b['seccion'])}.html#{id_}" if b else f"https://comovaespana.es/indicador/{id_}/"


def etiqueta(val):
    """Cómo se muestra una valoración en el feed y en la semana (la clave interna no cambia)."""
    return "mismo periodo que la línea base, cifra revisada" if val == "sin_dato_nuevo" else val.replace("_", " ")


def nombres_indicadores(root):
    """{id: nombre} con lo guardado en data/: indicadores.json (desde que se guarda), ultimos_datos, proximas_publicaciones y resumen_de_espana."""
    out = {}
    for d in sorted(p for p in (root / "data").glob("????-??-??") if p.is_dir()):
        for f in ("ultimos_datos", "proximas_publicaciones"):
            for pub in leer(d / f"{f}.json").get("publicaciones") or []:
                out.update({x["id"]: x["nombre"] for x in pub.get("indicadores") or [] if x.get("id") and x.get("nombre")})
        out.update({c["id"]: c["nombre"] for c in leer(d / "resumen_de_espana.json").get("cifras_principales") or [] if c.get("id") and c.get("nombre")})
        out.update({i: v["nombre"] for i, v in leer(d / "indicadores.json").items() if v.get("nombre")})
    return out


def nombre_de(i, base, nombres):
    """Línea base; si no la hay, lo guardado en data/; el id es el último recurso."""
    return base[i]["nombre"] if i in base else (nombres or {}).get(i, i)


def entrada(tipo, fecha, id_, titulo, enlace, html):
    return {"id": f"{TAG}/{tipo}/{fecha}" + (f"/{id_}" if id_ else ""), "titulo": titulo, "fecha": fecha,
            "enlace": enlace, "html": html}


def lista(items, total, tope=MAX_LISTA):
    """tope=None: sin recorte (las páginas lo muestran todo; el feed recorta a MAX_LISTA)."""
    if tope is None:
        tope = len(items)
    mas = f"<p>Se muestran {tope} de {total}.</p>" if total > tope else ""
    return f"<ul>{''.join(items[:tope])}</ul>{mas}"


def items_novedades(nov, base, estac, nombres=None):
    """([<li>], [valoración frente a la línea base]) de una lista de `novedades`."""
    items, vals = [], []
    for i, antes, ahora in nov:
        val = valoracion(base[i], ahora, i in estac)[0] if i in base else "sin_valorar"
        nombre = nombre_de(i, base, nombres)
        vals.append(val)
        items.append(f'<li><a href="{escape(url_indicador(i, base))}">{escape(nombre)}</a>: {escape(antes["texto"])} → '
                     f'{escape(ahora["texto"])} (frente a la línea base: {escape(etiqueta(val))})</li>')
    return items, vals


def novedades_por_copia(copias):
    """[(fecha, novedades)]: cada copia frente a la última aparición anterior de cada indicador (uno que falta un día no pierde su cambio)."""
    ultimo, out = {}, []
    for fecha, b in copias:
        if ultimo:
            out.append((fecha, novedades(ultimo, b)))
        ultimo.update(b)
    return out


def entradas_novedades(copias, base, estac=frozenset(), tope=MAX_LISTA, nombres=None):
    out = []
    for fecha, nov in novedades_por_copia(copias):
        if not nov:
            continue
        items, _ = items_novedades(nov, base, estac, nombres)
        html = ("<p>Indicadores cuyo dato ha cambiado desde la copia anterior; la valoración es frente a la línea base del 29-N "
                "y solo dice cómo se movió el indicador.</p>" + lista(items, len(items), tope))
        out.append(entrada("novedades", fecha, None, f"Novedades del {fecha}: {len(nov)} indicadores con dato nuevo",
                           f"{BASE_URL}legislatura/", html))
    return out


def entradas_records(copias, base, nombres=None):
    """Récords que no estaban en la última aparición anterior del indicador. Sin aparición anterior (indicador recién entrado) o con
    una anterior de una copia en la que nadie guardaba récords no se sabe si es nuevo, y no sale."""
    out, visto = [], {}  # visto: id -> (texto del récord o None, ¿esa copia guardaba récords?)
    for n, (fecha, b) in enumerate(copias):
        con = any(d.get("contexto_historico") for d in b.values())
        for i, d in b.items():
            ch = d.get("contexto_historico")
            prev = visto.get(i)
            if n and ch and prev and prev[1] and prev[0] != ch.get("texto"):
                nombre = nombre_de(i, base, nombres)
                html = (f'<p><a href="{escape(url_indicador(i, base))}">{escape(nombre)}</a>: {escape(d["texto"])}.</p>'
                        f'<p>{escape(ch.get("texto", ""))}</p>')
                out.append(entrada("record", fecha, i, f"{nombre}: {ch.get('corto') or ch.get('texto', '')}", url_indicador(i, base), html))
            visto[i] = ((ch or {}).get("texto"), con)
    return out


def entradas_titulares(root, tope=MAX_LISTA):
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
                "cada veredicto es sobre una cifra, no sobre el medio.</p>" + lista(items, len(items), tope))
        out.append(entrada("titulares", fecha, None, f"Titulares verificados el {fecha}: {len(vs)}", f"{BASE_URL}titulares/", html))
    return out


def entradas_revisiones(copias, base, tope=MAX_LISTA, nombres=None):
    por_dia = {}
    for r in revisiones(copias):
        por_dia.setdefault(r["visto"], []).append(r)
    out = []
    for fecha, rs in por_dia.items():
        items = [f'<li>{escape(nombre_de(r["id"], base, nombres))} ({escape(r["periodo"])}): '
                 f'{escape(str(r["antes"]))} → {escape(str(r["ahora"]))}</li>' for r in rs]
        html = "<p>Periodos ya publicados cuyo valor ha cambiado desde la copia anterior. No se valora.</p>" + lista(items, len(items), tope)
        out.append(entrada("revisiones", fecha, None, f"Revisiones de datos del {fecha}: {len(rs)} periodos", f"{BASE_URL}memoria/revisiones.html", html))
    return out


def entradas_boe(root, tope=MAX_LISTA):
    out = []
    for fecha, d in cargar_boe(root):
        leyes = [x for x in d.get("seccion_i", []) if clasificar(x["titulo"], x["departamento"])[0] in ESTATALES and not clasificar(x["titulo"], x["departamento"])[1]]
        nombr = d.get("nombramientos", [])
        if not leyes and not nombr:
            continue
        items = [f"<li>{enlace(x['enlace'], x['titulo'] or x['identificador'] or '')} ({escape(x['departamento'] or '')})</li>" for x in leyes + nombr]
        html = ("<p>Del BOE de ese día: leyes, leyes orgánicas y reales decretos-ley estatales, y nombramientos y ceses por real decreto. "
                "No se valora.</p>" + lista(items, len(items), tope))
        out.append(entrada("boe", fecha, None, f"BOE del {fecha_es(fecha)}: {len(leyes)} normas y {len(nombr)} nombramientos o ceses por real decreto",
                           f"{BASE_URL}boe.html", html))
    return out


def entradas_parametros(root, tope=MAX_LISTA):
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
        html = "<p>Parámetros oficiales cuyo valor, texto o norma ha cambiado desde la copia anterior. No se valora.</p>" + lista(items, len(items), tope)
        out.append(entrada("parametros", fecha, None, f"Parámetros oficiales del {fecha_es(fecha)}: {len(dif)} cambios", f"{BASE_URL}parametros.html", html))
    return out


def entradas_bolsillo(root, tope=MAX_LISTA):
    """Una entrada cuando el periodo de la inflación por hogar cambia frente a la copia anterior (la primera, frente a la base)."""
    previo, out = leer(root / "data" / "legislatura" / "bolsillo-base.json").get("hogares"), []
    for fecha, datos in copias_bolsillo(root):
        h = datos.get("hogares")
        if not h:
            continue
        if previo and previo["periodo"] != h["periodo"]:
            antes = por_clave(previo)
            items = [f"<li>{escape(nombre)}: {escape(pct_es(antes[c][1])) if c in antes else 'no estaba'} → {escape(pct_es(valor))}</li>"
                     for c, (nombre, valor) in por_clave(h).items()]
            html = (f"<p>Inflación por tipo de hogar (cálculo propio de ¿Cómo va España?, no una estadística oficial), de {escape(previo['periodo'])} "
                    f"a {escape(h['periodo'])}, con el IPC oficial al lado. No se valora.</p>" + lista(items, len(items), tope))
            out.append(entrada("bolsillo", fecha, None, f"Inflación por tipo de hogar de {h['periodo']}", f"{BASE_URL}bolsillo.html", html))
        previo = h
    return out


def entradas_afondo(root, tope=MAX_LISTA):
    """Una entrada por tema y día de copia en que cambia su cifra principal (o, en zonas tensionadas, entran o salen municipios)."""
    out = []
    for t in TEMAS:
        for fecha, _, _, frases in novedades_afondo(root, t["tema"]):
            html = ("<p>Dato nuevo de «A fondo». No se valora.</p>" + lista([f"<li>{escape(f)}</li>" for f in frases], len(frases), tope))
            out.append(entrada("afondo", fecha, t["tema"], f"A fondo: {t['titulo']}", f"{BASE_URL}fondo/{t['slug']}.html", html))
    return out


def entradas_votaciones(root, tope=MAX_LISTA):
    """Una entrada por día de Pleno de la XVI guardado en data/votaciones/."""
    out = []
    for fecha, vs in cargar_dias(root):
        if not vs:
            continue
        aprobadas = sum(v["resultado"] == "aprobada" for v in vs)
        ajustadas = sum(abs(v["diferencia_entre_si_y_no"]) <= AJUSTADA for v in vs)
        items = [f"<li>{escape(v.get('asunto') or v['id'])}: {escape(v['resultado'])}</li>" for v in vs]
        html = (f"<p>Votaciones del Pleno del Congreso, con el recuento por grupo en la página. Ajustada: diferencia de {AJUSTADA} votos o menos entre síes y noes. No se valora.</p>"
                + lista(items, len(items), tope))
        out.append(entrada("votaciones", fecha, None, f"Votaciones del Pleno del {fecha_es(fecha)}: {len(vs)}, aprobadas {aprobadas}, ajustadas {ajustadas}",
                           f"{BASE_URL}votaciones.html", html))
    return out


def entradas_presupuestos(root):
    """Una entrada por copia de data/presupuestos/ en la que cambian el ejercicio o la situación; los cambios de importe no."""
    out = []
    for dia, d in presupuestos.cambios_de_ejercicio(root):
        html = (f"<p>Presupuestos Generales del Estado: ejercicio {d['ano']}, {escape(d['situacion'])}</p>"
                f"<ul><li>Total sin la Seguridad Social: {escape(d['total_sin_seguridad_social_texto'])}</li></ul><p>No se valora.</p>")
        out.append(entrada("presupuestos", dia, None, f"Presupuestos: {d['situacion']}", f"{BASE_URL}presupuestos.html", html))
    return out


def entradas_contratos(root):
    """Una entrada por ventana de 12 meses guardada en data/contratos/, con la fecha en que se guardó."""
    out = []
    for dia, mes, f in contratos.ventanas(root):
        d = f["doce_meses"]["adjudicado"]
        periodo = f["doce_meses"]["periodo"]
        n = f"{d['adjudicaciones']:,}".replace(",", ".")
        html = (f"<p>Contratación pública de la ventana móvil de 12 meses, sin IVA. No se valora.</p>"
                f"<ul><li>{escape(periodo)}: {n} adjudicaciones por {escape(d['importe_texto'])}</li></ul>")
        out.append(entrada("contratos", dia, mes, f"Contratación pública, {periodo}: {n} adjudicaciones por {d['importe_texto']}", f"{BASE_URL}contratos.html", html))
    return out


def entradas_presidentes(root):
    """Una entrada por copia de data/presidentes/ en la que cambia la lista de presidentes o de mandatos; los cambios de cifras no."""
    out = []
    for dia, d in presidentes.cambios_de_lista(root):
        items = [f"<li>{escape(p['presidente'])} ({escape(p['partido'])}): {escape(p['mandato'])}</li>" for p in d["presidentes"]]
        html = "<p>Cambia la lista de presidentes o de mandatos de la comparativa. No se valora.</p>" + lista(items, len(items))
        out.append(entrada("presidentes", dia, None, f"Presidentes: cambia la lista de mandatos ({d['presidentes'][-1]['presidente']})", f"{BASE_URL}presidentes.html", html))
    return out


def entradas_europeo(root, tope=MAX_LISTA):
    """Una entrada por día de Pleno guardado en data/europeo/votaciones/ (el feed solo recoge los de los últimos DIAS días, así la primera recogida masiva no lo inunda)."""
    out = []
    for fecha, vs in europeo.cargar_dias(root):
        if not vs:
            continue
        items = [f"<li>{escape(v['asunto'])}: {escape(v['resultado'])}</li>" for v in vs]
        html = ("<p>Votaciones finales del Pleno del Parlamento Europeo, con el voto de cada partido español en la página. No se valora.</p>" + lista(items, len(items), tope))
        out.append(entrada("europeo", fecha, None, f"Parlamento Europeo, {europeo.fecha_es(fecha)}: {len(vs)} votaciones finales", f"{BASE_URL}europeo.html", html))
    return out


def entradas_informes(root):
    """Una entrada por informe del acumulado data/informes/publicados.json, con id estable a partir de su enlace y enlazando solo el informe oficial."""
    out = []
    for enlace, d in informes.cargar_publicados(root):
        html = (f"<p>Informe publicado por un organismo oficial. Solo se enlaza el informe original. No se valora.</p>"
                f"<ul><li>{escape(d['organismo'])}: <a href=\"{escape(enlace)}\">{escape(d['informe'])}</a></li></ul>")
        out.append(entrada("informes", informes.fecha_madrid(d["visto"]), hashlib.sha1(enlace.encode()).hexdigest()[:12], f"{d['organismo']}: {d['informe']}", enlace, html))
    return out


def personas(g):
    """{nombre: cargo} del presidente y los ministros de un bloque `gobierno`."""
    out = {m["nombre"]: m.get("cargo") for m in g.get("ministros") or [] if m.get("nombre")}
    p = g.get("presidente") or {}
    if p.get("nombre"):
        out[p["nombre"]] = p.get("cargo")
    return out


def entradas_erratas(root):
    """Una entrada por errata, en su fecha de corrección (data/erratas.json)."""
    out = []
    for e in cargar_erratas(root):
        html = (f"<p>Corrección de un error que se llegó a publicar (publicado {cuando(e)}).</p><ul><li><strong>Qué estaba mal.</strong> {escape(e['que'])} "
                f"<strong>Lo correcto.</strong> {escape(e['correcto'])} <strong>Cómo se corrigió.</strong> {escape(e['como'])}</li></ul>")
        out.append(entrada("errata", e["corregido"], e["id"], f"Errata: {e['titulo']}", f"{BASE_URL}erratas.html#{e['id']}", html))
    return out


def entradas_autonomicos(root, tope=MAX_LISTA):
    """Cambios de presidente o de partido en una comunidad entre copias consecutivas que tengan el bloque `comunidades`: una copia sin él no es un cambio."""
    copias = [(p.parent.name, (leer(p).get("comunidades") or {}).get("gobiernos")) for p in sorted((root / "data").glob("????-??-??/politica.json"))]
    copias = [(f, {(comunidad_de_pagina(g["comunidad"]) or g["comunidad"]): g for g in gs}) for f, gs in copias if gs]  # por nuestro nombre: la fuente puede cambiar el suyo
    out = []
    for (_, a), (fecha, b) in zip(copias, copias[1:]):
        items = [f"<li>{escape(c)}: {escape(a[c]['presidente'])} ({escape(a[c]['partido'])}) → {escape(g['presidente'])} ({escape(g['partido'])})</li>"
                 for c, g in b.items() if c in a and (a[c]["presidente"], a[c]["partido"]) != (g["presidente"], g["partido"])]
        if not items:
            continue
        html = "<p>Cambios de presidente o de partido en gobiernos autonómicos entre dos copias diarias. No se valora.</p>" + lista(items, len(items), tope)
        out.append(entrada("gobierno", fecha, "autonomicos", f"Gobiernos autonómicos el {fecha_es(fecha)}: {len(items)} cambios", f"{BASE_URL}legislatura/territorios/", html))
    return out


def entradas_gobierno(root, tope=MAX_LISTA):
    """Cambios en el Gobierno de España y, aparte, en los gobiernos autonómicos."""
    return entradas_ministros(root, tope) + entradas_autonomicos(root, tope)


def entradas_ministros(root, tope=MAX_LISTA):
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
        html = "<p>Cambios en el Gobierno entre dos copias diarias. No se valora.</p>" + lista(items, len(items), tope)
        out.append(entrada("gobierno", fecha, None, f"Cambios en el Gobierno el {fecha_es(fecha)}: {len(items)}", f"{BASE_URL}legislatura/", html))
    return out


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
SECCIONES = [("novedades", "Datos nuevos: cambio neto de la semana (la valoración es frente a la línea base del 29-N)"),
             ("records", "Récords"), ("revisiones", "Revisiones de datos"), ("titulares", "Titulares verificados"),
             ("boe", "BOE"), ("parametros", "Parámetros oficiales"), ("bolsillo", "El bolsillo"), ("afondo", "A fondo"), ("votaciones", "Votaciones del Pleno"), ("informes", "Informes de organismos"), ("presupuestos", "Presupuestos"), ("contratos", "Contratos"), ("europeo", "Parlamento Europeo"), ("gobierno", "Gobierno"), ("erratas", "Correcciones")]


def clave_semana(lunes):
    iso = lunes.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def semanas(root, hoy):
    """Lunes de las semanas ISO completas (su domingo es anterior a hoy) con alguna copia diaria en data/AAAA-MM-DD/."""
    lunes = set()
    for p in (root / "data").glob("????-??-??"):
        try:
            d = datetime.date.fromisoformat(p.name)
        except ValueError:
            continue
        if p.is_dir():
            lunes.add(d - datetime.timedelta(days=d.isoweekday() - 1))
    return sorted(l for l in lunes if l + datetime.timedelta(days=6) < hoy)


def rango_semana(lunes):
    """«del 7 al 13 de diciembre de 2026»; contempla cambios de mes y de año."""
    d = lunes + datetime.timedelta(days=6)
    if lunes.year != d.year:
        return f"del {lunes.day} de {MESES[lunes.month - 1]} de {lunes.year} al {d.day} de {MESES[d.month - 1]} de {d.year}"
    if lunes.month != d.month:
        return f"del {lunes.day} de {MESES[lunes.month - 1]} al {d.day} de {MESES[d.month - 1]} de {d.year}"
    return f"del {lunes.day} al {d.day} de {MESES[d.month - 1]} de {d.year}"


def contexto(root, tope=None):
    """Lo común a todas las semanas: copias, base y las entradas diarias (sin recorte por defecto)."""
    copias = cargar_copias(root)
    base = leer(root / "data" / "legislatura" / "linea-base.json")
    est = leer(root / "data" / "legislatura" / "estacionales.json")
    nombres = nombres_indicadores(root)
    return {"copias": copias, "base": base, "nombres": nombres, "estac": frozenset(i for i, e in est.items() if e["estacional"]),
            "records": entradas_records(copias, base, nombres), "titulares": entradas_titulares(root, tope),
            "revisiones": entradas_revisiones(copias, base, tope, nombres), "boe": entradas_boe(root, tope),
            "parametros": entradas_parametros(root, tope), "bolsillo": entradas_bolsillo(root, tope), "afondo": entradas_afondo(root, tope), "votaciones": entradas_votaciones(root, tope), "informes": entradas_informes(root), "presupuestos": entradas_presupuestos(root), "contratos": entradas_contratos(root), "europeo": entradas_europeo(root, tope), "gobierno": entradas_gobierno(root, tope), "erratas": entradas_erratas(root), "tope": tope}


def contenido_semana(root, lunes, ctx=None):
    """Secciones de la semana lunes-domingo: {clave, lunes, domingo, desde, comparacion, secciones: [{clave, titulo, n, partes}]}.
    partes: [(subtítulo o None, html)]. Datos nuevos es el cambio neto (última copia anterior al lunes, o la primera de la semana
    si no hay, frente a la última de la semana); lo demás, lo de los días de la semana (de cada récord, solo el último)."""
    ctx = ctx or contexto(root)
    ini, fin = lunes.isoformat(), (lunes + datetime.timedelta(days=6)).isoformat()
    copias = ctx["copias"]
    en_semana = [c for c in copias if ini <= c[0] <= fin]
    previas = [c for c in copias if c[0] < ini]
    comparacion, nov = None, []
    if en_semana:
        # por indicador: última aparición anterior al lunes y, si no la hay, la primera de la semana; frente a su última de la semana
        ref, final = {}, {}
        for _, d in previas:
            ref.update(d)
        for _, d in en_semana:
            for i, v in d.items():
                ref.setdefault(i, v)
            final.update(d)
        comparacion = ((previas or en_semana)[-1 if previas else 0][0], en_semana[-1][0])
        nov = novedades(ref, final)
    items, vals = items_novedades(nov, ctx["base"], ctx["estac"], ctx["nombres"])
    recuento = ", ".join(f"{n} {escape(etiqueta(v))}" for v, n in sorted(Counter(vals).items()))
    html_nov = ("<p>Indicadores cuyo periodo o valor es distinto entre la última copia de la semana y la de referencia; si cambió dos veces "
                "sale una y si volvió a su valor no sale.</p>")
    if nov:
        html_nov += (f"<p>Valoración frente a la línea base del 29-N (no frente a la semana anterior): {recuento}. "
                     "Solo dice cómo se movió el indicador desde entonces, no por qué.</p>" + lista(items, len(items), ctx["tope"]))
    secciones = {"novedades": {"n": len(nov), "partes": [(None, html_nov)]}}
    records = {}
    for e in sorted((e for e in ctx["records"] if ini <= e["fecha"] <= fin), key=lambda e: e["fecha"]):
        records[e["id"].rsplit("/", 1)[-1]] = e  # el último de cada indicador
    secciones["records"] = {"n": len(records), "partes": [(e["titulo"], e["html"]) for e in records.values()]}
    for k in ("revisiones", "titulares", "boe", "parametros", "bolsillo", "afondo", "votaciones", "informes", "presupuestos", "contratos", "europeo", "gobierno", "erratas"):
        es = sorted((e for e in ctx[k] if ini <= e["fecha"] <= fin), key=lambda e: e["fecha"])
        secciones[k] = {"n": sum(e["html"].count("<li>") for e in es), "partes": [(e["titulo"], e["html"]) for e in es]}
    return {"clave": clave_semana(lunes), "lunes": lunes, "domingo": lunes + datetime.timedelta(days=6), "comparacion": comparacion,
            "desde": None if previas or not en_semana else en_semana[0][0],
            "secciones": [{"clave": k, "titulo": t, **secciones[k]} for k, t in SECCIONES]}


def entradas_semanales(root, hoy):
    """Una entrada por semana completa, con fecha del lunes siguiente y el recuento por sección."""
    lunes = semanas(root, hoy)
    if not lunes:
        return []
    ctx = contexto(root)
    out = []
    for l in lunes:
        c = contenido_semana(root, l, ctx)
        enlace = f"{BASE_URL}semanal/{c['clave']}.html"
        items = "".join(f"<li>{escape(s['titulo'].split(':')[0].split(' (')[0])}: {s['n']}</li>" for s in c["secciones"])
        html = (f"<p>Resumen de la semana {rango_semana(l)}: lo que cambió en los datos, no por qué.</p><ul>{items}</ul>"
                f'<p><a href="{escape(enlace)}">Ver el resumen completo</a></p>')
        out.append({"id": f"{TAG}/semanal/{c['clave']}", "titulo": f"Resumen de la semana {rango_semana(l)}",
                    "fecha": (l + datetime.timedelta(days=7)).isoformat(), "enlace": enlace, "html": html})
    return out


def entradas(root, hoy):
    """Todas las entradas de los últimos DIAS días, las más recientes primero."""
    copias = cargar_copias(root)
    base = leer(root / "data" / "legislatura" / "linea-base.json")
    est = leer(root / "data" / "legislatura" / "estacionales.json")
    nombres = nombres_indicadores(root)
    todas = (entradas_novedades(copias, base, frozenset(i for i, e in est.items() if e["estacional"]), nombres=nombres)
             + entradas_records(copias, base, nombres) + entradas_titulares(root) + entradas_revisiones(copias, base, nombres=nombres)
             + entradas_boe(root) + entradas_parametros(root) + entradas_bolsillo(root) + entradas_afondo(root) + entradas_votaciones(root) + entradas_informes(root) + entradas_presupuestos(root) + entradas_contratos(root) + entradas_presidentes(root) + entradas_europeo(root) + entradas_gobierno(root) + entradas_erratas(root) + entradas_semanales(root, hoy))
    desde = (hoy - datetime.timedelta(days=DIAS)).isoformat()
    return sorted((e for e in todas if desde <= e["fecha"] <= hoy.isoformat()), key=lambda e: (e["fecha"], e["id"]), reverse=True)


def render(es, hoy, id_=TAG, titulo="Cuñadeitor",
           subtitulo="Novedades, récords, titulares verificados, revisiones de los datos y resumen semanal de ¿Cómo va España? (CC BY 4.0)",
           propio=f"{BASE_URL}feed.xml", alterno=BASE_URL, vacio=None):
    """Atom 1.0. Por defecto, el feed principal; vacio: fecha de `updated` si no hay entradas (por defecto, hoy)."""
    actualizado = f"{es[0]['fecha'] if es else vacio or hoy.isoformat()}T00:00:00Z"
    items = "".join(
        f"<entry><id>{escape(e['id'])}</id><title>{escape(e['titulo'])}</title><updated>{e['fecha']}T00:00:00Z</updated>"
        f"<link href=\"{escape(e['enlace'])}\"/><content type=\"html\">{escape(e['html'])}</content></entry>\n" for e in es)
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"<id>{escape(id_)}</id><title>{escape(titulo)}</title><subtitle>{escape(subtitulo)}</subtitle>\n"
            f'<updated>{actualizado}</updated><link rel="self" href="{escape(propio)}"/><link rel="alternate" href="{escape(alterno)}"/>'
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
