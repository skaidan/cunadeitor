#!/usr/bin/env python3
"""Votaciones del Pleno del Congreso por grupo (site/votaciones.html), a partir de `buscar_votaciones` y `congreso_de_los_diputados`. Solo recuentos.

  Cierre de la XV: el resumen de la fuente (`votaciones_del_pleno`) más nuestros recuentos con filtros (derrotas y ajustadas por grupo), fijado una vez
                   en data/legislatura/votaciones-xv.json. Si algo falla o la respuesta no es de la XV, no se fija nada y se reintenta al día siguiente.
  XVI (desde el 29-N): un fichero por día de Pleno en data/votaciones/AAAA-MM-DD.json, incremental (pide desde el último día guardado y solo reescribe
                   lo que cambia). Mientras la XVI no tenga votaciones, no se guarda nada y la página lo dice.
Un fallo se anota en data/estado.json (script «votaciones») y no pone el job en rojo. Uso: python3 votaciones.py
"""
import datetime
import pathlib
import re
from html import escape

import pagina
from cunadeitor import call_tool
from legislatura import BASE_DIA, anotar, fijar, guardar, leer, motivo

AJUSTADA = 5  # votación ajustada: la diferencia entre síes y noes es de 5 votos o menos
SIN_DERROTAS = ("MIXTO",)  # el Grupo Mixto reúne a partidos distintos: no se cuentan sus derrotas ni su % del lado del resultado
MAX_PETICION = 50  # votaciones por petición
MAX_ULTIMAS = 20  # votaciones que muestra la página
CLAVES = ("id", "fecha", "tipo", "asunto", "parte", "resultado", "votos", "diferencia_entre_si_y_no", "voto_de_cada_grupo", "expediente", "documento_oficial")
VOTOS = {"sí": "si", "no": "no", "abstención": "abstencion", "dividido": "dividido"}  # lo demás («no votó», «sin datos»…) es «otros»
RE_PERIODO = re.compile(r"(\d{4}-\d{2}-\d{2}) a (\d{4}-\d{2}-\d{2})")
RE_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}")
PAGINA = "votaciones.html"
RUTA_XV = ("data", "legislatura", "votaciones-xv.json")


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def entero(x):
    return isinstance(x, int) and not isinstance(x, bool)


def pedir(args, legislatura):
    """buscar_votaciones; lanza si la respuesta no es de la legislatura esperada o no trae el recuento."""
    r = call_tool("buscar_votaciones", args)
    exigir(isinstance(r, dict) and r.get("legislatura") == legislatura, f"la respuesta es de la legislatura {r.get('legislatura') if isinstance(r, dict) else '?'}, no de la {legislatura}")
    exigir(entero(r.get("encontradas")) and isinstance(r.get("votaciones", []), list), "falta el recuento de votaciones")
    return r


# --- cierre de la XV ---------------------------------------------------------------------------------------------------

CLAVES_RESUMEN = ("total", "aprobadas", "rechazadas", "periodo", "coincidencia_entre_grupos_pct")
CLAVES_GRUPO = ("grupo", "nombre", "escanos", "votaciones", "si", "no", "abstencion", "voto_dividido")


def validar_resumen(v):
    """Las claves que usan la página y el buscador; lanza si falta alguna o no tiene la forma esperada."""
    faltan = [k for k in CLAVES_RESUMEN if v.get(k) is None]
    exigir(not faltan, "al resumen le faltan: " + ", ".join(faltan))
    exigir(isinstance(v["coincidencia_entre_grupos_pct"], dict), "coincidencia_entre_grupos_pct no es un diccionario")
    for k in ("total", "aprobadas", "rechazadas"):
        exigir(entero(v[k]), f"«{k}» no es un entero")
    for g in v["grupos"]:
        exigir(isinstance(g, dict), "un grupo del resumen no es un diccionario")
        faltan = [k for k in CLAVES_GRUPO if g.get(k) is None]
        exigir(not faltan, f"al grupo {g.get('grupo', '?')} le faltan: " + ", ".join(faltan))
        exigir(all(entero(g[k]) for k in ("votaciones", "si", "no", "abstencion", "voto_dividido")), f"los recuentos del grupo {g['grupo']} no son enteros")


