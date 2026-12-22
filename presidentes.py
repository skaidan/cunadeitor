#!/usr/bin/env python3
"""Presidentes (site/presidentes.html), a partir de `comparar_presidentes`: cómo se movió cada indicador principal en cada mandato, sin valorar a nadie.

Cada día pide la tabla de mandatos (`{}`) y el detalle de cada indicador que sale en ella (los ids salen de la respuesta, no de una lista fija) y valida antes de guardar.
Guarda data/presidentes/AAAA-MM-DD.json solo si cambia lo mostrado (sin enlaces ni textos de ayuda). Un indicador que falla se anota y se usa su último detalle guardado;
si falla la tabla, no se guarda nada. No hay base: no hace falta. No se guarda `mejor_si` (es una valoración de la fuente) y la página ni ordena ni colorea por resultado:
siempre en orden cronológico. Un fallo se anota en data/estado.json (script «presidentes») y no pone el job en rojo. Uso: python3 presidentes.py   (antes de feed.py)
"""
import datetime
import pathlib
from html import escape

import pagina
from cunadeitor import call_tool
from contratos import RespuestaInvalida, comprobar_clave, exigir, fecha_es, sin_textos, tabla
from legislatura import anotar, guardar, leer, motivo, slug

PAGINA = "presidentes.html"
FALTA = "No se ha podido recoger hoy; se reintentará."

# Las claves que exige `validar`; contrato.py comprueba exactamente estas (con `contrato.formas`), para que no diverjan.
CLAVES = ("aviso_de_contexto:str", "presidentes:list", "presidentes[].presidente:str", "presidentes[].partido:str", "presidentes[].mandato:str", "presidentes[].anos_en_el_cargo:str",
          "presidentes[].lo_que_le_toco:any", "tabla_de_mandatos:list", "tabla_de_mandatos[].dato:str", "tabla_de_mandatos[].indicador:str", "como_leer_la_tabla:str", "reglas:str",
          "metodo:str", "enlace:str", "como_citar:str")
CLAVES_DETALLE = ("aviso_de_contexto:str", "indicador.id:str", "indicador.nombre:str", "indicador.unidad:str", "indicador.area:str", "ruptura_de_serie.desde:str?",
                  "ruptura_de_serie.explicacion:str?", "ruptura_de_serie.aviso:str?", "como_se_compara:str", "sin_serie:list?", "mandatos:list", "mandatos[].presidente:str",
                  "mandatos[].partido:str", "mandatos[].mandato:str", "mandatos[].anos_en_el_cargo:str", "mandatos[].lo_que_le_toco:any", "mandatos[].periodos_nacionales:dict?",
                  "mandatos[].al_empezar:str?", "mandatos[].al_acabar:str?", "mandatos[].cambio:str?", "mandatos[].media:str?", "mandatos[].recorrido:str?", "mandatos[].detalle:str?",
                  "fuente.nombre:str?", "fuente.url:str?", "reglas:str", "metodo:str", "como_citar:str")
CAMPOS_MANDATO = ("presidente", "partido", "mandato", "anos_en_el_cargo", "lo_que_le_toco", "periodos_nacionales", "al_empezar", "al_acabar", "cambio", "media", "recorrido", "detalle")


def texto_o_vacio(r, ruta):
    for p in ruta:
        r = r[p]
    exigir(isinstance(r, str), f"«{'.'.join(ruta)}» debería ser texto")


CONOCIDAS_NO_COLUMNA = ("mejor_si",)


def columnas_de(presidentes, filas):
    """Las claves de cada fila distintas de dato e indicador, en el orden en que llegan (el cronológico de la fuente). Todas las filas deben tener las mismas
    y su número debe ser el de presidentes de la lista; si no, se rechaza. Antes se quitan las claves conocidas que no son columnas (`mejor_si`)."""
    columnas = None
    for fila in filas:
        cols = [k for k in fila if k not in ("dato", "indicador", *CONOCIDAS_NO_COLUMNA)]
        exigir(columnas is None or cols == columnas, "las filas de la tabla de mandatos no tienen las mismas columnas")
        columnas = cols
    exigir(columnas is not None and len(columnas) == len(presidentes), f"la tabla de mandatos trae {len(columnas or [])} columnas y hay {len(presidentes)} presidentes")
    return columnas


