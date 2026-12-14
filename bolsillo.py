#!/usr/bin/env python3
"""El bolsillo (site/bolsillo.html): inflación por tipo de hogar, lo que ha subido la vida, salario mínimo frente a precios y vivienda.

Cinco bloques, cada uno con su fallo anotado en data/estado.json (script «bolsillo»): hogares, comunidades, vida, sueldo, vivienda.
- Inflación por hogar y por comunidad (`datos_a_fondo`: inflacion_por_hogar y mapa_de_la_inflacion): la base es el primer dato recogido y se fija una vez
  en data/legislatura/bolsillo-base.json.
- Lo que ha subido la vida y sueldo frente a precios (`calculadoras`): solo dan el cálculo de hoy. El salario mínimo de partida y de llegada sale de la serie
  guardada en data/AAAA-MM-DD/indicadores.json.
- Vivienda: cuota de una hipoteca de ejemplo y años de sueldo para un piso, calculados aquí con los indicadores guardados (base del 29-N y ahora) y el «ahora»
  cotejado con la calculadora del MCP; si difieren más del redondeo no se publica ese dato.
Copia en data/AAAA-MM-DD/bolsillo.json solo si algo cambia (sin horas). Para no repetir las llamadas en cada ejecución del día, un bloque que ya se recogió
sin fallos hoy (según data/estado.json, que cambia cada día de todos modos) no se vuelve a pedir y se usa la última copia.
Un fallo de un bloque no pone el job en rojo: la página usa la última copia buena y dice de cuándo es.
Uso: python3 bolsillo.py   (después de oficial.py, antes de feed.py)
"""
import datetime
import math
import pathlib
import re
from html import escape

from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

DESDE = (2019, 2023)  # años de partida de «lo que ha subido la vida»; el último sirve también para el salario mínimo
IMPORTE = 1000
HIPOTECA = {"capital": 150000, "anos": 25, "diferencial": 1.0}
PISO_M2 = 90
N_COMUNIDADES = 19
TOLERANCIA_CUOTA = 1  # euros: la calculadora redondea el tipo
TOLERANCIA_ANOS = 0.051  # un decimal
BLOQUES = ("hogares", "comunidades", "vida", "sueldo", "vivienda")
SECCIONES_HOGAR = [("segun_la_renta", "Según la renta"), ("segun_la_edad_de_quien_mas_aporta", "Según la edad de quien más aporta"),
                   ("segun_el_tipo_de_hogar", "Según el tipo de hogar"), ("segun_la_vivienda", "Según la vivienda")]