def cierre_xv():
    """El resumen de la fuente tal cual y, por grupo (menos el Mixto), las derrotas con las dos cifras por separado, también entre las ajustadas."""
    c = call_tool("congreso_de_los_diputados", {})
    v = c.get("votaciones_del_pleno") if isinstance(c, dict) else None
    exigir(isinstance(v, dict) and v.get("legislatura") == "XV", "votaciones_del_pleno no es de la XV")
    m = RE_PERIODO.fullmatch(str(v.get("periodo")))
    exigir(m and isinstance(v.get("grupos"), list) and v["grupos"], "falta el periodo o los grupos del resumen")
    validar_resumen(v)
    desde, hasta = m.groups()
    textos = {}

    def contar(tope, **filtros):
        r = pedir({"desde": desde, "hasta": hasta, "limite": 1, **filtros}, "XV")
        textos.update({k: r.get(k) for k in ("fuente", "licencia", "datos_oficiales", "como_citar") if r.get(k)})
        exigir(0 <= r["encontradas"] <= tope, f"el recuento {filtros} ({r['encontradas']}) no está entre 0 y {tope}")
        return r["encontradas"]
    grupos = {}
    for g in v["grupos"]:
        gid = g["grupo"]
        if gid in SIN_DERROTAS:
            continue
        grupos[gid] = {}
        for clave, extra in (("derrotas", {}), ("derrotas_ajustadas", {"ajustadas": True})):
            sr = contar(g["si"], grupo=gid, voto="si", resultado="rechazada", **extra)
            na = contar(g["no"], grupo=gid, voto="no", resultado="aprobada", **extra)
            grupos[gid][clave] = {"si_rechazada": sr, "no_aprobada": na, "total": sr + na}
    return {"periodo": v["periodo"], "votaciones_del_pleno": v, "grupos": grupos, "ajustadas": contar(v["total"], ajustadas=True), "textos": textos}


# --- XVI ---------------------------------------------------------------------------------------------------------------

def votacion(v):
    """La votación con las claves que guardamos; lanza si no es de la XVI o le falta algo."""
    exigir(isinstance(v, dict) and isinstance(v.get("id"), str), "una votación sin id")
    exigir(v.get("legislatura", "XVI") == "XVI", f"la votación {v['id']} es de la legislatura {v.get('legislatura')}")
    exigir(isinstance(v.get("fecha"), str) and RE_FECHA.fullmatch(v["fecha"]), f"la votación {v['id']} no trae fecha")
    exigir(v.get("resultado") in ("aprobada", "rechazada"), f"la votación {v['id']} no trae resultado")
    exigir(entero(v.get("diferencia_entre_si_y_no")), f"la votación {v['id']} no trae la diferencia entre síes y noes")
    exigir(isinstance(v.get("voto_de_cada_grupo"), dict) and v["voto_de_cada_grupo"], f"la votación {v['id']} no trae el voto de cada grupo")
    return {k: v[k] for k in CLAVES if k in v}


def dias_guardados(root):
    return sorted(p.stem for p in (root / "data" / "votaciones").glob("????-??-??.json"))


def cargar_dias(root):
    """[(fecha, [votaciones])] por orden de fecha."""
    return [(d, leer(root / "data" / "votaciones" / f"{d}.json")) for d in dias_guardados(root)]


def por_dia(lista):
    out = {}
    for v in lista:
        out.setdefault(v["fecha"], []).append(votacion(v))
    return out


def recoger_xvi(root, hoy, fallos):
    """Guarda los días de Pleno de la XVI que faltan o han cambiado. Devuelve los días escritos."""
    guardados = dias_guardados(root)
    desde = guardados[-1] if guardados else BASE_DIA
    try:
        r = call_tool("buscar_votaciones", {"desde": desde, "limite": MAX_PETICION})
        exigir(r.get("legislatura"), "respuesta sin legislatura")
        if r.get("legislatura") != "XVI" or not r.get("votaciones"):
            return []  # la XVI aún no tiene votaciones: no es un fallo
        exigir(entero(r.get("encontradas")), "falta el recuento de votaciones")
        if r["encontradas"] > len(r["votaciones"]):  # recortado: día a día
            dias = {}
            dia = datetime.date.fromisoformat(desde)
            while dia <= hoy:
                d = dia.isoformat()
                dia += datetime.timedelta(days=1)
                try:
                    rd = call_tool("buscar_votaciones", {"desde": d, "hasta": d, "limite": MAX_PETICION})
                    exigir(rd.get("legislatura"), "respuesta sin legislatura")
                    if rd.get("legislatura") != "XVI" or not rd.get("votaciones"):
                        continue
                    if rd["encontradas"] > len(rd["votaciones"]):
                        fallos[d] = f"{rd['encontradas']} votaciones no caben en una petición (máximo {MAX_PETICION}): no se guarda el día"
                        continue
                    dias.update(por_dia(rd["votaciones"]))
                except Exception as e:
                    fallos[d] = motivo(e)
        else:
            dias = por_dia(r["votaciones"])
    except Exception as e:
        fallos["pedido"] = motivo(e)
        return []
    escritos = []
    for d, lista in sorted(dias.items()):
        path = root / "data" / "votaciones" / f"{d}.json"
        if leer(path) != lista:
            guardar(path, lista)
            escritos.append(d)
    return escritos


