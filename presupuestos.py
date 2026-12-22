#!/usr/bin/env python3
"""Presupuestos Generales del Estado (site/presupuestos.html), a partir de `presupuestos_del_estado`: situación (aprobado o prorrogado), gasto por políticas y por ministerios.

Cada día pide el ejercicio más reciente por políticas y por ministerios (`ver: "ministerios"`). Guarda:
- data/legislatura/presupuestos-base.json: la base, fijada el primer día que se recoge. NO es «como estaba el 29-N» (la herramienta no lo permite): es el primer día recogido, y lo dice con su fecha.
- data/presupuestos/AAAA-MM-DD.json: solo si cambia algo de lo que se muestra (ejercicio, situación, totales, políticas, ministerios, otros ejercicios); no por enlaces o textos de ayuda.
Los aprobados incluyen la Seguridad Social y los prorrogados no: entre ejercicios solo se compara `total_sin_seguridad_social`, y por políticas o ministerios solo si los dos tienen el mismo
`incluye_la_seguridad_social`. Un fallo (o una respuesta con claves que faltan) se anota en data/estado.json (script «presupuestos») y no pone el job en rojo.
Uso: python3 presupuestos.py   (antes de feed.py)
"""
import datetime
import pathlib
from html import escape

import pagina
from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

PAGINA = "presupuestos.html"
RUTA_BASE = ("data", "legislatura", "presupuestos-base.json")
TEXTOS = ("aviso_al_comparar_anos", "fuente", "enlace", "como_citar")
PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de la Secretaría de Estado de Presupuestos y Gastos del Ministerio de Hacienda. '
       '<a href="metodologia.html#presupuestos">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Presupuestos", "Presupuestos del Estado", PIE))


# Las claves que exige `validar`; contrato.py comprueba exactamente estas (con `claves`), para que no diverjan.
CAMPOS_TEXTO = ("situacion", "total_texto", "total_sin_seguridad_social_texto", "que_incluye", "aviso_al_comparar_anos", "enlace", "como_citar")
CAMPOS_PARTIDA = ("codigo:str", "nombre:str", "importe:num", "importe_texto:str", "parte_del_total_pct:num")
LISTA_POLITICAS, LISTA_MINISTERIOS = "por_politicas_de_gasto", "por_ministerios_y_secciones"


def claves(lista):
    """Rutas (formato de contrato.formas) de lo que `validar` exige en una respuesta con esa lista; las políticas anidadas (de un área o de un ministerio) son opcionales, como en `validar`."""
    return ("ano:int", *(f"{k}:str" for k in CAMPOS_TEXTO), "total:num", "total_sin_seguridad_social:num", "incluye_la_seguridad_social:bool", "fuente.nombre:str", "fuente.url:str",
            "otros_anos:list", "otros_anos[].ano:int", "otros_anos[].situacion:str", "otros_anos[].incluye_la_seguridad_social:bool", "otros_anos[].total_sin_seguridad_social_texto:str",
            f"{lista}:list", *(f"{lista}[].{c}" for c in CAMPOS_PARTIDA),
            *(f"{lista}[].politicas[].{c}?" for c in CAMPOS_PARTIDA))


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def texto(x):
    return isinstance(x, str) and bool(x.strip())


def numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and x not in (float("inf"), float("-inf"))


def partida(x, nivel):
    exigir(isinstance(x, dict) and texto(x.get("codigo")) and texto(x.get("nombre")) and texto(x.get("importe_texto")), f"{nivel}: falta código, nombre o importe_texto")
    exigir(numero(x.get("importe")) and numero(x.get("parte_del_total_pct")), f"{nivel} {x['codigo']}: importe o parte_del_total_pct no son numéricos")
    out = {k: x[k] for k in ("codigo", "nombre", "importe", "importe_texto", "parte_del_total_pct")}
    if x.get("politicas") is not None:
        exigir(isinstance(x["politicas"], list), f"{nivel} {x['codigo']}: «politicas» no es una lista")
        out["politicas"] = [partida(p, "política") for p in x["politicas"]]
    return out