N_HOGARES = {"segun_la_renta": 5, "segun_la_edad_de_quien_mas_aporta": 4, "segun_el_tipo_de_hogar": 8, "segun_la_vivienda": 4}  # 21 hogares más el total
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
TRIMESTRES = {"1": "primer", "2": "segundo", "3": "tercer", "4": "cuarto"}

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>El bolsillo</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body>
<nav><a href="./">Inicio</a> · <a href="legislatura/">Legislatura</a> · <a href="verificaciones/">Verificaciones</a> · <a href="promesas/">Promesas</a> · <a href="memoria/">Memoria</a> · <a href="titulares/">Titulares</a> · <a href="semanal/">Semanal</a> · <a href="bolsillo.html">Bolsillo</a> · <a href="fondo/">A fondo</a> · <a href="buscar.html">Buscar</a> · <a href="estado.html">Estado</a> · <a href="metodologia.html">Metodología</a> · <a href="informes/">Informes anteriores</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), con el IPC y la Encuesta de Presupuestos Familiares del INE. <a href="metodologia.html#bolsillo">Metodología</a> · <a href="erratas.html">Erratas</a></p></footer></body></html>
"""


class RespuestaInvalida(RuntimeError):
    """El MCP contestó, pero no con lo pedido: no se guarda."""


def num(x, dec=1):
    return f"{x:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def pct(x):
    return f"{num(x)} %"


def puntos(x):
    return f"{'+' if x > 0 else '−' if x < 0 else ''}{num(abs(x))}"


def fecha_es(iso):
    return "-".join(reversed(iso.split("-")))


def periodo_es(p):
    """«2026-11» → «noviembre de 2026», «2026-Q2» → «segundo trimestre de 2026»; otro texto, tal cual."""
    m = re.fullmatch(r"(\d{4})-(\d{2})", str(p))
    if m and 1 <= int(m[2]) <= 12:
        return f"{MESES[int(m[2]) - 1]} de {m[1]}"
    m = re.fullmatch(r"(\d{4})-Q([1-4])", str(p))
    return f"{TRIMESTRES[m[2]]} trimestre de {m[1]}" if m else str(p)


def mes_anyo(texto):
    """«noviembre de 2026» → (2026, 11); None si no tiene ese formato."""
    m = re.fullmatch(r"\s*(\w+) de (\d{4})\s*", str(texto or ""))
    return (int(m[2]), MESES.index(m[1].lower()) + 1) if m and m[1].lower() in MESES else None


def es_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def es_txt(x):
    return isinstance(x, str) and bool(x.strip())


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def sin_recogido(x):
    """x sin las claves «recogido» (la fecha en que se obtuvo un valor no cuenta como cambio)."""
    if isinstance(x, dict):
        return {k: sin_recogido(v) for k, v in x.items() if k != "recogido"}
    return [sin_recogido(v) for v in x] if isinstance(x, list) else x


def con_recogido(nuevo, previo, hoy):
    """nuevo con la fecha en que se obtuvo: la de la copia anterior si el contenido es el mismo, y si no, hoy."""
    igual = isinstance(previo, dict) and previo.get("recogido") and sin_recogido(previo) == sin_recogido(nuevo)
    return {**nuevo, "recogido": previo["recogido"] if igual else hoy.isoformat()}


def euros(x):
    return f"{num(x, 0)} €"


# --- cálculos propios -------------------------------------------------------------------------------------------------

def cuota(capital, anos, tipo_pct):
    """Cuota mensual de un préstamo francés (cuotas iguales, sin comisiones ni seguros) con el tipo anual en %."""
    i, n = tipo_pct / 100 / 12, anos * 12
    return capital / n if i == 0 else capital * i / (1 - (1 + i) ** -n)


def anos_de_sueldo(m2, precio_m2, sueldo):
    return m2 * precio_m2 / sueldo


def ingredientes(ind):
    """(euribor, precio, sueldo) de un dict de indicadores (línea base o último dato): cada uno {valor, periodo}; None si falta alguno."""
    try:
        e, p, s = (ind[k] for k in ("euribor-12m", "precio-vivienda-m2", "salario-medio"))
        out = {"euribor": {"valor": e["valor"], "periodo": e["periodo"]}, "precio": {"valor": p["valor"], "periodo": p["periodo"]},
               "sueldo": {"valor": s["valor"], "periodo": s["periodo"]}}
    except (KeyError, TypeError):
        return None
    if not all(es_num(x["valor"]) and es_txt(x["periodo"]) for x in out.values()) or out["precio"]["valor"] <= 0 or out["sueldo"]["valor"] <= 0:
        return None
    return out


def vivienda_de(ing):
    tipo = ing["euribor"]["valor"] + HIPOTECA["diferencial"]
    return {"cuota": {**ing["euribor"], "tipo": tipo, "cuota": round(cuota(HIPOTECA["capital"], HIPOTECA["anos"], tipo), 2)},
            "piso": {"precio": ing["precio"], "sueldo": ing["sueldo"],
                     "anos": round(anos_de_sueldo(PISO_M2, ing["precio"]["valor"], ing["sueldo"]["valor"]), 3)}}


def calcular_vivienda(base_ind, ahora_ind):
    """{cuota: {base, ahora}, piso: {base, ahora}} con los indicadores guardados; None si falta algún ingrediente."""
    b, a = ingredientes(base_ind), ingredientes(ahora_ind)
    if not b or not a:
        return None
    vb, va = vivienda_de(b), vivienda_de(a)
    return {k: {"base": vb[k], "ahora": va[k]} for k in vb}


def smi_en(ind, anyo, mes):
    """Salario mínimo mensual (14 pagas) del mes dado, según la serie guardada; None si la serie no llega."""
    serie = ((ind or {}).get("salario-minimo") or {}).get("serie") or []
    return next((v for p, v in serie if p == f"{anyo}-{mes:02d}"), None)


# --- peticiones al MCP ------------------------------------------------------------------------------------------------

def hogar(x):
    exigir(isinstance(x, dict), "un hogar no es un objeto")
    for k in ("grupo", "clave", "texto"):
        exigir(es_txt(x.get(k)), f"un hogar no trae «{k}» o no es texto")
    for k in ("inflacion_pct", "diferencia_con_el_ipc_puntos", "gasto_medio_al_mes_euros"):
        exigir(es_num(x.get(k)), f"el hogar «{x.get('clave')}» no trae «{k}» o no es un número")
    return {"grupo": x["grupo"], "clave": x["clave"], "inflacion_pct": x["inflacion_pct"], "diferencia": x["diferencia_con_el_ipc_puntos"],
            "gasto": x["gasto_medio_al_mes_euros"]}


def pedir_hogares():
    """Los 21 hogares en 4 secciones (5 + 4 + 8 + 4), el total y el IPC oficial. Cualquier dato que falte, no sea del tipo esperado,
    una sección incompleta o una clave repetida: no se guarda nada (tampoco la base)."""
    r = call_tool("datos_a_fondo", {"tema": "inflacion_por_hogar"})
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    exigir(es_txt(r.get("periodo")) and es_txt(r.get("aviso")), "faltan el periodo o el aviso de inflacion_por_hogar")
    ipc = r.get("ipc_oficial")
    exigir(isinstance(ipc, dict) and es_num(ipc.get("inflacion_pct")) and es_txt(ipc.get("texto")), "falta el IPC oficial de inflacion_por_hogar")
    todos = hogar(r.get("todos_los_hogares_con_este_calculo"))
    secciones = []
    for clave, titulo in SECCIONES_HOGAR:
        lista = r.get(clave)
        exigir(isinstance(lista, list) and len(lista) == N_HOGARES[clave], f"la sección «{clave}» trae {len(lista) if isinstance(lista, list) else 0} hogares, no {N_HOGARES[clave]}")
        secciones.append({"clave": clave, "titulo": titulo, "hogares": [hogar(x) for x in lista]})
    claves = [todos["clave"]] + [x["clave"] for s in secciones for x in s["hogares"]]
    exigir(len(set(claves)) == len(claves) == sum(N_HOGARES.values()) + 1, "hay claves de hogar repetidas")
    return {"periodo": r["periodo"], "ipc": {"inflacion_pct": ipc["inflacion_pct"]}, "todos": todos, "secciones": secciones, "aviso": r["aviso"]}


def pedir_comunidades():
    """IPC oficial de cada comunidad (no un cálculo por hogar): 19, con nombre único y valor numérico, más España."""
    r = call_tool("datos_a_fondo", {"tema": "mapa_de_la_inflacion"})
    exigir(isinstance(r, dict) and es_txt(r.get("periodo")), "falta el periodo del mapa de la inflación")
    espana = r.get("espana")
    exigir(isinstance(espana, dict) and es_num(espana.get("inflacion_pct")) and es_txt(espana.get("texto")), "falta el dato de España en el mapa de la inflación")
    lista = r.get("comunidades")
    exigir(isinstance(lista, list) and len(lista) == N_COMUNIDADES, f"el mapa trae {len(lista) if isinstance(lista, list) else 0} comunidades, no {N_COMUNIDADES}")
    for c in lista:
        exigir(isinstance(c, dict) and es_txt(c.get("comunidad")) and es_num(c.get("inflacion_pct")), "una comunidad no trae nombre o inflación numérica")
    cs = {c["comunidad"]: c["inflacion_pct"] for c in lista}
    exigir(len(cs) == N_COMUNIDADES, "hay comunidades repetidas")
    return {"periodo": r["periodo"], "espana": espana["inflacion_pct"], "comunidades": cs}


def pedir_vida(desde):
    r = call_tool("calculadoras", {"calculo": "lo_que_ha_subido_la_vida", "desde_ano": desde, "importe": IMPORTE})
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    d, h = mes_anyo(r.get("desde")), mes_anyo(r.get("hasta"))
    if not d or not h or d[0] != desde or d[1] != h[1]:
        raise RespuestaInvalida(f"«desde» ({r.get('desde')}) y «hasta» ({r.get('hasta')}) no son el mismo mes o no empieza en {desde}")
    if not es_txt(r.get("subida_de_los_precios")) or not es_txt(r.get("resultado")):
        raise RespuestaInvalida("faltan la subida o el resultado")
    return {"desde": r["desde"], "hasta": r["hasta"], "subida": r["subida_de_los_precios"], "resultado": r["resultado"],
            "estado": r.get("estado_del_ultimo_ipc"), "aviso": r.get("aviso")}


def pedir_sueldo(desde, vida, ind):
    """None si la serie del salario mínimo guardada no llega al mes de partida o de llegada. El mes sale del cálculo de la vida."""
    anyo_h, mes = mes_anyo(vida["hasta"])
    entonces, ahora = smi_en(ind, desde, mes), smi_en(ind, anyo_h, mes)
    if entonces is None or ahora is None:
        return None
    r = call_tool("calculadoras", {"calculo": "sueldo_frente_a_precios", "desde_ano": desde, "sueldo_entonces": entonces, "sueldo_ahora": ahora})
    if mes_anyo(r.get("desde")) != (desde, mes) or r.get("hasta") != vida["hasta"] or not es_txt(r.get("poder_de_compra")) or not es_txt(r.get("resultado")):
        raise RespuestaInvalida(f"el cálculo es de {r.get('desde')} a {r.get('hasta')}, no de {MESES[mes - 1]} de {desde} a {vida['hasta']}")
    return {"desde": r["desde"], "hasta": r["hasta"], "smi_entonces": entonces, "smi_ahora": ahora, "poder_de_compra": r["poder_de_compra"],
            "resultado": r["resultado"], "estado": r.get("estado_del_ultimo_ipc"), "aviso": r.get("aviso")}


def cotejar_cuota(propia):
    """Euros de la calculadora del MCP; lanza si difiere más del redondeo."""
    r = call_tool("calculadoras", {"calculo": "cuota_hipoteca", "importe": HIPOTECA["capital"], "anos": HIPOTECA["anos"],
                                   "diferencial": HIPOTECA["diferencial"]})
    m = re.search(r"[\d.]+", str(r.get("cuota_al_mes") or ""))
    if not m:
        raise RespuestaInvalida(f"cuota ilegible: {r.get('cuota_al_mes')}")
    ajena = int(m[0].replace(".", ""))
    if abs(round(propia) - ajena) > TOLERANCIA_CUOTA:
        raise RespuestaInvalida(f"la cuota calculada aquí ({propia:.0f} €) no coincide con la de la calculadora ({ajena} €)")


def cotejar_piso(propios):
    """Solo se fijan los metros: el precio y el sueldo los pone la calculadora con sus propios datos, así que el cotejo prueba
    también los ingredientes guardados aquí (y no solo la fórmula)."""
    r = call_tool("calculadoras", {"calculo": "anos_de_sueldo_para_un_piso", "metros": PISO_M2})
    ajena = r.get("anos_de_sueldo")
    if not isinstance(ajena, (int, float)) or abs(propios - ajena) > TOLERANCIA_ANOS:
        raise RespuestaInvalida(f"los años de sueldo calculados aquí ({propios:.2f}) no coinciden con los de la calculadora ({ajena})")


# --- datos guardados --------------------------------------------------------------------------------------------------

def copias_bolsillo(root):
    return [(p.parent.name, leer(p)) for p in sorted((root / "data").glob("????-??-??/bolsillo.json"))]


def guardar_si_cambia(root, dia, datos):
    """Copia diaria solo si algo cambia frente a la última, sin contar `recogido` (la primera siempre se guarda; sin datos no se guarda nada)."""
    copias = copias_bolsillo(root)
    if not datos or (copias and sin_recogido(copias[-1][1]) == sin_recogido(datos)):
        return False
    guardar(root / "data" / dia / "bolsillo.json", datos)
    return True


def ultimos_indicadores(root):
    """Los indicadores de la última copia diaria que los tenga; {} si no hay."""
    p = max((p for p in (root / "data").glob("????-??-??/indicadores.json")), key=lambda p: p.parent.name, default=None)
    return leer(p) if p else {}


def desde_cuando(copias, bloque):
    """Fecha de la copia en la que el bloque tomó su valor actual (la última en la que cambió)."""
    fecha, previo = None, None
    for f, d in copias:
        if sin_recogido(d.get(bloque)) != previo:
            fecha, previo = f, sin_recogido(d.get(bloque))
    return fecha


def por_clave(h):
    """{clave: (nombre, inflación %)} del bloque de hogares, con el IPC oficial y el total de hogares; vacío si h es None."""
    if not h:
        return {}
    out = {"ipc": ("IPC oficial (INE)", h["ipc"]["inflacion_pct"]), "todos": (h["todos"]["grupo"], h["todos"]["inflacion_pct"])}
    out.update({x["clave"]: (x["grupo"], x["inflacion_pct"]) for s in h["secciones"] for x in s["hogares"]})
    return out


def recoger(root, hoy, fallos):
    """Pide lo que falta de hoy y devuelve los datos a guardar (la última copia con lo nuevo encima). fallos = {bloque: {clave: motivo}}."""
    copias = copias_bolsillo(root)
    previo = copias[-1][1] if copias else {}
    datos = dict(previo)
    estado = leer(root / "data" / "estado.json").get("scripts", {}).get("bolsillo", {})
    base_path = root / "data" / "legislatura" / "bolsillo-base.json"
    base = leer(base_path)
    ind = ultimos_indicadores(root)

    def al_dia(bloque):
        e = estado.get(bloque) or {}
        return bloque in previo and e.get("ultima_ejecucion") == hoy.isoformat() and e.get("ultima_sin_fallos") == hoy.isoformat() and not e.get("n_fallos")

    def intentar(bloque, clave, fn, *args):
        try:
            return fn(*args)
        except Exception as e:  # un fallo no pone el job en rojo: se anota y la página usa la última copia
            fallos[bloque][clave] = motivo(e)
            print("fallo bolsillo", bloque, clave, fallos[bloque][clave])
            return None

    for bloque, fn in (("hogares", pedir_hogares), ("comunidades", pedir_comunidades)):
        if al_dia(bloque):
            continue
        r = intentar(bloque, bloque, fn)
        if r:
            r = con_recogido(r, previo.get(bloque), hoy)
            datos[bloque] = r
            if bloque not in base:
                base[bloque] = r
                guardar(base_path, base)
    if not al_dia("vida"):
        vida = dict(previo.get("vida") or {})
        for d in DESDE:
            r = intentar("vida", str(d), pedir_vida, d)
            if r:
                vida[str(d)] = con_recogido(r, (previo.get("vida") or {}).get(str(d)), hoy)
        if vida:
            datos["vida"] = vida
    v = (datos.get("vida") or {}).get(str(DESDE[-1]))
    if v:
        if not (al_dia("sueldo") and (previo.get("sueldo") or {}).get("hasta") == v["hasta"]):
            try:
                s = pedir_sueldo(DESDE[-1], v, ind)
            except Exception as e:
                fallos["sueldo"]["sueldo_frente_a_precios"] = motivo(e)
                print("fallo bolsillo sueldo", fallos["sueldo"]["sueldo_frente_a_precios"])
                s = datos.get("sueldo")
            if s:
                datos["sueldo"] = con_recogido(s, previo.get("sueldo"), hoy)
            else:
                datos.pop("sueldo", None)  # la serie guardada no llega: se omite el bloque
    elif not al_dia("sueldo"):
        fallos["sueldo"]["sueldo_frente_a_precios"] = "falta el IPC de partida"
        print("fallo bolsillo sueldo: falta el IPC de partida")
        datos.pop("sueldo", None)
    local = calcular_vivienda(leer(root / "data" / "legislatura" / "linea-base.json"), ind)
    if local and not (al_dia("vivienda") and sin_recogido(previo.get("vivienda")) == sin_recogido(local)):
        viv = {}
        for clave, cotejar, valor in (("cuota", cotejar_cuota, local["cuota"]["ahora"]["cuota"]), ("piso", cotejar_piso, local["piso"]["ahora"]["anos"])):
            antes = (previo.get("vivienda") or {}).get(clave) or {}
            try:
                cotejar(valor)
                ahora = con_recogido(local[clave]["ahora"], antes.get("ahora"), hoy)
            except Exception as e:  # no coincide o el MCP falla: se conserva el último «ahora» cotejado, si lo hubo
                fallos["vivienda"][clave] = motivo(e)
                print("fallo bolsillo vivienda", clave, fallos["vivienda"][clave])
                ahora = antes.get("ahora")
            viv[clave] = {"base": local[clave]["base"], "ahora": ahora}
        datos["vivienda"] = viv
    return datos


# --- página -----------------------------------------------------------------------------------------------------------

def fecha_o(x):
    """«DD-MM-AAAA» de la clave recogido de un bloque, o «sin fecha»."""
    return fecha_es(x["recogido"]) if isinstance(x, dict) and x.get("recogido") else "sin fecha"


def aviso_fallo(bloque, fallos, copias):
    if not fallos.get(bloque):
        return ""
    if bloque == "vivienda":  # cada parte lo dice en su sitio (nota_cotejo)
        return ""
    cuando = desde_cuando(copias, bloque)
    detalle = "; ".join(f"{k}: {v}" for k, v in fallos[bloque].items())
    return (f"<p class=\"aviso\">No se ha podido actualizar hoy ({escape(detalle)}). Se muestra la última copia buena"
            + (f", del {escape(fecha_es(cuando))}." if cuando else ".") + "</p>")


def sin_instrucciones(aviso):
    """El aviso del MCP sin las frases que empiezan por «Dilo» (son instrucciones para quien redacta, no para el lector)."""
    return re.sub(r"\s*\bDilo\b[^.]*(\.|$)", "", aviso or "").strip()


ACLARACION_TU_INFLACION = ("La calculadora <a href=\"https://comovaespana.es/inflacion/#tu-inflacion\">«Tu inflación»</a> de ¿Cómo va España? puede dar otra cifra "
                           "para el mismo hogar, porque aplica la subida de 13 grupos enteros del IPC y este cálculo usa 45 subgrupos. Por ejemplo, en octubre de 2026 "
                           "los hogares de alquiler salían con un 4,3 % aquí y un 5,3 % en la calculadora (consultado el 14-12-2026). No es un error de ninguna de las dos.")


def render_hogares(h, base, fallos, copias):
    if not h:
        return "<h2 id=\"hogares\">Inflación por tipo de hogar</h2><p>Todavía no hay datos.</p>" + aviso_fallo("hogares", fallos, copias)
    b = base.get("hogares") or h
    pb = por_clave(b)
    cuerpo = (f"<h2 id=\"hogares\">Inflación por tipo de hogar ({escape(h['periodo'])})</h2>"
              f"<p class=\"aviso\">{escape(sin_instrucciones(h['aviso']))}</p><p>{ACLARACION_TU_INFLACION}</p>" + aviso_fallo("hogares", fallos, copias))
    if b["periodo"] == h["periodo"]:
        cuerpo += (f"<p>Todavía no hay un mes nuevo: la base, fijada el {escape(fecha_o(b))} con el primer dato recogido, "
                   f"y el dato actual son de {escape(h['periodo'])}.</p>")
    else:
        cuerpo += (f"<p>La base es el primer dato recogido ({escape(fecha_o(b))}), de {escape(b['periodo'])}; "
                   f"el dato actual es de {escape(h['periodo'])}. No se valora.</p>")
    cuerpo += f"<p>Datos de ¿Cómo va España? del {escape(fecha_o(h))}.</p>"
    cuerpo += "<p>Subida de los precios en un año para la cesta de cada tipo de hogar, con el IPC oficial al lado. Los perfiles son ejemplos, no recomendaciones.</p>"
    cabecera = (f"<tr><th>Hogar</th><th>Base ({escape(b['periodo'])})</th><th>Ahora ({escape(h['periodo'])})</th>"
                "<th>Diferencia con el IPC oficial (puntos)</th><th>Gasto medio al mes</th></tr>")

    def fila(nombre, clave, x):
        antes = pb.get(clave)
        return (f"<tr><td>{escape(nombre)}</td><td>{escape(pct(antes[1])) if antes else 'no estaba'}</td><td>{escape(pct(x['inflacion_pct']))}</td>"
                f"<td>{escape(puntos(x['diferencia']))}</td><td>{escape(euros(x['gasto']))}</td></tr>")
    ipc_b = pct(pb["ipc"][1])
    filas = (f"<tr><td>IPC oficial (INE)</td><td>{escape(ipc_b)}</td><td>{escape(pct(h['ipc']['inflacion_pct']))}</td><td></td><td></td></tr>"
             + fila(h["todos"]["grupo"] + " (este cálculo)", "todos", h["todos"]))
    cuerpo += f"<table>{cabecera}{filas}</table>"
    for s in h["secciones"]:
        cuerpo += (f"<h3>{escape(s['titulo'])}</h3><table>{cabecera}" + "".join(fila(x["grupo"], x["clave"], x) for x in s["hogares"]) + "</table>")
    return cuerpo


def render_comunidades(c, base, fallos, copias):
    if not c:
        return "<h2 id=\"comunidades\">Inflación por comunidad</h2><p>Todavía no hay datos.</p>" + aviso_fallo("comunidades", fallos, copias)
    b = base.get("comunidades") or c
    cuerpo = (f"<h2 id=\"comunidades\">Inflación por comunidad ({escape(c['periodo'])})</h2>"
              "<p class=\"aviso\">Es el IPC oficial de cada comunidad (INE), no un cálculo por tipo de hogar.</p>" + aviso_fallo("comunidades", fallos, copias))
    cuerpo += f"<p>Datos de ¿Cómo va España? del {escape(fecha_o(c))}.</p>"
    if b["periodo"] == c["periodo"]:
        cuerpo += f"<p>Todavía no hay un mes nuevo: la base ({escape(fecha_o(b))}) y el dato actual son de {escape(c['periodo'])}.</p>"
    filas = (f"<tr><td>España</td><td>{escape(pct(b['espana']))}</td><td>{escape(pct(c['espana']))}</td></tr>"
             + "".join(f"<tr><td>{escape(n)}</td><td>{escape(pct(b['comunidades'][n])) if n in b['comunidades'] else 'no estaba'}</td>"
                       f"<td>{escape(pct(v))}</td></tr>" for n, v in sorted(c["comunidades"].items())))
    return cuerpo + (f"<table><tr><th>Comunidad</th><th>Base ({escape(b['periodo'])})</th><th>Ahora ({escape(c['periodo'])})</th></tr>{filas}</table>")


def render_vida(v, fallos, copias):
    if not v:
        return "<h2 id=\"vida\">Lo que ha subido la vida</h2><p>Todavía no hay datos.</p>" + aviso_fallo("vida", fallos, copias)
    filas = "".join(f"<tr><td>{escape(x['desde'])}</td><td>{escape(x['hasta'])}</td><td>{escape(x['subida'])}</td><td>{escape(x['resultado'])}</td><td>{escape(fecha_o(x))}</td></tr>"
                    for _, x in sorted(v.items()))
    avance = {x["aviso"] for x in v.values() if x.get("estado") == "avance" and x.get("aviso")}
    nota = "".join(f"<p class=\"aviso\">{escape(a)}</p>" for a in sorted(avance))
    return ("<h2 id=\"vida\">Lo que ha subido la vida</h2><p>Cuánto han subido los precios (IPC general, INE) entre el mismo mes de partida y el último dato; "
            f"se calcula con {escape(euros(IMPORTE))}. Es un cálculo del MCP con la fecha de cada fila: no hay archivo del 29-N.</p>" + aviso_fallo("vida", fallos, copias) + nota
            + f"<table><tr><th>Desde</th><th>Hasta</th><th>Subida de los precios</th><th>Resultado</th><th>Cálculo del MCP del</th></tr>{filas}</table>")


def render_sueldo(s, viv, fallos, copias):
    if not s:
        return ""
    avance = f"<p class=\"aviso\">{escape(s['aviso'])}</p>" if s.get("estado") == "avance" and s.get("aviso") else ""
    piso = (viv or {}).get("piso") or {}
    sueldo_medio = ((piso.get("ahora") or piso.get("base") or {}).get("sueldo") or {}).get("periodo")
    periodo_sueldo = periodo_es(sueldo_medio) if sueldo_medio else "un periodo anterior al del IPC"
    return ("<h2 id=\"sueldo\">Salario mínimo frente a precios</h2>"
            f"<p>Salario mínimo mensual (14 pagas) vigente en {escape(s['desde'])}, {escape(euros(s['smi_entonces']))}, y en {escape(s['hasta'])}, "
            f"{escape(euros(s['smi_ahora']))}, tomados de la serie guardada de «Salario mínimo (SMI)». "
            f"Resultado del cálculo del MCP del {escape(fecha_o(s))}: poder de compra {escape(s['poder_de_compra'])}. {escape(s['resultado'])}</p>" + aviso_fallo("sueldo", fallos, copias) + avance
            + f"<p>No se compara el salario medio: su último dato guardado es de {escape(periodo_sueldo)} y el IPC llega a {escape(s['hasta'])}, "
              "así que mediría periodos distintos. Tampoco es el sueldo de nadie en particular.</p>")


def nota_cotejo(clave, ahora, fallos):
    if not (fallos.get("vivienda") or {}).get(clave):
        return ""
    if ahora:
        return (f"<p class=\"aviso\">Hoy no ha coincidido con la calculadora del MCP o no se ha podido cotejar: se muestra el último «ahora» cotejado, "
                f"del {escape(fecha_o(ahora))}.</p>")
    return "<p class=\"aviso\">Hoy no ha coincidido con la calculadora del MCP o no se ha podido cotejar, y no hay un «ahora» cotejado anterior: no se publica.</p>"


def render_vivienda(viv, fallos, copias):
    if not viv:
        return "<h2 id=\"vivienda\">Vivienda</h2><p>Todavía no hay datos.</p>" + aviso_fallo("vivienda", fallos, copias)
    cuerpo = ("<h2 id=\"vivienda\">Vivienda</h2>"
              f"<p>Calculado aquí con los indicadores guardados, con la misma fórmula que la calculadora del MCP. La base es la del 29-N (línea base de cada indicador); "
              f"«ahora», el último dato guardado, cotejado con la calculadora. Si hoy no coinciden más allá del redondeo, se conserva el último «ahora» que sí coincidió, con su fecha; y si nunca hubo uno, no se publica.</p>")
    def cot(x):
        return f" (cotejado el {escape(fecha_o(x))})" if x else ""
    c = viv.get("cuota")
    if c:
        def f(x):
            if not x:
                return "<td colspan=\"3\">No se publica: sin cotejar con la calculadora del MCP.</td>"
            return (f"<td>{escape(num(x['valor'], 3))} % ({escape(periodo_es(x['periodo']))})</td><td>{escape(num(x['tipo'], 3))} %</td>"
                    f"<td>{escape(euros(x['cuota']))}</td>")
        cuerpo += (f"<h3>Cuota de una hipoteca de ejemplo</h3><p>Préstamo de {escape(euros(HIPOTECA['capital']))} a {HIPOTECA['anos']} años, tipo variable "
                   f"con el euríbor a 12 meses (media mensual) más {escape(num(HIPOTECA['diferencial']))} punto, cuotas iguales (préstamo francés), sin comisiones ni seguros. "
                   "Es un ejemplo, no una hipoteca real.</p>"
                   f"<table><tr><th></th><th>Euríbor</th><th>Tipo</th><th>Cuota al mes</th></tr>"
                   f"<tr><th>Base</th>{f(c['base'])}</tr><tr><th>Ahora{cot(c.get('ahora'))}</th>{f(c.get('ahora'))}</tr></table>"
                   + nota_cotejo("cuota", c.get("ahora"), fallos))
    p = viv.get("piso")
    if p:
        ref = p.get("ahora") or p["base"]
        def g(x):
            if not x:
                return "<td colspan=\"3\">No se publica: sin cotejar con la calculadora del MCP.</td>"
            return (f"<td>{escape(euros(x['precio']['valor']))} el m² ({escape(periodo_es(x['precio']['periodo']))})</td>"
                    f"<td>{escape(euros(x['sueldo']['valor']))} ({escape(periodo_es(x['sueldo']['periodo']))})</td><td>{escape(num(x['anos']))}</td>")
        cuerpo += (f"<h3>Años de sueldo para un piso</h3><p>Piso de {PISO_M2} m² a precio medio de España, en años de salario medio bruto anual. "
                   f"<strong>Mezcla periodos:</strong> el precio es del {escape(periodo_es(ref['precio']['periodo']))} y el salario medio, el último publicado, de {escape(periodo_es(ref['sueldo']['periodo']))}.</p>"
                   f"<table><tr><th></th><th>Precio por m²</th><th>Salario medio</th><th>Años de sueldo</th></tr>"
                   f"<tr><th>Base</th>{g(p['base'])}</tr><tr><th>Ahora{cot(p.get('ahora'))}</th>{g(p.get('ahora'))}</tr></table>"
                   + nota_cotejo("piso", p.get("ahora"), fallos))
    return cuerpo


def render(datos, base, fallos, copias):
    cuerpo = ("<h1>El bolsillo</h1><p class=\"aviso\">Son ejemplos con supuestos declarados en cada bloque, no recomendaciones ni estadísticas oficiales. "
              "No se valora nada: una cifra más alta o más baja no es en sí mejor ni peor, y los datos no dicen por qué.</p>"
              + render_hogares(datos.get("hogares"), base, fallos, copias) + render_comunidades(datos.get("comunidades"), base, fallos, copias)
              + render_vida(datos.get("vida"), fallos, copias) + render_sueldo(datos.get("sueldo"), datos.get("vivienda"), fallos, copias)
              + render_vivienda(datos.get("vivienda"), fallos, copias))
    return PAGE.format(body=cuerpo)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    fallos = {b: {} for b in BLOQUES}
    datos = recoger(root, hoy, fallos)
    nueva = guardar_si_cambia(root, hoy.isoformat(), datos)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / "bolsillo.html").write_text(render(datos, leer(root / "data" / "legislatura" / "bolsillo-base.json"), fallos, copias_bolsillo(root)), encoding="utf-8")
    anotar(root, "bolsillo", fallos, hoy)
    n = sum(len(f) for f in fallos.values())
    print(f"ok {hoy}: copia {'nueva' if nueva else 'sin cambios'}, fallos: {n or 'ninguno'}")
    return {k: m for f in fallos.values() for k, m in f.items()}


if __name__ == "__main__":
    main()
