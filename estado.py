#!/usr/bin/env python3
"""Estado de los datos (site/estado.html): recogida del MCP, copias diarias, fallos por bloque y vigilancia de titulares.

Lee data/estado.json (lo escriben legislatura.py, memoria.py y titulares.py con `anotar`) y la carpeta data/.
Pide `sobre_los_datos` al MCP y guarda un resumen en data/estado.json bajo "mcp"; si falla, conserva el anterior y sale con 0.
Uso: python3 estado.py   (ejecutar el último, después de feed.py)
"""
import datetime
import pathlib
from html import escape

from afondo import ESPERA_AVISO, TEMAS
from cunadeitor import call_tool
from legislatura import guardar, leer, motivo
from titulares import ficheros, pendientes

COPIAS = [("resumen_de_espana", "Resumen de España"), ("ultimos_datos", "Últimos datos publicados"),
          ("proximas_publicaciones", "Próximas publicaciones"), ("indicadores", "Indicadores"),
          ("territorios", "Territorios"), ("territorios-balance", "Balance por territorio"), ("ue", "España frente a la UE"),
          ("desgloses", "Desgloses por sexo y edad"), ("municipios", "Municipios"), ("politica", "Política"),
          ("previsiones", "Previsiones"), ("parametros", "Parámetros oficiales"), ("bolsillo", "El bolsillo")]
SOLO_SI_CAMBIA = {"previsiones", "parametros", "bolsillo"}  # memoria.py, oficial.py y bolsillo.py solo las guardan cuando cambian: un día sin copia es normal

BLOQUES = {
    "legislatura": {"linea_base": "Línea base", "actual": "Dato actual", "territorios_base": "Territorios: base",
                    "territorios_hoy": "Territorios: hoy", "estacionales": "Series estacionales",
                    "ids_territoriales": "Indicadores territoriales", "ue_base": "UE: base", "ue_hoy": "UE: hoy",
                    "desgloses_base": "Desgloses: base", "desgloses_hoy": "Desgloses: hoy",
                    "municipios_lista": "Municipios: lista", "municipios_base": "Municipios: base", "municipios_hoy": "Municipios: hoy",
                    "balance_base": "Balance por territorio: base", "balance_hoy": "Balance por territorio: hoy",
                    "politica_xv": "Política XV", "politica_hoy": "Política: hoy", "contexto": "Contexto de la XV legislatura"},
    "memoria": {"series_base": "Series de la base", "encuestas": "Encuestas", "previsiones": "Previsiones"},
    "titulares": {"recogida": "Recogida de titulares"},
    "oficial": {"boe": "BOE diario", "parametros_base": "Parámetros oficiales: base", "parametros": "Parámetros oficiales: copia diaria"},
    "bolsillo": {"hogares": "Inflación por tipo de hogar", "comunidades": "Inflación por comunidad", "vida": "Lo que ha subido la vida",
                 "sueldo": "Salario mínimo frente a precios", "vivienda": "Vivienda (cotejo con la calculadora)"},
    "afondo": {t["tema"]: t["titulo"] for t in TEMAS},
}
SEMANALES = {"afondo"}  # se piden cada semana: «no se ha ejecutado hoy» sería una falsa alarma; se avisa si pasan más de ESPERA_AVISO días
ESPERADO_BASE = ("Se pide con el historial del MCP, que empieza después del 29-N: sin historial anterior no se puede saber cómo estaba "
                 "el indicador. Se reintenta en cada ejecución.")
ESPERADO_TERR = ("Las bases y el balance territoriales se piden en el periodo exacto, sin reintentar con otros, y sus fallos no "
                 "ponen el job en rojo (CRITICOS en legislatura.py). Se reintentan en cada ejecución.")