def validar(r, clave):
    """Lo que se muestra de una respuesta; lanza si falta algo. `clave` es la lista (políticas o ministerios)."""
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    exigir(isinstance(r.get("ano"), int) and not isinstance(r["ano"], bool), "falta el ejercicio (ano)")
    for k in CAMPOS_TEXTO:
        exigir(texto(r.get(k)), f"falta «{k}»")
    exigir(numero(r.get("total")) and numero(r.get("total_sin_seguridad_social")), "los totales no son numéricos")
    exigir(isinstance(r.get("incluye_la_seguridad_social"), bool), "falta «incluye_la_seguridad_social»")
    exigir(isinstance(r.get("fuente"), dict) and texto(r["fuente"].get("nombre")) and texto(r["fuente"].get("url")), "falta la fuente")
    exigir(isinstance(r.get(clave), list) and r[clave], f"falta la lista «{clave}»")
    exigir(isinstance(r.get("otros_anos"), list), "falta «otros_anos»")
    for o in r["otros_anos"]:
        exigir(isinstance(o, dict) and isinstance(o.get("ano"), int) and texto(o.get("situacion")) and texto(o.get("total_sin_seguridad_social_texto"))
               and isinstance(o.get("incluye_la_seguridad_social"), bool), "un elemento de «otros_anos» está incompleto")
    return {"ano": r["ano"], "situacion": r["situacion"], "total": r["total"], "total_texto": r["total_texto"], "que_incluye": r["que_incluye"],
            "incluye_la_seguridad_social": r["incluye_la_seguridad_social"], "total_sin_seguridad_social": r["total_sin_seguridad_social"],
            "total_sin_seguridad_social_texto": r["total_sin_seguridad_social_texto"], "otros_anos": [{k: o[k] for k in ("ano", "situacion", "total_sin_seguridad_social_texto",
                                                                                                                        "incluye_la_seguridad_social")} for o in r["otros_anos"]],
            clave: [partida(x, "área" if clave == "por_politicas_de_gasto" else "ministerio") for x in r[clave]]}


def pedir():
    """Políticas y ministerios del mismo ejercicio, con lo que se muestra y los textos de ayuda."""
    p = call_tool("presupuestos_del_estado", {})
    m = call_tool("presupuestos_del_estado", {"ver": "ministerios"})
    a, b = validar(p, "por_politicas_de_gasto"), validar(m, "por_ministerios_y_secciones")
    exigir(all(a[k] == b[k] for k in ("ano", "situacion", "total", "incluye_la_seguridad_social", "total_sin_seguridad_social")), "políticas y ministerios no son del mismo ejercicio")
    datos = {**a, "por_ministerios_y_secciones": b["por_ministerios_y_secciones"]}
    return {**datos, "textos": {k: p[k] for k in TEXTOS}}


def mostrado(d):
    """Lo que cuenta para decidir si hay copia nueva: sin textos de ayuda ni fecha de recogida."""
    return {k: v for k, v in (d or {}).items() if k not in ("textos", "recogido")}


def sin_comillas_de_campo(t):
    """El aviso de la fuente nombra campos entre comillas invertidas: se dice con palabras."""
    return t.replace("`total_sin_seguridad_social`", "el total sin la Seguridad Social").replace("`total`", "el total").replace("`", "")


def fecha_es(iso):
    a, m, d = iso.split("-")
    return f"{int(d)}-{int(m)}-{a}"


def ultima_copia(root):
    ps = sorted((root / "data" / "presupuestos").glob("????-??-??.json"))
    return (ps[-1].stem, leer(ps[-1])) if ps else None


def copias(root):
    """[(día, datos)] por orden de fecha."""
    return [(p.stem, leer(p)) for p in sorted((root / "data" / "presupuestos").glob("????-??-??.json"))]


def cambios_de_ejercicio(root):
    """[(día, datos)] de las copias cuyo ejercicio o situación cambian frente a la anterior (la base cuenta como anterior de la primera copia). Las demás no."""
    base = leer(root.joinpath(*RUTA_BASE))
    previo = (base.get("ano"), base.get("situacion")) if base else None
    out = []
    for dia, d in copias(root):
        actual = (d.get("ano"), d.get("situacion"))
        if previo and actual != previo:
            out.append((dia, d))
        previo = actual
    return out


# --- página ------------------------------------------------------------------------------------------------------------

def n(x):
    return f"{x:,.0f}".replace(",", ".")


def pct(x):
    return f"{x:.2f}".replace(".", ",") + " %"


def firmado(x, decimales=0):
    t = f"{abs(x):,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("+" if x > 0 else "−" if x < 0 else "") + t


