#!/usr/bin/env python3
"""Resultado de las elecciones generales del 29-11-2026 en cada comunidad, provincia y municipio con página (`resultados_elecciones` con `lugar` y `tipo`).

Sirve de contexto en cada página de territorio: no se cruza con los indicadores ni se dice quién gana o pierde. Se pide siempre `tipo` (sin él, «Sevilla» da el municipio) y,
en los municipios, el código INE como `lugar`.

Guarda data/elecciones/2026-11-29.json = {escrutinio, recogido_el, territorios: {clave: resultado reducido}}. La clave es `comunidades/Nombre`, `provincias/Nombre` o `municipios/INE`.
Cada territorio lleva su propio `escrutinio`, para no mezclar un provisional con un definitivo.
Incremental: cada día pide el resultado nacional (una llamada) y solo los territorios cuyo escrutinio guardado no es el actual (los que faltan, o todos si el escrutinio cambia),
con un tope de MAX_PETICIONES por ejecución. Antes de guardar valida con lista blanca que el lugar devuelto casa con lo pedido (tipo y nombre o código) y que la fecha es la de las elecciones.
Un fallo se anota en data/estado.json (script «elecciones») y no pone el job en rojo.
Uso: python3 elecciones.py   (antes de legislatura.py, para que sus páginas lo tengan; los nombres de territorios salen de lo que legislatura.py ya dejó en data/legislatura/)
"""
import math
import pathlib
import re
import unicodedata
from decimal import Decimal
from html import escape

import pagina
from cunadeitor import call_tool

FECHA = "2026-11-29"
RUTA = ("data", "elecciones", f"{FECHA}.json")
MAX_PETICIONES = 60  # por ejecución
TIPOS = {"comunidades": "comunidad", "provincias": "provincia", "municipios": "municipio"}
CLAVES = ("lugar.nombre:str", "lugar.tipo:str", "eleccion.fecha:str", "eleccion.escrutinio:str", "participacion:str", "resultados:list", "resultados[].candidatura:str",
          "resultados[].votos:num", "resultados[].voto_pct:num", "comparado_con?", "avisos:list?", "como_leer:str?", "fuente?")
CLAVES_NACIONAL = ("eleccion.fecha:str", "eleccion.escrutinio:str")


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def texto(x):
    return isinstance(x, str) and bool(x.strip())


def texto_o_nada(x):
    return x if isinstance(x, str) else None


def numero_o_nada(x):
    return x if numero(x) else None


# --- nombres ----------------------------------------------------------------------------------------------------------

# Cómo puede llamar la fuente a una provincia (sin tildes ni mayúsculas) y cómo la llamamos nosotros, que es el nombre de su página.
# Lo que no está aquí se compara tal cual con el nombre de la página, y cada alternativa de «A/B» por separado.
ALIAS_PROVINCIA = {
    "araba/alava": "Álava", "araba": "Álava", "alacant": "Alicante", "alicante/alacant": "Alicante", "castello": "Castellón", "castellon/castello": "Castellón",
    "castello/castellon": "Castellón", "valencia/valencia": "Valencia", "illes balears": "Baleares", "balears, illes": "Baleares", "islas baleares": "Baleares",
    "coruna, a": "A Coruña", "la coruna": "A Coruña", "coruna": "A Coruña", "vizcaya": "Bizkaia", "guipuzcoa": "Gipuzkoa", "gerona": "Girona", "lerida": "Lleida", "orense": "Ourense",
    "rioja, la": "La Rioja", "palmas, las": "Las Palmas", "principado de asturias": "Asturias", "asturias, principado de": "Asturias", "comunidad foral de navarra": "Navarra",
    "navarra, comunidad foral de": "Navarra", "region de murcia": "Murcia", "murcia, region de": "Murcia", "comunidad de madrid": "Madrid", "madrid, comunidad de": "Madrid",
    "santa cruz de tenerife": "Santa Cruz de Tenerife", "ciudad de ceuta": "Ceuta", "ciudad autonoma de ceuta": "Ceuta", "ciudad de melilla": "Melilla", "ciudad autonoma de melilla": "Melilla",
}


