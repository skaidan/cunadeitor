#!/usr/bin/env python3
"""Contratos y subvenciones (site/contratos.html), a partir de `contratos_y_subvenciones`: contratación pública de los últimos 12 meses, mayores contratos y subvenciones.

Cada día pide cinco vistas (resumen, doce_meses, mayores, concesiones y beneficiarios) y valida cada una antes de guardar nada. La ventana de doce meses es MÓVIL:
guarda una foto por ventana, en data/contratos/AAAA-MM.json (AAAA-MM es el último mes del periodo). Si la ventana es la misma, solo se reescribe si cambia lo mostrado; una ventana
nueva crea fichero nuevo y los anteriores no se tocan. Cada vista guardada lleva el día en que se recogió; una vista que falla se anota y, en la misma ventana, se conserva la ya guardada (en una ventana nueva se guarda la foto sin ella). La base es la primera foto (data/legislatura/contratos-base.json):
no hay forma de pedir la del 29-N. Solo importes y enlaces oficiales, tal como los da la fuente; no se valora ni se señala a nadie. Los importes de contratos no llevan IVA.
Un fallo se anota en data/estado.json (script «contratos») y no pone el job en rojo. Uso: python3 contratos.py   (antes de feed.py)
"""
import datetime
import pathlib
import re
from html import escape

import pagina
from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

PAGINA = "contratos.html"
RUTA_BASE = ("data", "legislatura", "contratos-base.json")
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
RE_PERIODO = re.compile(r"de (\w+) de (\d{4}) a (\w+) de (\d{4})", re.IGNORECASE)
FALTA = "No se ha podido recoger hoy; se reintentará."
MAX_MAYORES = 20

# Las claves que exige `validar`; contrato.py comprueba exactamente estas (con `contrato.formas`), para que no diverjan.
REPARTOS = ("por_procedimiento", "por_tipo_de_organo", "por_tipo_de_contrato")
FUENTE = ("fuente.nombre:str", "fuente.url:str")
CLAVES = {
    "doce_meses": ("periodo:str", "adjudicado.adjudicaciones:int", "adjudicado.importe:num", "adjudicado.importe_texto:str", "contratos_menores.contratos:int",
                   "contratos_menores.importe:num", "contratos_menores.importe_texto:str", "con_una_sola_oferta:str", "repartos:str", *FUENTE, "enlace:str", "como_citar:str",
                   *(f"{r}{s}" for r in REPARTOS for s in (":list", "[].nombre:str", "[].adjudicaciones:int", "[].importe:num", "[].importe_texto:str"))),
    "mayores": ("periodo:str", "contratos:list", "contratos[].importe:num", "contratos[].importe_texto:str", "contratos[].objeto:str", "contratos[].organo:str",
                "contratos[].empresas:str?", "contratos[].fecha_de_adjudicacion:str", "contratos[].url:str", "aviso:str", *FUENTE),
    "concesiones": ("concesiones:list", "concesiones[].fecha:str", "concesiones[].beneficiario:str", "concesiones[].importe:num", "concesiones[].importe_texto:str",
                    "concesiones[].convocatoria:str", "concesiones[].url:str", "concesiones[].administracion:str?", "concesiones[].organo:str?", *FUENTE, "aviso_legal:str"),
    "beneficiarios": ("ano:int", "beneficiarios:list", "beneficiarios[].beneficiario:str", "beneficiarios[].importe:num", "beneficiarios[].importe_texto:str", *FUENTE,
                      "aviso_legal:str", "como_citar:str"),
    "resumen": ("subvenciones.convocatorias_por_ano:list", "subvenciones.convocatorias_por_ano[].ano:int", "subvenciones.convocatorias_por_ano[].total:int",
                "subvenciones.convocatorias_por_ano[].estatales:int", "subvenciones.convocatorias_por_ano[].autonomicas:int", "subvenciones.convocatorias_por_ano[].locales:int"),
}
# Qué llamada hace cada vista (contrato.py las usa tal cual).
LLAMADAS = {"resumen": {}, "doce_meses": {"ver": "doce_meses"}, "mayores": {"ver": "mayores", "limite": MAX_MAYORES},
            "concesiones": {"ver": "concesiones", "limite": MAX_MAYORES}, "beneficiarios": {"ver": "beneficiarios", "limite": MAX_MAYORES}}