def celda_importe(p):
    return f"{escape(p['importe_texto'])} ({pct(p['parte_del_total_pct'])} del total)" if p else "—"


def diferencia(b, a):
    """(millones, %) entre dos partidas. («—», «—») si falta una; con base 0, los millones sí y el % «—».
    Los millones llevan decimales si el cambio es pequeño (1 decimal por debajo de 10 millones, 2 por debajo de 1) para que un cambio real no salga como «+0»."""
    if not b or not a:
        return "—", "—"
    delta = (a["importe"] - b["importe"]) / 1e6
    mm = firmado(delta, 2 if 0 < abs(delta) < 1 else 1 if 0 < abs(delta) < 10 else 0)
    return mm, (firmado(100 * (a["importe"] - b["importe"]) / b["importe"], 1) + " %" if b["importe"] else "—")


def aplanar(lista, prefijo_area, prefijo_hijo):
    """[(id de ancla, nivel, partida)] con las políticas anidadas detrás de su área."""
    out = []
    for x in lista:
        out.append((f"{prefijo_area}-{x['codigo']}", 0, x))
        # con prefijo_hijo None (ministerios) el ancla del hijo lleva también el código del padre, para no chocar con otro ministerio
        out += [((f"{prefijo_hijo}-{p['codigo']}" if prefijo_hijo else f"{prefijo_area}-{x['codigo']}-{p['codigo']}"), 1, p) for p in x.get("politicas") or []]
    return out


def tabla_gasto(titulo, ancla, clave, base, ahora, prefijos, base_dia):
    """Una tabla por políticas o por ministerios: comparada si es comparable, y una columna si no cambia."""
    if not ahora:
        return ""
    filas_ahora = aplanar(ahora[clave], *prefijos)
    sin_base = not base
    mismos = base and base.get("incluye_la_seguridad_social") == ahora.get("incluye_la_seguridad_social")
    iguales = mismos and base.get(clave) == ahora.get(clave)
    out = f'<h2 id="{ancla}">{escape(titulo)}</h2>'
    if sin_base:
        nota = "<p>Todavía no hay una base con la que comparar: la base es el primer día que se recoge.</p>"
    elif not mismos:
        nota = ("<p>No se comparan con la base: el ejercicio de la base "
                f"({base['ano']}) {'incluye' if base['incluye_la_seguridad_social'] else 'no incluye'} la Seguridad Social y el actual ({ahora['ano']}) "
                f"{'la incluye' if ahora['incluye_la_seguridad_social'] else 'no la incluye'}; los aprobados la incluyen y los prorrogados no.</p>")
    elif iguales:
        nota = f"<p>Sin cambios desde el {fecha_es(base_dia)}.</p>"
    else:
        nota = ""
    filas = ""
    if sin_base or not mismos or iguales:
        cab = ["Partida", f"Ahora (ejercicio {ahora['ano']})"]
        for a, nivel, x in filas_ahora:
            filas += f'<tr><th scope="row" id="{a}">{"— " if nivel else ""}{escape(x["nombre"])}</th><td>{celda_importe(x)}</td></tr>'
    else:
        cab = ["Partida", f"Base ({fecha_es(base_dia)}, ejercicio {base['ano']})", f"Ahora (ejercicio {ahora['ano']})", "Diferencia (millones de euros)", "Diferencia (%)"]
        por_base = {a: x for a, _, x in aplanar(base[clave], *prefijos)}
        for a, nivel, x in filas_ahora:
            b = por_base.get(a)
            mm, pp = diferencia(b, x)
            filas += (f'<tr><th scope="row" id="{a}">{"— " if nivel else ""}{escape(x["nombre"])}</th><td>{celda_importe(b)}</td><td>{celda_importe(x)}</td><td>{mm}</td><td>{pp}</td></tr>')
    return out + nota + f'<div class="tabla"><table><tr>{"".join(f"<th>{escape(c)}</th>" for c in cab)}</tr>{filas}</table></div>'


