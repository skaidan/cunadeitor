#!/usr/bin/env python3
"""BOE diario y parámetros oficiales: site/boe.html y site/parametros.html.

BOE: un fichero por día en data/boe/AAAA-MM-DD.json desde el 30-11-2026 (el archivo del MCP empieza ahí), incremental e idempotente.
Guarda la sección I completa y, de los nombramientos, solo los de la sección II.A cuyo título empieza por «Real Decreto» (altos cargos).
Un día pasado sin BOE se guarda como {"sin_boe": true}; hoy sin BOE no se guarda nada (puede salir más tarde). Un error no guarda nada y se reintenta.
Parámetros oficiales: la base se fija una vez en data/legislatura/parametros-base.json y se guarda una copia en data/AAAA-MM-DD/parametros.json
solo si cambia algo (valor, texto o norma) frente a la última copia.
Los fallos no ponen el job en rojo: se anotan en data/estado.json y se ven en site/estado.html.
Uso: python3 oficial.py
"""
import datetime
import pathlib
import re
from html import escape

from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

BOE_DESDE = "2026-11-30"
LIMITE = 60  # disposiciones por llamada a en_directo
DIAS_RECIENTES = 14  # días de la sección I que se muestran completos
SIN_BOE = "No hay BOE del"
CAMPOS_BOE = ("identificador", "titulo", "departamento", "epigrafe", "enlace")
CAMPOS_PARAMETRO = ("id", "nombre", "valor", "unidad", "texto", "norma", "enlace")
SECCION_NOMBRAMIENTOS = "II. Autoridades y personal. - A."
ESTATALES = ("ley-organica", "ley", "real-decreto-ley")  # las que se listan acumuladas
TIPOS = [("ley-organica", "Leyes orgánicas", re.compile(r"ley org[aá]nica\b")),
         ("real-decreto-ley", "Reales decretos-ley", re.compile(r"real decreto-ley\b")),
         ("real-decreto-legislativo", "Reales decretos legislativos", re.compile(r"real decreto legislativo\b")),
         ("real-decreto", "Reales decretos", re.compile(r"real decreto\b")),  # después de los dos anteriores, que también empiezan así
         ("ley", "Leyes", re.compile(r"ley\b")),
         ("orden", "Órdenes", re.compile(r"orden\b")),
         ("resolucion", "Resoluciones", re.compile(r"resoluci[oó]n\b")),
         ("correccion", "Correcciones de errores", re.compile(r"correcci[oó]n de errores\b"))]