LISTAS_NO_VACIAS = {"doce_meses": REPARTOS, "mayores": ("contratos",), "concesiones": ("concesiones",), "beneficiarios": ("beneficiarios",),
                    "resumen": ("subvenciones.convocatorias_por_ano",)}


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


TIPOS = {"str": lambda v: isinstance(v, str) and bool(v.strip()), "int": lambda v: isinstance(v, int) and not isinstance(v, bool),
         "num": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf"), "bool": lambda v: isinstance(v, bool),
         "list": lambda v: isinstance(v, list), "dict": lambda v: isinstance(v, dict), "any": lambda v: True}


def comprobar_clave(r, spec):
    """spec «a.b[].c:tipo» (con «?» al final del tipo: opcional). Lanza RespuestaInvalida si falta o no tiene el tipo."""
    ruta, _, tipo = spec.partition(":")
    opcional = tipo.endswith("?")
    tipo = tipo.rstrip("?") or "dict"
    nodos = [r]
    for parte in ruta.split("."):
        itera = parte.endswith("[]")
        nombre = parte[:-2] if itera else parte
        siguientes = []
        for n in nodos:
            exigir(isinstance(n, dict), f"«{nombre}»: se esperaba un objeto")
            if n.get(nombre) is None:
                exigir(opcional, f"falta «{nombre}» en «{ruta}»")
                continue
            exigir(not itera or isinstance(n[nombre], list), f"«{nombre}» no es una lista")
            siguientes += n[nombre] if itera else [n[nombre]]
        nodos = siguientes
    for v in nodos:
        exigir(TIPOS[tipo](v), f"«{ruta}» debería ser {tipo}")


def validar(vista, r):
    """Lanza si la vista no tiene la forma esperada; devuelve lo que se guarda."""
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    for spec in CLAVES[vista]:
        comprobar_clave(r, spec)
    for ruta in LISTAS_NO_VACIAS[vista]:
        v = r
        for parte in ruta.split("."):
            v = v[parte]
        exigir(v, f"«{ruta}» está vacía")
    return guardable(vista, r)


def guardable(vista, r):
    """Lo que se muestra de la vista (y, aparte, sus textos); sin enlaces ni textos de ayuda que cambian sin que cambie el dato."""
    if vista == "doce_meses":
        return {"periodo": r["periodo"], "adjudicado": r["adjudicado"], "contratos_menores": r["contratos_menores"], "con_una_sola_oferta": r["con_una_sola_oferta"],
                "repartos_texto": r["repartos"], **{k: r[k] for k in REPARTOS}, "textos": {"fuente": r["fuente"], "enlace": r["enlace"], "como_citar": r["como_citar"]}}
    if vista == "mayores":
        campos = ("importe", "importe_texto", "objeto", "organo", "empresas", "fecha_de_adjudicacion", "url")
        return {"periodo": r["periodo"], "contratos": [{c: x.get(c) for c in campos} for x in r["contratos"]], "textos": {"aviso": r["aviso"], "fuente": r["fuente"]}}
    if vista == "concesiones":
        campos = ("fecha", "beneficiario", "importe", "importe_texto", "convocatoria", "administracion", "organo", "url")
        return {"concesiones": [{c: x.get(c) for c in campos} for x in r["concesiones"]], "textos": {"fuente": r["fuente"], "aviso_legal": r["aviso_legal"]}}
    if vista == "beneficiarios":
        return {"ano": r["ano"], "beneficiarios": [{c: x[c] for c in ("beneficiario", "importe", "importe_texto")} for x in r["beneficiarios"]],
                "textos": {"fuente": r["fuente"], "aviso_legal": r["aviso_legal"], "como_citar": r["como_citar"]}}
    return {"convocatorias_por_ano": r["subvenciones"]["convocatorias_por_ano"]}