def validar_resumen(r):
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    for s in CLAVES:
        comprobar_clave(r, s)
    exigir(r["presidentes"] and r["tabla_de_mandatos"], "la lista de presidentes o la tabla de mandatos está vacía")
    for p in r["presidentes"]:
        exigir(isinstance(p["lo_que_le_toco"], str), "«lo_que_le_toco» debería ser texto")
    columnas = columnas_de(r["presidentes"], r["tabla_de_mandatos"])
    tabla_filtrada = [{k: fila[k] for k in ("dato", "indicador", *columnas) if k in fila} for fila in r["tabla_de_mandatos"]]
    return {"aviso_de_contexto": r["aviso_de_contexto"], "reglas": r["reglas"], "como_leer_la_tabla": r["como_leer_la_tabla"], "columnas": columnas,
            "presidentes": [{k: p[k] for k in ("presidente", "partido", "mandato", "anos_en_el_cargo", "lo_que_le_toco")} for p in r["presidentes"]],
            "tabla": tabla_filtrada, "textos": {"metodo": r["metodo"], "enlace": r["enlace"], "como_citar": r["como_citar"]}}


def validar_detalle(r):
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    for s in CLAVES_DETALLE:
        comprobar_clave(r, s)
    exigir(r["mandatos"], "«mandatos» está vacía")
    for m in r["mandatos"]:
        exigir(isinstance(m["lo_que_le_toco"], str), "«lo_que_le_toco» debería ser texto")
        exigir(m.get("media") is not None or (m.get("al_empezar") is not None and m.get("al_acabar") is not None), f"el mandato de {m['presidente']} no trae ni media ni al_empezar y al_acabar")
    return {"indicador": {k: r["indicador"][k] for k in ("id", "nombre", "unidad", "area")}, "ruptura_de_serie": {k: r["ruptura_de_serie"][k] for k in ("desde", "explicacion", "aviso") if k in r["ruptura_de_serie"]} if r.get("ruptura_de_serie") else None, "como_se_compara": r["como_se_compara"], "sin_serie": r.get("sin_serie") or [],
            "mandatos": [{k: m[k] for k in CAMPOS_MANDATO if m.get(k) is not None} for m in r["mandatos"]], "textos": {"fuente": r.get("fuente"), "metodo": r["metodo"]}}


def ultima_copia(root):
    ps = sorted((root / "data" / "presidentes").glob("????-??-??.json"))
    return (ps[-1].stem, leer(ps[-1])) if ps else None


def copias(root):
    return [(p.stem, leer(p)) for p in sorted((root / "data" / "presidentes").glob("????-??-??.json"))]


def lista_de(d):
    """Lo que define la lista de presidentes: quién, de qué partido y cuándo (no los años en el cargo, que cambian cada día)."""
    return [(p["presidente"], p["partido"], p["mandato"]) for p in d.get("presidentes") or []]


def cambios_de_lista(root):
    """[(día, datos)] de las copias cuya lista de presidentes o de mandatos cambia frente a la anterior; la primera copia no cuenta."""
    out, previa = [], None
    for dia, d in copias(root):
        if previa is not None and lista_de(d) != previa:
            out.append((dia, d))
        previa = lista_de(d)
    return out


# --- página ------------------------------------------------------------------------------------------------------------

def enlace_indicador(id_, nombre, base):
    b = base.get(id_)
    return f'<a href="legislatura/{slug(b["seccion"])}.html#{escape(id_)}">{escape(nombre)}</a>' if isinstance(b, dict) and b.get("seccion") else escape(nombre)


def periodo(p):
    return f" ({escape(p['desde'])} a {escape(p['hasta'])})" if isinstance(p, dict) and p.get("desde") and p.get("hasta") else ""


def seccion_indicador(id_, d, copia, base):
    ind = d["indicador"]
    out = f'<h3 id="{escape(id_)}">{escape(ind["nombre"])}</h3><p>Unidad: {escape(ind["unidad"])}. Área: {escape(ind["area"])}. {enlace_indicador(id_, "Ver en el informe de la legislatura", base) if id_ in base else ""}</p>'
    if d.get("recogido") and d["recogido"] != copia.get("recogido"):
        out += f"<p>Recogido el {escape(fecha_es(d['recogido']))}.</p>"
    r = d.get("ruptura_de_serie")
    if r:
        out += f'<div class="aviso"><p><strong>Ruptura de serie desde {escape(r.get("desde", ""))}.</strong> {escape(r.get("explicacion", ""))} {escape(r.get("aviso", ""))}</p></div>'
    out += f"<p>{escape(d['como_se_compara'])}</p>"
    extremos = [m for m in d["mandatos"] if m.get("al_empezar") is not None]
    medias = [m for m in d["mandatos"] if m.get("media") is not None]
    if extremos:
        filas = [f"<td>{escape(m['presidente'])}</td><td>{escape(m['al_empezar'])}{periodo((m.get('periodos_nacionales') or {}).get('al_empezar'))}</td>"
                 f"<td>{escape(m['al_acabar'])}{periodo((m.get('periodos_nacionales') or {}).get('al_acabar'))}</td><td>{escape(m.get('cambio') or '—')}</td><td>{escape(m.get('detalle') or '—')}</td>" for m in extremos]
        out += tabla(["Presidente", "Al empezar", "Al acabar (o ahora)", "Cambio", "Detalle"], filas)
    if medias:
        filas = [f"<td>{escape(m['presidente'])}</td><td>{escape(m['media'])}{periodo((m.get('periodos_nacionales') or {}).get('media'))}</td><td>{escape(m.get('recorrido') or '—')}</td>"
                 f"<td>{escape(m.get('detalle') or '—')}</td>" for m in medias]
        out += tabla(["Presidente", "Media del mandato", "Recorrido", "Detalle"], filas)
    if d.get("sin_serie"):
        out += f"<p>Sin serie comparable para: {escape(', '.join(d['sin_serie']))}.</p>"
    return out


PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="metodologia.html#presidentes">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Presidentes", "Presidentes", PIE))


def render(copia, base):
    cab = "<h1>Presidentes</h1><p>Cómo se movió cada indicador principal en cada mandato, con los mismos criterios para todos. Solo datos: no se ordena, no se colorea y no se valora a nadie.</p>"
    if not copia:
        return PAGE.format(body=cab + "<p>Todavía no se han podido recoger los datos; se reintenta cada día.</p>")
    t = copia["textos"]
    aviso = f'<div class="aviso"><p>{escape(copia["aviso_de_contexto"])}</p></div><p>{escape(copia["reglas"])}</p>'
    filas = [f"<td>{escape(p['presidente'])}</td><td>{escape(p['partido'])}</td><td>{escape(p['mandato'])}</td><td>{escape(p['anos_en_el_cargo'])}</td><td>{escape(p['lo_que_le_toco'] or '—')}</td>"
             for p in copia["presidentes"]]
    pres = '<h2 id="presidentes">Presidentes</h2>' + tabla(["Presidente", "Partido", "Mandato", "Años en el cargo", "Contexto, según la fuente"], filas)
    cols = copia["columnas"]
    filas = [f'<th scope="row">{escape(f["dato"])}</th>' + "".join(f"<td>{escape(str(f.get(c, '—')))}</td>" for c in cols) for f in copia["tabla"]]
    cabeceras = "".join(f'<th scope="col">{escape(c)}</th>' for c in cols)
    cuerpo = "".join(f"<tr>{f}</tr>" for f in filas)
    mand = ('<h2 id="mandatos">Tabla de mandatos</h2>' + f"<p>{escape(copia['como_leer_la_tabla'])}</p>"
            + f'<div class="tabla"><table><tr><th scope="col">Dato</th>{cabeceras}</tr>{cuerpo}</table></div>')
    ind = '<h2 id="indicadores">Cada indicador</h2>'
    for f in copia["tabla"]:
        i = f["indicador"]
        d = (copia.get("indicadores") or {}).get(i)
        ind += seccion_indicador(i, d, copia, base) if d else f'<h3 id="{escape(i)}">{escape(f["dato"])}</h3><p>{FALTA}</p>'
    fin = (f'<h2 id="fuente">Método, fuente y licencia</h2><p><a href="{escape(t["metodo"])}">Método de la comparación</a>. Fuente: <a href="{escape(t["enlace"])}">comovaespana.es</a>, '
           f"licencia CC BY 4.0. {escape(t['como_citar'])} Última copia: {escape(fecha_es(copia['recogido']))}.</p>")
    return PAGE.format(body=cab + aviso + pres + mand + ind + fin)


# --- ejecución ---------------------------------------------------------------------------------------------------------

def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    ultima = ultima_copia(root)
    previa = ultima[1] if ultima else {}
    fallos, resumen, detalles = {}, None, {}
    try:
        resumen = validar_resumen(call_tool("comparar_presidentes", {}))
    except Exception as e:
        fallos["tabla"] = motivo(e)
        print("fallo presidentes tabla", fallos["tabla"])
    if resumen:
        for f in resumen["tabla"]:
            i = f["indicador"]
            try:
                detalles[i] = {**validar_detalle(call_tool("comparar_presidentes", {"indicador": i})), "recogido": hoy.isoformat()}
            except Exception as e:
                fallos[i] = motivo(e)
                print("fallo presidentes", i, fallos[i])
                if i in (previa.get("indicadores") or {}):
                    detalles[i] = previa["indicadores"][i]
        copia = {"recogido": hoy.isoformat(), **resumen, "indicadores": detalles}
        if not previa or sin_textos(copia) != sin_textos(previa):
            guardar(root / "data" / "presidentes" / f"{hoy.isoformat()}.json", copia)
            guardada = True
        else:
            guardada = False
            copia = previa
    else:
        copia, guardada = previa, False
    anotar(root, "presidentes", {"recogida": fallos}, hoy)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    base = leer(root / "data" / "legislatura" / "linea-base.json")
    (site / PAGINA).write_text(render(copia, base), encoding="utf-8")
    print(f"ok {hoy.isoformat()}: copia {'guardada' if guardada else 'sin cambios'}, {len(fallos)} fallos, {site / PAGINA}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