# --- balance -----------------------------------------------------------------------------------------------------------

def voto(x):
    return VOTOS.get(x, "otros")


def balance(votaciones):
    """Recuentos por grupo de una lista de votaciones, sin valorar nada:
    sí, no, abstención, dividido y otros; % del lado del resultado (solo sí/no); derrotas (sí y rechazada, no y aprobada); ajustadas (diferencia ≤ AJUSTADA)
    en las que el grupo votó sí o no y cuántas de ellas perdió; y la coincidencia entre grupos (% de votaciones en que dos grupos votaron lo mismo,
    solo si ambos votaron sí, no o abstención)."""
    orden = []
    for v in votaciones:
        orden += [g for g in v["voto_de_cada_grupo"] if g not in orden]
    grupos = {g: {"votaciones": 0, "si": 0, "no": 0, "abstencion": 0, "dividido": 0, "otros": 0, "del_lado": 0, "si_rechazada": 0, "no_aprobada": 0,
                  "ajustadas": 0, "ajustadas_perdidas": 0} for g in orden}
    ajustadas = 0
    for v in votaciones:
        ajustada = abs(v["diferencia_entre_si_y_no"]) <= AJUSTADA
        ajustadas += ajustada
        for g, x in v["voto_de_cada_grupo"].items():
            c, e = voto(x), grupos[g]
            e["votaciones"] += 1
            e[c] += 1
            if c in ("si", "no"):
                gana = (c == "si") == (v["resultado"] == "aprobada")
                e["del_lado"] += gana
                if not gana:
                    e["si_rechazada" if c == "si" else "no_aprobada"] += 1
                if ajustada:
                    e["ajustadas"] += 1
                    e["ajustadas_perdidas"] += not gana
    for g, e in grupos.items():
        e["derrotas"] = e["si_rechazada"] + e["no_aprobada"]
        e["del_lado_pct"] = round(100 * e["del_lado"] / (e["si"] + e["no"]), 1) if e["si"] + e["no"] else None
        if g in SIN_DERROTAS:  # igual que en el cierre de la XV: el recuento de votos sí, pero ni derrotas ni % del lado del resultado
            for k in ("derrotas", "si_rechazada", "no_aprobada", "ajustadas", "ajustadas_perdidas", "del_lado", "del_lado_pct"):
                e[k] = None
    coincidencia = {a: {} for a in orden}
    for a in orden:
        for b in orden:
            if a == b:
                continue
            comunes = [(voto(v["voto_de_cada_grupo"].get(a)), voto(v["voto_de_cada_grupo"].get(b))) for v in votaciones]
            comunes = [(x, y) for x, y in comunes if x in ("si", "no", "abstencion") and y in ("si", "no", "abstencion")]
            coincidencia[a][b] = round(100 * sum(x == y for x, y in comunes) / len(comunes), 1) if comunes else None
    return {"total": len(votaciones), "aprobadas": sum(v["resultado"] == "aprobada" for v in votaciones),
            "rechazadas": sum(v["resultado"] == "rechazada" for v in votaciones), "ajustadas": ajustadas, "grupos": grupos, "coincidencia": coincidencia}


def votaciones_xvi(root):
    """Todas las votaciones guardadas de la XVI, de la más reciente a la más antigua."""
    return [v for _, lista in reversed(cargar_dias(root)) for v in lista]


# --- página ------------------------------------------------------------------------------------------------------------

def fecha_es(iso):
    return "-".join(reversed(iso.split("-")))


def fecha_corta(iso):
    """2026-10-02 -> 2-10-2026, como el resto del sitio."""
    a, m, d = iso.split("-")
    return f"{int(d)}-{int(m)}-{a}"


def periodo_es(periodo):
    return " a ".join(fecha_corta(d) for d in RE_PERIODO.fullmatch(periodo).groups())


def nota_mixto(v):
    """Por qué hay grupos sin derrotas, con el dato del propio fichero."""
    for g in v["grupos"]:
        if g["grupo"] in SIN_DERROTAS:
            return (f"<p>El {escape(g['nombre'])} queda fuera de las derrotas y del porcentaje del lado del resultado porque reúne a partidos distintos: "
                    f"en la XV votó dividido en {n(g['voto_dividido'])} de {n(v['total'])} votaciones ({round(100 * g['voto_dividido'] / v['total'])} %).</p>")
    return ""