def mes_final(periodo):
    """«de diciembre de 2025 a noviembre de 2026» -> «2026-11»; None si no encaja o si no abarca 12 meses (del mes inicial al final, 11 de diferencia).
    No distingue mayúsculas y admite «setiembre»."""
    m = RE_PERIODO.fullmatch(periodo or "")
    if not m:
        return None
    ini, fin = (MESES.index(x) + 1 if x in MESES else None for x in (m[1].lower().replace("setiembre", "septiembre"), m[3].lower().replace("setiembre", "septiembre")))
    if ini is None or fin is None or (int(m[4]) * 12 + fin) - (int(m[2]) * 12 + ini) != 11:
        return None
    return f"{m[4]}-{fin:02d}"


def sin_textos(x):
    """Lo que cuenta para decidir si algo cambia: sin `textos`, `guardado` ni `recogido`."""
    if isinstance(x, dict):
        return {k: sin_textos(v) for k, v in x.items() if k not in ("textos", "guardado", "recogido")}
    if isinstance(x, list):
        return [sin_textos(v) for v in x]
    return x


def fotos(root):
    """[(AAAA-MM, datos)] por orden de ventana."""
    return [(p.stem, leer(p)) for p in sorted((root / "data" / "contratos").glob("????-??.json"))]


def ventanas(root):
    """[(día en que se guardó, AAAA-MM, foto)] por ventana, para el feed."""
    return [(f["guardado"], m, f) for m, f in fotos(root) if f.get("guardado")]


# --- página ------------------------------------------------------------------------------------------------------------

def fecha_es(iso):
    """«2026-11-25» -> «25-11-2026»; la fuente a veces solo da el mes («2026-08» -> «agosto de 2026»)."""
    partes = iso.split("-")
    if len(partes) == 2:
        return f"{MESES[int(partes[1]) - 1]} de {partes[0]}"
    return "-".join(str(int(p)) for p in reversed(partes[1:])) + f"-{partes[0]}"


def n(x):
    return f"{x:,.0f}".replace(",", ".")


def millones(x):
    return f"{x / 1e6:,.0f}".replace(",", ".")


def firmado(x):
    return ("+" if x > 0 else "−" if x < 0 else "") + n(abs(x))


def enlace(texto, url):
    return f'<a href="{escape(url)}">{escape(texto)}</a>' if url else escape(texto)


def tabla(cabeceras, filas):
    return f'<div class="tabla"><table><tr>{"".join(f"<th>{c}</th>" for c in cabeceras)}</tr>{"".join(f"<tr>{f}</tr>" for f in filas)}</table></div>'


def reparto(titulo, lista):
    filas = [f"<td>{escape(x['nombre'])}</td><td>{n(x['adjudicaciones'])}</td><td>{escape(x['importe_texto'])}</td>" for x in lista]
    return f"<h3>{titulo}</h3>" + tabla(["Nombre", "Adjudicaciones", "Importe"], filas)


def seccion_doce(d, foto={}):
    if not d:
        return f'<h2 id="doce-meses">Contratación en los últimos 12 meses</h2><p>{FALTA}</p>'
    return (f'<h2 id="doce-meses">Contratación en los últimos 12 meses ({escape(d["periodo"])})</h2>'
            f"<p>Adjudicaciones: {n(d['adjudicado']['adjudicaciones'])}, por {escape(d['adjudicado']['importe_texto'])} sin IVA. "
            f"Contratos menores: {n(d['contratos_menores']['contratos'])}, por {escape(d['contratos_menores']['importe_texto'])}. "
            f"Con una sola oferta: {escape(d['con_una_sola_oferta'])}.</p><p>{escape(d['repartos_texto'])}</p>{nota(d, foto)}"
            + reparto("Por procedimiento", d["por_procedimiento"]) + reparto("Por tipo de órgano", d["por_tipo_de_organo"]) + reparto("Por tipo de contrato", d["por_tipo_de_contrato"]))