def normal(n):
    n = unicodedata.normalize("NFKD", n or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s*([/-])\s*", r"\1", re.sub(r"\s+", " ", n)).strip()


def casa_nombre(nivel, devuelto, pedido):
    """¿El nombre que devuelve la fuente es el de nuestra página `pedido`? Comparación explícita, no «parecido»."""
    import legislatura as L
    candidatos = [devuelto, *devuelto.split("/")]
    for c in candidatos:
        n = normal(c)
        if n == normal(pedido) or ALIAS_PROVINCIA.get(n) == pedido:
            return True
        if nivel == "comunidades" and L.comunidad_de_pagina(c) == pedido:
            return True
    return ALIAS_PROVINCIA.get(normal(devuelto)) == pedido


# --- validación y reducción ---------------------------------------------------------------------------------------------

# Provincias que son además comunidad (o ciudad) autónoma: la fuente las devuelve con ese tipo cuando se piden como provincia. Nuestro nombre de página.
UNIPROVINCIALES = frozenset({"Asturias", "Baleares", "Cantabria", "La Rioja", "Madrid", "Murcia", "Navarra", "Ceuta", "Melilla"})


def tipo_valido(nivel, tipo, pedido):
    """¿El `lugar.tipo` que devuelve la fuente es el de lo pedido? Una comunidad puede volver como «comunidad autónoma» o «ciudad autónoma» (Ceuta, Melilla);
    una provincia, también, pero solo si es uniprovincial (el nombre se comprueba aparte): Sevilla como comunidad autónoma sigue siendo un fallo."""
    t = tipo.lower()
    if nivel == "comunidades":
        return t.startswith(("comunidad", "ciudad"))
    if nivel == "provincias":
        return t.startswith("provincia") or (pedido in UNIPROVINCIALES and t.startswith(("comunidad", "ciudad")))
    return t.startswith("municipio")


def validar_nacional(r):
    exigir(isinstance(r, dict) and isinstance(r.get("eleccion"), dict), "falta «eleccion»")
    exigir(r["eleccion"].get("fecha") == FECHA, f"la elección es del {r['eleccion'].get('fecha')!r}, no del {FECHA}")
    exigir(texto(r["eleccion"].get("escrutinio")), "falta el escrutinio")
    return r["eleccion"]["escrutinio"]


def validar(r, nivel, pedido):
    """El resultado reducido a la lista blanca; lanza si el lugar no casa con lo pedido (tipo y nombre o código) o la fecha no es la de las elecciones."""
    escrutinio = validar_nacional(r)
    lugar = r.get("lugar")
    exigir(isinstance(lugar, dict) and texto(lugar.get("nombre")), "falta «lugar»")
    exigir(isinstance(lugar.get("tipo"), str) and tipo_valido(nivel, lugar["tipo"], pedido), f"el lugar es de tipo {lugar.get('tipo')!r}, no {TIPOS[nivel]}")
    if nivel == "municipios":
        exigir(pedido in (str(lugar.get("codigo")), str(lugar.get("codigo_ine"))), f"el municipio es el {lugar.get('codigo') or lugar.get('codigo_ine')!r}, no el {pedido}")
    else:
        exigir(casa_nombre(nivel, lugar["nombre"], pedido), f"el lugar es «{lugar['nombre']}», no «{pedido}»")
    exigir(texto(r.get("participacion")), "falta la participación")
    exigir(isinstance(r.get("resultados"), list) and r["resultados"], "faltan los resultados")
    resultados = []
    for x in r["resultados"]:
        exigir(isinstance(x, dict) and texto(x.get("candidatura")) and numero(x.get("votos")) and numero(x.get("voto_pct")), "una candidatura está incompleta")
        resultados.append({"candidatura": x["candidatura"], "nombre": texto_o_nada(x.get("nombre")), "votos": x["votos"], "voto_pct": x["voto_pct"],
                           "en_espana_pct": numero_o_nada(x.get("en_espana_pct")), "cambio_desde_anterior_puntos": numero_o_nada(x.get("cambio_desde_anterior_puntos"))})
    c = r.get("comparado_con")
    comparado = ({"elecciones": texto_o_nada(c.get("elecciones")), "participacion": texto_o_nada(c.get("participacion")), "cambio_participacion_puntos": numero_o_nada(c.get("cambio_participacion_puntos")),
                  "como_se_compara": texto_o_nada(c.get("como_se_compara"))} if isinstance(c, dict) else None)
    f = r.get("fuente")
    return {"escrutinio": escrutinio, "lugar": {"nombre": lugar["nombre"], "tipo": lugar["tipo"], "codigo": texto_o_nada(lugar.get("codigo")) or texto_o_nada(lugar.get("codigo_ine"))},
            "participacion": r["participacion"], "participacion_en_espana": texto_o_nada(r.get("participacion_en_espana")),
            **{k: numero_o_nada(r.get(k)) for k in ("censo", "votantes", "votos_validos", "votos_en_blanco", "votos_nulos")},
            "resultados": resultados, "comparado_con": comparado, "avisos": [a for a in r.get("avisos") or [] if isinstance(a, str)],
            "como_leer": texto_o_nada(r.get("como_leer")),
            "fuente": {k: f[k] for k in ("nombre", "url") if isinstance(f.get(k), str)} if isinstance(f, dict) else {}}


# --- recogida ---------------------------------------------------------------------------------------------------------------

def territorios(root):
    """[(clave, nivel, lo que se pide como `lugar`)] de las páginas que ya existen: comunidades y provincias de la base del balance y municipios de la lista."""
    from legislatura import leer, nombres_territorios
    base = leer(root / "data" / "legislatura" / "territorios-balance-base.json")
    out = [(f"{nivel}/{n}", nivel, n) for nivel in ("comunidades", "provincias") for n in nombres_territorios(nivel, base, base)]
    base_m = leer(root / "data" / "legislatura" / "municipios-base.json")  # como municipios.generar: solo los que tienen página
    out += [(f"municipios/{m['codigo_ine']}", "municipios", m["codigo_ine"]) for m in leer(root / "data" / "legislatura" / "municipios.json") or [] if m["codigo_ine"] in base_m]
    return out


def cargar(root):
    """{clave: resultado reducido}; vacío si todavía no hay fichero."""
    from legislatura import leer
    return (leer(root.joinpath(*RUTA)) or {}).get("territorios") or {}


def pedir(nivel, lugar):
    return validar(call_tool("resultados_elecciones", {"lugar": lugar, "tipo": TIPOS[nivel]}), nivel, lugar)


def recoger(root, hoy):
    """Devuelve (fallos, peticiones). Guarda cada 20 territorios nuevos y al final."""
    from legislatura import guardar, leer, motivo
    ruta = root.joinpath(*RUTA)
    fallos = {}
    try:
        escrutinio = validar_nacional(call_tool("resultados_elecciones", {}))
    except Exception as e:
        fallos["nacional"] = motivo(e)
        print("fallo nacional", fallos["nacional"])
        return fallos, 0
    previo = leer(ruta)
    if not isinstance(previo, dict):  # un fichero que no es un objeto se trata como vacío (y se avisa), sin excepción
        fallos["fichero"] = "el fichero guardado no es un objeto: se reconstruye"
        previo = {}
    datos = {"escrutinio": escrutinio, "recogido_el": previo.get("recogido_el") or hoy.isoformat(),
             "territorios": previo.get("territorios") if isinstance(previo.get("territorios"), dict) else {}, "fallidos": {}}
    fallaron = previo.get("fallidos") if isinstance(previo.get("fallidos"), dict) else {}
    # los que fallaron la última vez, al final: un fallo permanente entre los primeros no deja sin pedir a los de detrás
    pendientes = [t for t in territorios(root) if (datos["territorios"].get(t[0]) or {}).get("escrutinio") != escrutinio]
    pendientes.sort(key=lambda t: t[0] in fallaron)
    n = 0
    for clave, nivel, lugar in pendientes[:MAX_PETICIONES]:
        try:
            datos["territorios"][clave] = pedir(nivel, lugar)
            n += 1
        except Exception as e:
            fallos[clave] = motivo(e)
            datos["fallidos"][clave] = hoy.isoformat()
            print("fallo", clave, fallos[clave])
        if n and n % 20 == 0:
            guardar(ruta, datos)
    # los que fallaron antes y esta vez no se pidieron (por el tope) siguen marcados
    pedidas = {t[0] for t in pendientes[:MAX_PETICIONES]}
    datos["fallidos"].update({k: v for k, v in fallaron.items() if k not in pedidas and (datos["territorios"].get(k) or {}).get("escrutinio") != escrutinio})
    if n or not previo or previo.get("escrutinio") != escrutinio or previo.get("fallidos") != datos["fallidos"]:
        guardar(ruta, datos)
    return fallos, min(len(pendientes), MAX_PETICIONES)


# --- sección de cada página -----------------------------------------------------------------------------------------------

def numero_es(x, signo=False):
    import legislatura as L
    return L.num_es(Decimal(str(x)), signo)


def render_seccion(r):
    """La sección «Elecciones generales del 29-11-2026» de una página de territorio; "" si no hay resultado. Sin colores, sin «gana» ni «pierde» y sin escaños."""
    if not r:
        return ""
    import legislatura as L
    filas_ = "".join(
        f"<tr><td>{escape(x['candidatura'])}{(' (' + escape(x['nombre']) + ')') if x.get('nombre') and x['nombre'] != x['candidatura'] else ''}</td><td>{numero_es(x['votos'])}</td>"
        f"<td>{numero_es(x['voto_pct'])} %</td><td>{numero_es(x['cambio_desde_anterior_puntos'], True) if x.get('cambio_desde_anterior_puntos') is not None else 'sin dato'}</td>"
        f"<td>{(numero_es(x['en_espana_pct']) + ' %') if x.get('en_espana_pct') is not None else 'sin dato'}</td></tr>" for x in r["resultados"])
    c = r.get("comparado_con") or {}
    particip = f"Participación: {escape(r['participacion'])}" + (f" (en España: {escape(r['participacion_en_espana'])})" if r.get("participacion_en_espana") else "") + "."
    if c.get("cambio_participacion_puntos") is not None:
        particip += (f" Cambio frente a las elecciones de {escape(L.fecha_o_texto(c.get('elecciones')) if c.get('elecciones') else '2023')}: "
                     f"{numero_es(c['cambio_participacion_puntos'], True)} puntos" + (f" (entonces, {escape(c['participacion'])})" if c.get("participacion") else "") + ".")
    avisos = "".join(f"<p class=\"aviso\">{escape(a)}</p>" for a in r.get("avisos") or [])
    pie = " ".join(escape(t) for t in (r.get("como_leer"), c.get("como_se_compara")) if t)
    f = r.get("fuente") or {}
    url = f.get("url") if str(f.get("url") or "").startswith(("http://", "https://")) else None  # solo enlaces http(s), como en «Quién gobierna»
    fuente = (f' Fuente: <a href="{escape(url)}">{escape(f.get("nombre") or url)}</a>.' if url else (f" Fuente: {escape(f['nombre'])}." if f.get("nombre") else ""))
    anio = re.match(r"\d{4}", c.get("elecciones") or "")
    desde = f"Cambio desde {anio[0]} (puntos)" if anio else "Cambio desde la anterior (puntos)"
    return (f'<h2 id="elecciones">Elecciones generales del {L.fecha_corta(FECHA)}</h2><p class="aviso">Escrutinio {escape(r["escrutinio"])}.</p>{avisos}<p>{particip}</p>'
            f"<table><tr><th>Candidatura</th><th>Votos</th><th>%</th><th>{desde}</th><th>% en España</th></tr>{filas_}</table>"
            f"<p>{pie}{fuente} Contexto: no se relaciona con los datos de esta página.</p>")


def main(root=pathlib.Path("."), hoy=None):
    from legislatura import anotar
    hoy = hoy or pagina.hoy_madrid()
    fallos, pedidos = recoger(root, hoy)
    anotar(root, "elecciones", {"recogida": fallos}, hoy)
    print(f"ok {hoy.isoformat()}: {pedidos} peticiones, {len(fallos)} fallos")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