def render(base, ahora, ultima):
    """base: {recogido, ...} o {}; ahora: lo último recogido (la respuesta de hoy o la última copia) o {}; ultima: día de `ahora` o None."""
    cabecera = ("<h1>Presupuestos del Estado</h1><p>Cuánto gasta el Estado y en qué, según la documentación presupuestaria del Ministerio de Hacienda. Solo importes: ni valoraciones ni opiniones. "
                "No hay forma de pedir los presupuestos «como estaban el 29-N»: la base es el primer día que se recogieron"
                + (f" ({fecha_es(base['recogido'])})" if base else "") + ".</p>")
    if not ahora:
        return PAGE.format(body=cabecera + "<p>Todavía no se han podido recoger los Presupuestos del Estado; se reintenta cada día.</p>")
    t = ahora.get("textos") or {}
    con_ss = (f" Total con la Seguridad Social: {escape(ahora['total_texto'])}." if ahora["incluye_la_seguridad_social"] else "")
    situacion = (f'<h2 id="situacion">Situación</h2><p>Ejercicio {ahora["ano"]}. {escape(ahora["situacion"])}</p>'
                 f"<p>Total sin la Seguridad Social: {escape(ahora['total_sin_seguridad_social_texto'])}.{con_ss}</p><p>{escape(ahora['que_incluye'])}</p>")
    dia = base.get("recogido") if base else None
    cuerpo = (tabla_gasto("Por políticas de gasto", "politicas", "por_politicas_de_gasto", base, ahora, ("area", "politica"), dia)
              + tabla_gasto("Por ministerios y secciones", "ministerios", "por_ministerios_y_secciones", base, ahora, ("ministerio", None), dia))
    este = {"ano": ahora["ano"], "situacion": ahora["situacion"], "total_sin_seguridad_social_texto": ahora["total_sin_seguridad_social_texto"], "este": True}
    ejercicios = sorted([o for o in ahora["otros_anos"] if o["ano"] != ahora["ano"]] + [este], key=lambda o: o["ano"])
    otros = "".join(f"<tr><td>{o['ano']}{' (este ejercicio)' if o.get('este') else ''}</td><td>{escape(o['situacion'])}</td><td>{escape(o['total_sin_seguridad_social_texto'])}</td></tr>"
                    for o in ejercicios)
    otros = ('<h2 id="otros">Otros ejercicios</h2>' + (f"<p>{escape(sin_comillas_de_campo(t['aviso_al_comparar_anos']))}</p>" if t.get("aviso_al_comparar_anos") else "")
             + f'<div class="tabla"><table><tr><th>Ejercicio</th><th>Situación</th><th>Total sin la Seguridad Social</th></tr>{otros}</table></div>')
    fuente = t.get("fuente") or {}
    cita = ('<h2 id="fuente">Fuente y licencia</h2><p>' + (f'Fuente: <a href="{escape(fuente["url"])}">{escape(fuente["nombre"])}</a>. ' if fuente.get("url") else "")
            + "Licencia CC BY 4.0. " + (f'<a href="{escape(t["enlace"])}">Más en ¿Cómo va España?</a>. ' if t.get("enlace") else "") + escape(t.get("como_citar") or "")
            + (f" Última copia: {fecha_es(ultima)}." if ultima else "") + "</p>")
    return PAGE.format(body=cabecera + situacion + cuerpo + otros + cita)


# --- ejecución ---------------------------------------------------------------------------------------------------------

def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    fallos = {}
    guardada = False
    datos = None
    try:
        datos = pedir()
        ruta = root.joinpath(*RUTA_BASE)
        if not ruta.exists():
            # base borrada: si hay copias, la más antigua con su fecha; si no, hoy
            antigua = copias(root)[:1]
            guardar(ruta, {"recogido": antigua[0][0], **antigua[0][1]} if antigua else {"recogido": hoy.isoformat(), **datos})
        ultima = ultima_copia(root)
        if not ultima or mostrado(ultima[1]) != mostrado(datos):
            guardar(root / "data" / "presupuestos" / f"{hoy.isoformat()}.json", datos)
            guardada = True
    except Exception as e:
        fallos["presupuestos_del_estado"] = motivo(e)
        print("fallo presupuestos_del_estado", fallos["presupuestos_del_estado"])
    anotar(root, "presupuestos", {"recogida": fallos}, hoy)
    ultima = ultima_copia(root)
    ahora, dia = (datos, hoy.isoformat()) if datos else ((ultima[1], ultima[0]) if ultima else ({}, None))
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / PAGINA).write_text(render(leer(root.joinpath(*RUTA_BASE)), ahora, dia), encoding="utf-8")
    print(f"ok {hoy.isoformat()}: copia {'guardada' if guardada else 'sin cambios'}, {len(fallos)} fallos, {site / PAGINA}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