def n(x):
    return f"{x:,}".replace(",", ".") if isinstance(x, int) else "—"


def pct(x):
    return f"{x:.1f}".replace(".", ",") + " %" if isinstance(x, (int, float)) else "—"


def tabla(cabeceras, filas):
    cab = "".join(f"<th>{c}</th>" for c in cabeceras)
    return f"<table><tr>{cab}</tr>{''.join('<tr>' + ''.join(f) + '</tr>' for f in filas)}</table>"


def celda(x):
    return f"<td>{x}</td>"


def matriz(coincidencia):
    grupos = list(coincidencia)
    filas = [[f"<th>{escape(a)}</th>", *(celda(pct(coincidencia[a].get(b)) if a != b else "—") for b in grupos)] for a in grupos]
    return tabla(["Grupo", *(escape(b) for b in grupos)], filas)


def fila_votacion(v, grupos):
    asunto = escape(v.get("asunto") or v["id"])
    if v.get("documento_oficial"):
        asunto = f'<a href="{escape(v["documento_oficial"])}">{asunto}</a> (Diario de Sesiones)'
    vs = v.get("votos") or {}
    votos = f"{n(vs.get('si'))} sí, {n(vs.get('no'))} no, {n(vs.get('abstenciones'))} abst."
    return [celda(escape(fecha_es(v["fecha"]))), celda(asunto), celda(escape(v["resultado"])), celda(votos),
            *(celda(escape(v["voto_de_cada_grupo"].get(g, "—"))) for g in grupos)]


def seccion_xvi(votaciones):
    if not votaciones:
        return ("<h2 id=\"xvi\">XVI legislatura (desde el 29-11-2026)</h2>"
                "<p>La XVI legislatura aún no tiene votaciones del Pleno. Cuando las haya, esta página recogerá sus recuentos por grupo.</p>")
    b = balance(votaciones)
    filas = [[f"<th>{escape(g)}</th>", celda(n(e["votaciones"])), celda(n(e["si"])), celda(n(e["no"])), celda(n(e["abstencion"])), celda(n(e["dividido"])), celda(n(e["otros"])),
              celda(pct(e["del_lado_pct"])), celda(f"{n(e['derrotas'])} ({n(e['si_rechazada'])} + {n(e['no_aprobada'])})" if e["derrotas"] is not None else "—"),
              celda(f"{n(e['ajustadas_perdidas'])} de {n(e['ajustadas'])}" if e["ajustadas"] is not None else "—")] for g, e in b["grupos"].items()]
    grupos = list(b["grupos"])
    ultimas = votaciones[:MAX_ULTIMAS]
    ajustadas = [v for v in votaciones if abs(v["diferencia_entre_si_y_no"]) <= AJUSTADA]
    cab = ["Fecha", "Asunto", "Resultado", "Votos", *(escape(g) for g in grupos)]
    return (f"<h2 id=\"xvi\">XVI legislatura (desde el 29-11-2026)</h2>"
            f"<p>{n(b['total'])} votaciones del Pleno: {n(b['aprobadas'])} aprobadas, {n(b['rechazadas'])} rechazadas y {n(b['ajustadas'])} ajustadas.</p>"
            "<h3>Balance por grupo</h3>"
            + tabla(["Grupo", "Votaciones", "Sí", "No", "Abstención", "Dividido", "Otros", "Del lado del resultado", "Derrotas (sí y rechazada + no y aprobada)",
                     "Ajustadas perdidas"], filas)
            + ("<p>El Grupo Mixto queda fuera de las derrotas y del porcentaje del lado del resultado porque reúne a partidos distintos.</p>"
               if any(g in SIN_DERROTAS for g in b["grupos"]) else "")
            + "<h3>Coincidencia entre grupos</h3><p>Porcentaje de votaciones en que dos grupos votaron lo mismo, contando solo las que ambos votaron sí, no o abstención.</p>"
            + matriz(b["coincidencia"])
            + f"<h3>Las {len(ultimas)} últimas votaciones</h3>" + tabla(cab, [fila_votacion(v, grupos) for v in ultimas])
            + f"<h3>Votaciones ajustadas ({len(ajustadas)})</h3>"
            + (tabla(cab, [fila_votacion(v, grupos) for v in ajustadas[:MAX_ULTIMAS]]) if ajustadas else "<p>Ninguna por ahora.</p>"))