ESPERADOS = {("legislatura", "linea_base"): ESPERADO_BASE,
             **{("legislatura", b): ESPERADO_TERR for b in ("territorios_base", "territorios_hoy", "balance_base", "balance_hoy")}}

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Estado de los datos</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
.peor{{color:#a00}}.mejor{{color:#060}}.sin_datos{{color:#666}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body>
<nav><a href="./">Inicio</a> · <a href="legislatura/">Legislatura</a> · <a href="verificaciones/">Verificaciones</a> · <a href="promesas/">Promesas</a> · <a href="memoria/">Memoria</a> · <a href="titulares/">Titulares</a> · <a href="semanal/">Semanal</a> · <a href="bolsillo.html">Bolsillo</a> · <a href="fondo/">A fondo</a> · <a href="buscar.html">Buscar</a> · <a href="estado.html">Estado</a> · <a href="metodologia.html">Metodología</a> · <a href="informes/">Informes anteriores</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). Estado a {hoy}. <a href="erratas.html">Erratas</a></p></footer></body></html>
"""


def resumen_mcp(r, hoy):
    """Lo que se guarda de sobre_los_datos, sin horas ni `comprobado` (cambian en cada llamada)."""
    cc = r.get("control_de_calidad") or {}
    rec = cc.get("recogida") or {}

    def parte(k):
        x = rec.get(k) or {}
        return {"el": x.get("el"), "al_dia": x.get("al_dia")}
    return {"consultado_el": hoy.isoformat(), "datos_actualizados": r.get("datos_actualizados"),
            "recogida": {"ultima_descarga_completa": parte("ultima_descarga_completa"), "titulares_recogidos": parte("titulares_recogidos"),
                         "que_es": rec.get("que_es")},
            "indicadores_que_no_estan_al_dia": cc.get("indicadores_que_no_estan_al_dia"),
            "datos_retenidos_ahora": cc.get("datos_retenidos_ahora")}


def al_dia(mcp):
    rec = (mcp or {}).get("recogida") or {}
    return [(rec.get(k) or {}).get("al_dia") for k in ("ultima_descarga_completa", "titulares_recogidos")]


def actualizar_mcp(previo, r, hoy):
    """Bloque «mcp» a guardar: solo cambia si la consulta guardada no es de hoy o si cambia algún al_dia (para no hacer un commit por ejecución)."""
    nuevo = resumen_mcp(r, hoy)
    if previo and previo.get("consultado_el") == hoy.isoformat() and al_dia(previo) == al_dia(nuevo):
        return previo
    return nuevo


def copias_diarias(root):
    """{fichero: último día con copia en data/AAAA-MM-DD/, o None}."""
    return {f: max((p.parent.name for p in (root / "data").glob(f"????-??-??/{f}.json")), default=None) for f, _ in COPIAS}


def estado_titulares(root):
    p = pendientes(root)
    extraidos = [f.stem for f in ficheros(root, "extraccion")]
    verificados = [v["verificado_el"] for f in ficheros(root, "verificados") for v in leer(f).values() if v.get("verificado_el")]
    return {"pendientes": len(p), "mas_antiguo": min((c["fecha"] for c in p), default=None),
            "ultima_extraccion": max(extraidos, default=None), "ultima_verificacion": max(verificados, default=None)}


def render_mcp(mcp, hoy):
    if not mcp:
        return "<h2>Recogida del MCP</h2><p class=\"aviso\">No se pudo consultar el MCP y no hay ningún dato anterior.</p>"
    html = "<h2>Recogida del MCP</h2>"
    if mcp.get("consultado_el") != hoy.isoformat():
        html += f"<p class=\"aviso\">No se pudo consultar hoy; último dato del {escape(str(mcp.get('consultado_el')))}.</p>"
    if False in al_dia(mcp):
        html += ("<p class=\"aviso\"><strong class=\"peor\">La recogida del MCP no está al día.</strong> "
                 "Lo que se muestre como nuevo puede no serlo.</p>")
    rec = mcp.get("recogida") or {}
    filas = "".join(
        f"<tr><td>{n}</td><td>{escape(str((rec.get(k) or {}).get('el') or 'sin dato'))}</td>"
        f"<td class=\"{'mejor' if (rec.get(k) or {}).get('al_dia') else 'peor'}\">{'al día' if (rec.get(k) or {}).get('al_dia') else 'no está al día'}</td></tr>"
        for k, n in (("ultima_descarga_completa", "Última descarga completa"), ("titulares_recogidos", "Titulares recogidos")))
    html += f"<table><tr><th>Recogida</th><th>Cuándo</th><th>Estado</th></tr>{filas}</table>"
    if rec.get("que_es"):
        html += f"<p>{escape(rec['que_es'])}</p>"
    html += (f"<p>Datos actualizados: {escape(str(mcp.get('datos_actualizados') or 'sin dato'))}. "
             f"Indicadores que no están al día: {escape(str(mcp.get('indicadores_que_no_estan_al_dia', 'sin dato')))}. "
             f"Datos retenidos ahora: {escape(str(mcp.get('datos_retenidos_ahora', 'sin dato')))}.</p>")
    return html


def render_copias(copias, hoy):
    filas = ""
    for f, nombre in COPIAS:
        dia = copias.get(f)
        if dia is None:
            nota, clase = "sin copias", "peor"
        elif dia == hoy.isoformat():
            nota, clase = "al día", "mejor"
        elif f in SOLO_SI_CAMBIA:
            nota, clase = "solo se guarda cuando cambia: no es un retraso", "sin_datos"
        else:
            nota, clase = "con retraso", "peor"
        filas += f"<tr><td>{escape(nombre)}</td><td>{escape(dia or '-')}</td><td class=\"{clase}\">{nota}</td></tr>"
    return (f"<h2>Copias diarias</h2><p>Último día con copia de cada fichero de <code>data/AAAA-MM-DD/</code>.</p>"
            f"<table><tr><th>Fichero</th><th>Último día</th><th></th></tr>{filas}</table>")


def render_bloques(scripts, hoy):
    filas = ""
    for script, bloques in BLOQUES.items():
        for clave, nombre in bloques.items():
            b = (scripts.get(script) or {}).get(clave)
            if not b:
                filas += f"<tr><td>{escape(script)}</td><td>{escape(nombre)}</td><td colspan=\"4\" class=\"sin_datos\">sin registro</td></tr>"
                continue
            ult = b.get("ultima_ejecucion")
            if script in SEMANALES:
                tarde = ult is None or (hoy - datetime.date.fromisoformat(ult)).days > ESPERA_AVISO
                marca = f" <strong class=\"peor\">sin ejecutar desde hace más de {ESPERA_AVISO} días</strong>" if tarde else ""
            else:
                marca = "" if ult == hoy.isoformat() else " <strong class=\"peor\">no se ha ejecutado hoy</strong>"
            n = b.get("n_fallos", 0)
            esperado = ESPERADOS.get((script, clave))
            detalle = ""
            if n:
                items = "".join(f"<li>{escape(str(k))}: {escape(str(m))}</li>" for k, m in (b.get("fallos") or {}).items())
                mas = f"<p>Se guardan los primeros {len(b['fallos'])} de {n}.</p>" if n > len(b.get("fallos") or {}) else ""
                detalle = f"<details><summary>Motivos</summary><ul>{items}</ul>{mas}</details>"
            exp = f"<br><em>esperado: {escape(esperado)}</em>" if n and esperado else ""
            filas += (f"<tr><td>{escape(script)}</td><td>{escape(nombre)}</td><td>{escape(str(ult or '-'))}{marca}</td>"
                      f"<td>{escape(str(b.get('ultima_sin_fallos') or 'nunca'))}</td>"
                      f"<td class=\"{'peor' if n and not esperado else 'sin_datos' if n else 'mejor'}\">{n}</td><td>{detalle}{exp}</td></tr>")
    return ("<h2>Bloques</h2><p>Resultado de la última ejecución de cada bloque de los scripts. Un fallo no crítico no pone el job en rojo.</p>"
            f"<table><tr><th>Script</th><th>Bloque</th><th>Última ejecución</th><th>Última sin fallos</th><th>Fallos</th><th>Motivos</th></tr>{filas}</table>")


def render_titulares(t, hoy):
    html = "<h2>Titulares</h2>"
    if t["mas_antiguo"] and (hoy - datetime.date.fromisoformat(t["mas_antiguo"])).days > 1:
        html += (f"<p class=\"aviso\"><strong class=\"peor\">La extracción de titulares va con retraso:</strong> el pendiente más antiguo es del "
                 f"{escape(t['mas_antiguo'])}. Se mide así y no por la última extracción porque un día sin candidatos no es una avería.</p>")
    html += (f"<ul><li>Candidatos pendientes de extraer: {t['pendientes']}</li>"
             f"<li>Pendiente más antiguo: {escape(t['mas_antiguo'] or 'ninguno')}</li>"
             f"<li>Último día de titulares con extracción: {escape(t['ultima_extraccion'] or 'ninguno')}</li>"
             f"<li>Última verificación: {escape(t['ultima_verificacion'] or 'ninguna')}</li></ul>"
             "<p>Si las extracciones no tienen cifras comprobables no hay verificación, y eso es normal.</p>")
    return html


def render(estado, copias, titulares, hoy):
    body = ("<h1>Estado de los datos</h1>" + render_mcp(estado.get("mcp"), hoy) + render_copias(copias, hoy)
            + render_bloques(estado.get("scripts") or {}, hoy) + render_titulares(titulares, hoy))
    return PAGE.format(body=body, hoy=hoy.isoformat())


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    path = root / "data" / "estado.json"
    estado = leer(path)
    try:
        mcp = actualizar_mcp(estado.get("mcp"), call_tool("sobre_los_datos", {}), hoy)
        if mcp is not estado.get("mcp"):
            estado["mcp"] = mcp
            guardar(path, estado)
    except Exception as e:  # un fallo aquí no pone el job en rojo: la página lo dice
        print("fallo sobre_los_datos:", motivo(e))
    out = root / "site" / "estado.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(estado, copias_diarias(root), estado_titulares(root), hoy), encoding="utf-8")
    print(f"ok {hoy}: {out}")
    return estado


if __name__ == "__main__":
    main()