NOMBRE_TIPO = {t: n for t, n, _ in TIPOS} | {"otra": "Otras disposiciones"}
TIPO_SINGULAR = {"ley-organica": "Ley orgánica", "ley": "Ley", "real-decreto-ley": "Real decreto-ley"}
AUTONOMICOS = ("COMUNIDAD", "COMUNITAT", "CIUDAD AUTÓNOMA", "PRINCIPADO", "REGIÓN DE", "GENERALITAT")
RE_DECRETO_LEY = re.compile(r"decreto-ley\b")

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body><nav><a href="./">Inicio</a> · <a href="legislatura/">Legislatura</a> · <a href="boe.html">BOE</a> · <a href="parametros.html">Parámetros</a> · <a href="metodologia.html">Metodología</a></nav>
{body}
<footer><p>{fuente} <a href="metodologia.html">Metodología</a> · <a href="erratas.html">Erratas</a></p></footer></body></html>
"""
FUENTE_BOE = "Datos: Boletín Oficial del Estado, vía <a href=\"https://comovaespana.es/\">¿Cómo va España?</a> (CC BY 4.0)."
FUENTE_PARAMETROS = "Datos: <a href=\"https://comovaespana.es/parametros/\">¿Cómo va España?</a> (CC BY 4.0); cada parámetro cita su norma."


def clasificar(titulo, departamento):
    """(tipo, autonomica) de una disposición por el principio de su título y su departamento."""
    t, dep = (titulo or "").strip().lower(), (departamento or "").upper()
    tipo = next((k for k, _, rx in TIPOS if rx.match(t)), "otra")
    autonomica = dep.startswith(AUTONOMICOS)
    if (tipo in ESTATALES or RE_DECRETO_LEY.match(t)) and "JEFATURA DEL ESTADO" not in dep:
        autonomica = True  # una ley o un decreto-ley que no viene de la Jefatura del Estado es de una comunidad
    return tipo, autonomica


class RespuestaInvalida(RuntimeError):
    """El MCP contestó, pero no con el BOE del día pedido (otra fecha, o sin disposiciones): no se guarda."""


def compactar(d):
    return {k: d.get(k) for k in CAMPOS_BOE}


def pedir_dia(fecha):
    """Lo que se guarda de un día de BOE. Lanza si falla cualquiera de las dos llamadas (no se guarda nada parcial)."""
    args = {"tipo": "boe_de_hoy", "fecha": fecha, "limite": LIMITE}
    r = call_tool("en_directo", args)
    n = call_tool("en_directo", {**args, "consulta": "nombramientos"})
    for x in (r, n):
        if x.get("fecha") != fecha:
            raise RespuestaInvalida(f"la respuesta es del {x.get('fecha')}, no del {fecha}")
    if not r.get("total_disposiciones"):
        raise RespuestaInvalida(f"el BOE del {fecha} viene sin disposiciones")
    seccion_i = [compactar(d) for d in r.get("disposiciones", [])]
    total = sum(s["disposiciones"] for s in r.get("por_seccion", []) if s["seccion"].startswith("I. ")) if "por_seccion" in r else len(seccion_i)
    devueltas = n.get("disposiciones", [])
    nombramientos = [compactar(d) for d in devueltas
                     if (d.get("seccion") or "").startswith(SECCION_NOMBRAMIENTOS) and (d.get("titulo") or "").lower().startswith("real decreto")]
    return {"fecha": fecha, "seccion_i_total": total, "seccion_i": seccion_i, "nombramientos_encontradas": n.get("encontradas", len(devueltas)),
            "nombramientos_devueltas": len(devueltas), "nombramientos": nombramientos}


def recoger_boe(root, hoy, fallos):
    """Pide los días que faltan desde BOE_DESDE hasta hoy. Devuelve cuántos ficheros nuevos se han guardado."""
    nuevos = 0
    dia = datetime.date.fromisoformat(BOE_DESDE)
    while dia <= hoy:
        fecha = dia.isoformat()
        path = root / "data" / "boe" / f"{fecha}.json"
        dia += datetime.timedelta(days=1)
        if path.exists():
            continue
        try:
            guardar(path, pedir_dia(fecha))
            nuevos += 1
        except Exception as e:
            if SIN_BOE in str(e):
                if fecha < hoy.isoformat():  # hoy puede salir luego: no se guarda ni es un fallo
                    guardar(path, {"sin_boe": True})
                    nuevos += 1
                continue
            if isinstance(e, RespuestaInvalida) and fecha == hoy.isoformat():
                continue  # aún no ha salido bien: se reintenta en la próxima ejecución, sin fallo
            fallos[fecha] = motivo(e)
            print("fallo BOE", fecha, fallos[fecha])
    return nuevos


def cargar_boe(root):
    """[(fecha, datos)] por orden de fecha."""
    return [(p.stem, leer(p)) for p in sorted((root / "data" / "boe").glob("????-??-??.json"))]


def normalizar_parametros(r):
    return {"grupos": [{"grupo": g["grupo"], "id": g["id"], "parametros": [{k: p.get(k) for k in CAMPOS_PARAMETRO} for p in g["parametros"]]}
                       for g in r["grupos"]]}


def parametros_por_clave(datos):
    """{(grupo, id): parametro}; vacío si datos es None."""
    return {(g["id"], p["id"]): {**p, "grupo": g["grupo"]} for g in (datos or {}).get("grupos", []) for p in g["parametros"]}


def diferencias(antes, ahora):
    """[(antes|None, ahora|None)] de los parámetros cuyo valor, texto o norma cambia, aparece o desaparece."""
    a, b = parametros_por_clave(antes), parametros_por_clave(ahora)
    clave = lambda p: (p["valor"], p["texto"], p["norma"])
    return [(a.get(k), b.get(k)) for k in dict.fromkeys([*a, *b]) if k not in a or k not in b or clave(a[k]) != clave(b[k])]


def copias_parametros(root):
    """[(fecha, datos)] por orden de fecha."""
    return [(p.parent.name, leer(p)) for p in sorted((root / "data").glob("????-??-??/parametros.json"))]


def guardar_si_cambia(root, dia, datos):
    """Copia diaria solo si algo cambia frente a la última (la primera siempre se guarda)."""
    copias = copias_parametros(root)
    if copias and not diferencias(copias[-1][1], datos):
        return False
    guardar(root / "data" / dia / "parametros.json", datos)
    return True


def recoger_parametros(root, hoy, fallos_base, fallos):
    """Una llamada a parametros_oficiales para la base (una vez) y para la copia del día. Devuelve los datos o None."""
    base_path = root / "data" / "legislatura" / "parametros-base.json"
    try:
        datos = normalizar_parametros(call_tool("parametros_oficiales", {}))
    except Exception as e:
        fallos["parametros_oficiales"] = motivo(e)
        if not base_path.exists():
            fallos_base["parametros_oficiales"] = fallos["parametros_oficiales"]
        print("fallo parametros_oficiales", fallos["parametros_oficiales"])
        return None
    if not base_path.exists():
        guardar(base_path, {"recogido": hoy.isoformat(), **datos})
    guardar_si_cambia(root, hoy.isoformat(), datos)
    return datos


def enlace(url, texto):
    return f'<a href="{escape(url)}">{escape(texto)}</a>' if str(url or "").startswith(("http://", "https://")) else escape(texto)


def fecha_es(iso):
    return "-".join(reversed(iso.split("-")))


def item(d, fecha=None, prefijo="", autonomica=False):
    marca = ", autonómica" if autonomica else ""
    cabeza = (escape(fecha_es(fecha)) + " · " if fecha else "") + (escape(prefijo) + ": " if prefijo else "")
    return f"<li>{cabeza}{enlace(d['enlace'], d['titulo'] or d['identificador'] or '')} <small>({escape(d['departamento'] or '')}{marca})</small></li>"


def render_boe(dias, hoy):
    """dias: [(fecha, datos)] por orden de fecha."""
    con_boe = [(f, d) for f, d in dias if not d.get("sin_boe")]
    clasif = [(f, d, x, *clasificar(x["titulo"], x["departamento"])) for f, d in con_boe for x in d["seccion_i"]]
    cuerpo = ("<h1>BOE diario</h1><p class=\"aviso\">Es el BOE consultado directamente a través del MCP de ¿Cómo va España?, sin cotejar con otra fuente. "
              "Cada disposición se clasifica por el principio de su título. Que una norma aparezca aquí no dice quién la impulsó ni qué efecto tendrá.</p>"
              f"<p>Días con BOE recogidos desde el {escape(fecha_es(BOE_DESDE))}: {len(con_boe)}; días sin BOE (domingos y festivos): {len(dias) - len(con_boe)}.</p>")
    recortes = [f for f, d in con_boe if d.get("seccion_i_total", 0) > len(d["seccion_i"]) or d.get("nombramientos_encontradas", 0) > d.get("nombramientos_devueltas", 0)]
    if recortes:
        cuerpo += ("<p class=\"aviso\">Estos días el MCP devolvió menos disposiciones de las que tiene el BOE, así que la lista está recortada: "
                   + escape(", ".join(fecha_es(f) for f in recortes)) + ".</p>")
    filas = ""
    for t, nombre in NOMBRE_TIPO.items():
        est = sum(1 for _, _, _, tipo, aut in clasif if tipo == t and not aut)
        aut = sum(1 for _, _, _, tipo, a in clasif if tipo == t and a)
        filas += f"<tr><td>{escape(nombre)}</td><td>{est}</td><td>{aut}</td></tr>"
    cuerpo += ("<h2 id=\"recuento\">Recuento por tipo de la sección I</h2><p>Disposiciones generales publicadas desde las elecciones del 29-N.</p>"
               f"<table><tr><th>Tipo</th><th>Estatales</th><th>Autonómicas</th></tr>{filas}</table>")
    leyes = [(f, x, t, a) for f, _, x, t, a in clasif if t in ESTATALES and not a]
    lista = "".join(item(x, f, TIPO_SINGULAR[t]) for f, x, t, a in reversed(leyes))
    cuerpo += ("<h2 id=\"leyes\">Leyes, leyes orgánicas y reales decretos-ley estatales</h2>"
               + (f"<ul>{lista}</ul>" if lista else "<p>Todavía no se ha publicado ninguna.</p>"))
    nombr = [(f, x) for f, d in con_boe for x in d.get("nombramientos", [])]
    lista = "".join(item(x, f) for f, x in reversed(nombr))
    cuerpo += ("<h2 id=\"nombramientos\">Nombramientos y ceses por real decreto</h2><p>Solo los de la sección II.A cuyo título empieza por «Real Decreto» "
               "(altos cargos); no se guardan los de universidades ni los de jueces por resolución.</p>"
               + (f"<ul>{lista}</ul>" if lista else "<p>Todavía no se ha publicado ninguno.</p>"))
    ya = {x["identificador"] for f, x, t, a in leyes}
    por_dia = dict(dias)
    cuerpo += f"<h2 id=\"ultimos\">Lo demás de la sección I, últimos {DIAS_RECIENTES} días</h2>"
    for k in range(DIAS_RECIENTES):
        dia = hoy - datetime.timedelta(days=k)
        fecha = dia.isoformat()
        if fecha < BOE_DESDE:
            break
        d = por_dia.get(fecha)
        if d is None:
            cuerpo += f"<h3>{escape(fecha_es(fecha))}</h3><p>Sin recoger todavía.</p>"
        elif d.get("sin_boe"):
            cuerpo += f"<h3>{escape(fecha_es(fecha))}</h3><p>No hubo BOE.</p>"
        else:
            resto = [x for x in d["seccion_i"] if x["identificador"] not in ya]
            lista = "".join(item(x, None, autonomica=clasificar(x["titulo"], x["departamento"])[1]) for x in resto)
            cuerpo += f"<h3>{escape(fecha_es(fecha))}</h3>" + (f"<ul>{lista}</ul>" if lista else "<p>Sin más disposiciones generales.</p>")
    return PAGE.format(title="BOE diario", body=cuerpo, fuente=FUENTE_BOE)


def render_parametros(base, copias):
    if not base:
        return PAGE.format(title="Parámetros oficiales", body="<h1>Parámetros oficiales</h1><p>Todavía no hay parámetros guardados.</p>",
                           fuente=FUENTE_PARAMETROS)
    actual = copias[-1][1] if copias else base
    pb, pa = parametros_por_clave(base), parametros_por_clave(actual)
    cuerpo = ("<h1>Parámetros oficiales</h1><p class=\"aviso\">La base es el primer dato recogido el "
              f"{escape(fecha_es(base['recogido']))}: el MCP no archiva por fecha, así que no es el valor del 29-N. "
              "No se valoran: un parámetro más alto o más bajo no es en sí mejor ni peor.</p>")
    for g in actual["grupos"]:
        filas = ""
        for p in g["parametros"]:
            b = pb.get((g["id"], p["id"]))
            cambio = "" if b and (b["valor"], b["texto"], b["norma"]) == (p["valor"], p["texto"], p["norma"]) else " <strong>(ha cambiado)</strong>"
            filas += (f"<tr id=\"{escape(g['id'])}-{escape(p['id'])}\"><td>{escape(p['nombre'])}</td><td>{escape(b['texto'] if b else 'no estaba')}</td><td>{escape(p['texto'] or '')}{cambio}</td>"
                      f"<td>{escape(p['norma'] or '')}</td><td>{enlace(p['enlace'], 'Fuente') if p['enlace'] else ''}</td></tr>")
        cuerpo += (f"<h2>{escape(g['grupo'])}</h2><table><tr><th>Parámetro</th><th>Base</th><th>Actual</th><th>Norma</th><th>Enlace</th></tr>{filas}</table>")
    desaparecidos = [b["nombre"] for k, b in pb.items() if k not in pa]
    if desaparecidos:
        cuerpo += f"<p>Ya no aparecen: {escape(', '.join(desaparecidos))}.</p>"
    return PAGE.format(title="Parámetros oficiales", body=cuerpo, fuente=FUENTE_PARAMETROS)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    f_boe, f_pb, f_p = {}, {}, {}
    nuevos = recoger_boe(root, hoy, f_boe)
    recoger_parametros(root, hoy, f_pb, f_p)
    dias = cargar_boe(root)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / "boe.html").write_text(render_boe(dias, hoy), encoding="utf-8")
    (site / "parametros.html").write_text(render_parametros(leer(root / "data" / "legislatura" / "parametros-base.json"), copias_parametros(root)),
                                          encoding="utf-8")
    anotar(root, "oficial", {"boe": f_boe, "parametros_base": f_pb, "parametros": f_p}, hoy)
    print(f"ok {hoy}: {nuevos} días de BOE nuevos ({len(dias)} guardados), fallos: {len(f_boe) + len(f_pb) + len(f_p) or 'ninguno'}")
    return {**f_boe, **f_pb, **f_p}


if __name__ == "__main__":
    main()