def seccion_xv(cierre):
    if not cierre:
        return ("<h2 id=\"xv\">Cierre de la XV legislatura</h2><p>Todavía no se ha podido recoger el cierre de la XV legislatura; se reintenta cada día.</p>")
    v = cierre["votaciones_del_pleno"]
    filas = []
    for g in v["grupos"]:
        d = cierre["grupos"].get(g["grupo"])
        derrotas = f"{n(d['derrotas']['total'])} ({n(d['derrotas']['si_rechazada'])} + {n(d['derrotas']['no_aprobada'])})" if d else "—"
        perdidas = n(d["derrotas_ajustadas"]["total"]) if d else "—"
        filas.append([f"<th scope=\"row\" id=\"xv-{escape(g['grupo'].lower())}\">{escape(g['nombre'])} ({escape(g['grupo'])})</th>", celda(n(g.get("escanos"))), celda(n(g.get("votaciones"))),
                      celda(n(g.get("si"))), celda(n(g.get("no"))), celda(n(g.get("abstencion"))), celda(n(g.get("voto_dividido"))), celda(pct(g.get("asistencia_pct"))),
                      celda(pct(g.get("del_lado_del_resultado_pct"))), celda(derrotas), celda(perdidas)])
    return (f"<h2 id=\"xv\">Cierre de la XV legislatura (periodo con datos de la fuente: {periodo_es(cierre['periodo'])})</h2>"
            f"<p>{n(v['total'])} votaciones del Pleno: {n(v['aprobadas'])} aprobadas, {n(v['rechazadas'])} rechazadas y {n(cierre['ajustadas'])} ajustadas "
            f"(diferencia de {AJUSTADA} votos o menos entre síes y noes). El resumen por grupo es el de la fuente; las derrotas y las ajustadas perdidas son recuentos nuestros "
            "con los filtros de la misma herramienta.</p>"
            + tabla(["Grupo", "Escaños", "Votaciones", "Sí", "No", "Abstención", "Dividido", "Asistencia", "Del lado del resultado",
                     "Derrotas (sí y rechazada + no y aprobada)", "Derrotas en votaciones ajustadas"], filas)
            + nota_mixto(v)
            + "<h3>Coincidencia entre grupos</h3><p>" + escape(v.get("como_leer_la_coincidencia") or "") + "</p>" + matriz(v["coincidencia_entre_grupos_pct"]))


PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de Escaño Abierto y de los datos abiertos del Congreso de los Diputados. '
       '<a href="metodologia.html#votaciones">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Votaciones", "Votaciones del Pleno", PIE))


def render(votaciones, cierre):
    t = (cierre or {}).get("textos") or {}
    v = (cierre or {}).get("votaciones_del_pleno") or {}
    fuente = v.get("fuente") if isinstance(v.get("fuente"), dict) else {}
    como = (f"<p>{escape(v['como_leer_el_voto'])}</p>" if v.get("como_leer_el_voto") else "")
    origen = (f'<p>Fuente: <a href="{escape(fuente["url"])}">{escape(fuente["nombre"])}</a>' if fuente.get("url") else "<p>Fuente: Escaño Abierto")
    oficiales = f' Datos oficiales: <a href="{escape(t["datos_oficiales"])}">Congreso de los Diputados</a>.' if t.get("datos_oficiales") else ""
    body = ("<h1>Votaciones del Pleno del Congreso por grupo</h1>"
            "<p>Recuentos de cómo votó cada grupo parlamentario en el Pleno: sin valoraciones ni atribución de intenciones. Una <strong>derrota</strong> es una votación en que el grupo "
            "votó sí y salió rechazada, o votó no y salió aprobada. Una votación es <strong>ajustada</strong> cuando la diferencia entre síes y noes es de "
            f"{AJUSTADA} votos o menos.</p>"
            + como + seccion_xvi(votaciones) + seccion_xv(cierre)
            + "<h2 id=\"fuente\">Fuente y licencia</h2>" + origen + f". Licencia {escape(v.get('licencia') or t.get('licencia') or 'CC BY 4.0')}.{oficiales}</p>")
    return PAGE.format(body=body)


# --- ejecución ---------------------------------------------------------------------------------------------------------

def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    f_xv, f_xvi = {}, {}
    cierre = fijar(root.joinpath(*RUTA_XV), cierre_xv, f_xv)
    escritos = recoger_xvi(root, hoy, f_xvi)
    anotar(root, "votaciones", {"xv": f_xv, "xvi": f_xvi}, hoy)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / PAGINA).write_text(render(votaciones_xvi(root), cierre), encoding="utf-8")
    print(f"ok {hoy.isoformat()}: cierre de la XV {'fijado' if cierre else 'pendiente'}, {len(escritos)} días de la XVI escritos, {len(f_xv) + len(f_xvi)} fallos, {site / PAGINA}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