def seccion_ventanas(fs):
    if not fs:
        return ""
    primera = fs[0][1]["doce_meses"]
    filas = []
    for i, (mes, f) in enumerate(fs):
        d = f["doce_meses"]
        if i == 0:
            dif = "<td>— (base)</td><td>—</td>"
        else:
            da = d["adjudicado"]["adjudicaciones"] - primera["adjudicado"]["adjudicaciones"]
            di = d["adjudicado"]["importe"] - primera["adjudicado"]["importe"]
            dif = f"<td>{firmado(da)}</td><td>{firmado(di / 1e6)} millones de euros</td>"
        filas.append(f"<td>{escape(d['periodo'])}</td><td>{n(d['adjudicado']['adjudicaciones'])}</td><td>{escape(d['adjudicado']['importe_texto'])}</td>"
                     f"<td>{n(d['contratos_menores']['contratos'])}</td><td>{escape(d['contratos_menores']['importe_texto'])}</td>{dif}")
    cab = ["Periodo", "Adjudicaciones", "Importe", "Contratos menores", "Importe de menores", "Diferencia de adjudicaciones con la primera foto", "Diferencia de importe con la primera foto"]
    nota = ("<p>Solo hay una foto: la tabla se irá llenando cada mes, cuando la ventana de 12 meses avance.</p>" if len(fs) == 1 else "")
    return (f'<h2 id="ventanas">Ventana a ventana</h2><p>Cada fila es una ventana móvil de 12 meses, guardada cuando se recogió. No hay forma de pedir la del 29-N: la base es la primera foto '
            f"({escape(fecha_es(fs[0][1]['guardado']))}).</p>" + nota + tabla(cab, filas))


def nota(v, foto):
    """Una vista no recogida hoy dice el día en que se recogió, si no es el de la recogida más reciente de la foto."""
    ultimo = max((x["recogido"] for x in foto.values() if isinstance(x, dict) and x.get("recogido")), default=None)
    r = (v or {}).get("recogido")
    return f"<p>Recogido el {escape(fecha_es(r))}.</p>" if r and r != ultimo else ""


def seccion_mayores(m, foto={}):
    if not m:
        return f'<h2 id="mayores">Mayores contratos</h2><p>{FALTA}</p>'
    filas = [f"<td>{escape(x['importe_texto'])}</td><td>{escape(x['objeto'])}</td><td>{escape(x['organo'])}</td><td>{escape(x.get('empresas') or '—')}</td>"
             f"<td>{escape(fecha_es(x['fecha_de_adjudicacion']))}</td><td>{enlace('Plataforma de Contratación', x['url'])}</td>" for x in m["contratos"]]
    return (f'<h2 id="mayores">Mayores contratos ({escape(m["periodo"])})</h2><p>{escape(m["textos"]["aviso"])}</p>{nota(m, foto)}'
            + tabla(["Importe", "Objeto", "Órgano", "Empresas", "Fecha de adjudicación", "Enlace oficial"], filas))


def seccion_subvenciones(conv, conc, ben, foto={}):
    out = '<h2 id="subvenciones">Subvenciones</h2>'
    sin = f"<p>{FALTA}</p>"
    if conv:
        filas = [f"<td>{c['ano']}</td><td>{n(c['total'])}</td><td>{n(c['estatales'])}</td><td>{n(c['autonomicas'])}</td><td>{n(c['locales'])}</td>" for c in conv["convocatorias_por_ano"]]
        out += "<h3>Convocatorias por año</h3>" + nota(conv, foto) + tabla(["Año", "Total", "Estatales", "Autonómicas", "Locales"], filas)
    else:
        out += "<h3>Convocatorias por año</h3>" + sin
    if conc:
        filas = [f"<td>{escape(fecha_es(x['fecha']))}</td><td>{escape(x['beneficiario'])}</td><td>{escape(x['importe_texto'])}</td><td>{escape(x['convocatoria'])}</td>"
                 f"<td>{enlace('Convocatoria', x['url'])}</td>" for x in conc["concesiones"]]
        out += "<h3>Mayores concesiones recientes</h3>" + nota(conc, foto) + tabla(["Fecha", "Beneficiario", "Importe", "Convocatoria", "Enlace oficial"], filas)
    else:
        out += "<h3>Mayores concesiones recientes</h3>" + sin
    if ben:
        filas = [f"<td>{escape(x['beneficiario'])}</td><td>{escape(x['importe_texto'])}</td>" for x in ben["beneficiarios"]]
        out += f"<h3>Mayores beneficiarios de {ben['ano']}</h3>" + nota(ben, foto) + tabla(["Beneficiario", "Importe"], filas)
    else:
        out += "<h3>Mayores beneficiarios</h3>" + sin
    return out


PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de la Plataforma de Contratación del Sector Público y de la BDNS del Ministerio de Hacienda. '
       '<a href="metodologia.html#contratos">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Contratos", "Contratos y subvenciones", PIE))


def render(fs, ultimas):
    """fs: [(mes, foto)] guardadas; ultimas: las vistas de la última foto ({} si no hay)."""
    cabecera = ("<h1>Contratos y subvenciones</h1><p>Cuánto adjudica y subvenciona el sector público, tal como lo publican la Plataforma de Contratación del Sector Público y la Base de Datos "
                "Nacional de Subvenciones. Solo importes y enlaces oficiales: no se valora ni se señala a nadie. Los importes de contratos no llevan IVA.</p>")
    if not fs:
        return PAGE.format(body=cabecera + "<p>Todavía no se han podido recoger los datos; se reintenta cada día.</p>")
    u = fs[-1][1]
    d = u.get("doce_meses")
    t = (d or {}).get("textos", {})
    fuente_c = (t.get("fuente") or {})
    ben = u.get("beneficiarios") or {}
    fuente_s = ((ben.get("textos") or {}).get("fuente") or {})
    cita = ('<h2 id="fuente">Fuentes y licencia</h2><p>Contratos: ' + (enlace(fuente_c["nombre"], fuente_c["url"]) if fuente_c else "Plataforma de Contratación del Sector Público")
            + ". Subvenciones: " + (enlace(fuente_s["nombre"], fuente_s["url"]) if fuente_s else "BDNS") + ". "
            + (f'Aviso legal de las subvenciones: <a href="{escape(ben["textos"]["aviso_legal"])}">{escape(ben["textos"]["aviso_legal"])}</a>. ' if ben.get("textos", {}).get("aviso_legal") else "")
            + "Licencia CC BY 4.0. " + escape(t.get("como_citar") or "") + f" Última foto: {escape(fecha_es(u['guardado']))}.</p>")
    return PAGE.format(body=cabecera + seccion_doce(d, u) + seccion_ventanas(fs) + seccion_mayores(u.get("mayores"), u)
                       + seccion_subvenciones(u.get("resumen"), u.get("concesiones"), u.get("beneficiarios"), u) + cita)


# --- ejecución ---------------------------------------------------------------------------------------------------------

def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    nuevas, fallos = {}, {}
    for vista, args in LLAMADAS.items():
        try:
            nuevas[vista] = {**validar(vista, call_tool("contratos_y_subvenciones", args)), "recogido": hoy.isoformat()}
        except Exception as e:
            fallos[vista] = motivo(e)
            print("fallo contratos", vista, fallos[vista])
    guardada = False
    if "doce_meses" in nuevas:
        mes = mes_final(nuevas["doce_meses"]["periodo"])
        if not mes:
            fallos["periodo"] = f"el periodo «{nuevas['doce_meses']['periodo']}» no encaja con «de <mes> de <año> a <mes> de <año>»"
        else:
            ruta = root / "data" / "contratos" / f"{mes}.json"
            existente = leer(ruta)
            # solo se conserva lo ya guardado de la MISMA ventana; nunca se hereda de otra
            foto = {"guardado": existente.get("guardado") or hoy.isoformat(), **{v: nuevas.get(v) or existente.get(v) for v in LLAMADAS}}
            foto = {k: v for k, v in foto.items() if v is not None}
            if sin_textos(foto) != sin_textos(existente):
                guardar(ruta, foto)
                guardada = True
            base = root.joinpath(*RUTA_BASE)
            if not base.exists():
                guardar(base, {"recogido": hoy.isoformat(), **foto})
    anotar(root, "contratos", {"recogida": fallos}, hoy)
    fs = fotos(root)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / PAGINA).write_text(render(fs, fs[-1][1] if fs else {}), encoding="utf-8")
    print(f"ok {hoy.isoformat()}: foto {'guardada' if guardada else 'sin cambios'}, {len(fs)} fotos, {len(fallos)} fallos, {site / PAGINA}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
