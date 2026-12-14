#!/usr/bin/env python3
"""Verifica declaraciones con comprobar_cifras y publica el histórico por persona.

Cada declaración es un JSON en declaraciones/ (ver declaraciones/README.md):
  {"persona", "fecha", "fuente", "texto", "cifras": [...como pide comprobar_cifras...],
   "afirmaciones": [{"tipo": "votacion"|"ley", ...}]}
El resultado se guarda una sola vez en resultados/ (es un cotejo con los datos de esa
fecha, no cambia) y se generan site/verificaciones/<id>.html y su índice.
Uso: python3 verificar.py
"""
import json
import pathlib
import re
import unicodedata
from collections import defaultdict
from html import escape

from cunadeitor import call_tool

UNIDADES = re.compile(r"\b(miles de millones|mil millones|billones|billón|billon|millones|millón|millon|miles|mil)\b")
FACTOR = {"miles de millones": 1e9, "mil millones": 1e9, "billones": 1e12, "billón": 1e12, "billon": 1e12,
          "millones": 1e6, "millón": 1e6, "millon": 1e6, "miles": 1e3, "mil": 1e3}
TOLERANCIA = {"exacta": 0.01, "aproximada": 0.05}


def escala(unidad):
    m = UNIDADES.search((unidad or "").lower())
    return FACTOR[m.group(1)] if m else 1


def redondeo(v):
    """Media unidad de la última cifra que se dice: 20 → 0,5; 0,8 → 0,05."""
    dec = str(v).split(".")[1].rstrip("0") if "." in str(v) else ""
    return 0.5 * 10 ** -len(dec)


def cumple(actual, dicho, matiz, tol):
    if matiz == "mas_de":
        return actual > dicho
    if matiz == "menos_de":
        return actual < dicho
    return abs(actual - dicho) <= tol


def contraste_actual(cifra, resultado):
    """Para 'no_comprobable': ¿la cifra encaja con el dato de hoy? None si no se puede saber."""
    if resultado.get("veredicto") != "no_comprobable" or "valor" not in cifra:
        return None
    matiz, tipo = cifra.get("matiz", "exacta"), cifra.get("tipo", "nivel")
    if tipo == "nivel":
        actual = (resultado.get("dato_actual") or {}).get("valor")
        if actual is None:
            return None
        actual *= escala((resultado.get("dato") or {}).get("unidad"))
        return cumple(actual, cifra["valor"] * escala(cifra.get("unidad")), matiz,
                      TOLERANCIA.get(matiz, 0) * abs(actual))
    cambio = resultado.get("variacion_actual")
    if tipo != "variacion" or not cambio:
        return None
    actual = cambio["diferencia"] if "punto" in (cifra.get("unidad") or "") else cambio["diferencia_pct"]
    if cifra.get("sentido") == "baja":
        actual = -actual
    v = cifra["valor"]
    return cumple(actual, v, matiz, max(redondeo(v), 0.1 * abs(v)) if matiz == "aproximada" else redondeo(v))


def periodo_desde(desde, periodo_actual):
    """'2020', '2020-T1', '2020-03' tal cual; 'hace N años' / 'en un año' relativo al dato actual."""
    if desde and re.fullmatch(r"\d{4}(-(T\d|Q\d|\d{2}))?", desde):
        return desde.replace("Q", "T")
    m = re.search(r"(?:hace|en) (un|\d+) años?", desde or "")
    if not m or not periodo_actual:
        return None
    n = 1 if m.group(1) == "un" else int(m.group(1))
    return str(int(periodo_actual[:4]) - n) + periodo_actual[4:].replace("Q", "T")


def anadir_variacion_actual(cifra, r):
    """Variación no comprobable en su fecha: guarda el cambio con el dato de hoy para el contraste orientativo."""
    dato = r.get("dato") or {}
    # shortcut: consultar_indicador solo da series de España; para otros lugares, buscar la serie por territorio
    if r.get("veredicto") != "no_comprobable" or cifra.get("tipo") != "variacion" or not dato.get("id") \
            or dato.get("lugar", "España") != "España":
        return
    desde = periodo_desde(cifra.get("desde"), (r.get("dato_actual") or {}).get("periodo"))
    if desde:
        cambio = call_tool("consultar_indicador", {"indicador": dato["id"], "desde": desde}).get("cambio_en_el_intervalo")
        if cambio:
            r["variacion_actual"] = cambio


def norm(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()


def verificar_votacion(a):
    filtros = {k: a[k] for k in ("consulta", "desde", "hasta", "resultado") if k in a}
    if "tipo_votacion" in a:  # "tipo" ya es el de la afirmación
        filtros["tipo"] = a["tipo_votacion"]
    r = call_tool("buscar_votaciones", {**filtros, "limite": 5})
    vs = r.get("votaciones", [])
    votos = [{"id": v["id"], "fecha": v["fecha"], "asunto": v["asunto"], "resultado": v.get("resultado"),
              "voto": v.get("voto_de_cada_grupo", {}).get(a["grupo"].upper()),
              "documento_oficial": v.get("documento_oficial")} for v in vs]
    if not vs:
        veredicto, expl = "no_comprobable", "No se ha encontrado ninguna votación con esa búsqueda."
    elif r.get("encontradas", len(vs)) > len(vs):
        veredicto, expl = "no_comprobable", f"Hay {r['encontradas']} votaciones: acota la consulta (número de la norma o fechas)."
    else:
        aciertos = [norm(v["voto"]) == norm(a["voto"]) for v in votos]
        veredicto = "coincide" if all(aciertos) else "no_coincide" if not any(aciertos) else "no_comprobable"
        expl = "; ".join(f"{v['fecha']}: {a['grupo']} votó «{v['voto']}» ({v['asunto'][:90]})" for v in votos)
    return {"cita": a["cita"], "veredicto": veredicto, "explicacion": expl, "votaciones": votos, "enlace": r.get("enlace")}


def verificar_ley(a):
    # El veredicto lo fija quien revisa, leyendo la evidencia: se escribe en la declaración.
    return {"cita": a["cita"], "evidencia": call_tool("consultar_ley", {"ley": a["ley"]})}


def verificar_afirmaciones(decl):
    return [verificar_votacion(a) if a["tipo"] == "votacion" else verificar_ley(a) for a in decl.get("afirmaciones", [])]


def verificar(decl):
    res = {"cifras": []}
    if decl.get("cifras"):
        res = call_tool("comprobar_cifras", {"fecha_del_texto": decl["fecha"], "cifras": decl["cifras"]})
        for c, r in zip(decl["cifras"], res["cifras"]):
            anadir_variacion_actual(c, r)
    res["afirmaciones"] = verificar_afirmaciones(decl)
    return res


def veredicto_afirmacion(a, r):
    """La declaración puede fijar (o corregir) el veredicto; si no, el calculado; si no, pendiente."""
    return a.get("veredicto") or r.get("veredicto") or "no_comprobable", \
        a.get("explicacion") or r.get("explicacion") or "Pendiente de revisar con el texto de la norma."


def recuento(decl, res):
    total = defaultdict(int)
    for k, n in res.get("recuento", {}).items():
        total[k] += n
    for a, r in zip(decl.get("afirmaciones", []), res.get("afirmaciones", [])):
        total[veredicto_afirmacion(a, r)[0]] += 1
    return total


def fila(cifra, r):
    veredicto = escape(r.get("veredicto_texto", r.get("veredicto", "?")))
    c = contraste_actual(cifra, r)
    if c is not None:
        veredicto += f" <small>(con el dato actual {'encaja' if c else 'no encaja'}; orientativo)</small>"
    dato = ((r.get("nuestro_dato") or r.get("dato_actual") or {}).get("texto", "") if "variacion_actual" not in r
            else r["variacion_actual"]["texto"])
    enlace = r.get("enlace")
    dato_html = f'<a href="{escape(enlace)}">{escape(dato)}</a>' if enlace else escape(dato)
    return (f"<tr><td>«{escape(r['cita'])}»</td><td class=\"{escape(r.get('veredicto', ''))}\">{veredicto}</td>"
            f"<td>{dato_html}</td><td>{escape(r.get('explicacion', ''))}</td></tr>")


PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
.coincide{{color:#060}}.no_coincide{{color:#a00}}.no_comprobable{{color:#666}}</style>
</head><body><nav><a href="../">Inicio</a></nav>
{body}
<footer><p>Cotejo con <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). Cada veredicto es sobre una cifra o un hecho,
no sobre si la persona miente. <a href="index.html">Todas las verificaciones</a> · <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a></p></footer></body></html>
"""


def fila_afirmacion(a, r):
    veredicto, expl = veredicto_afirmacion(a, r)
    ev = r.get("evidencia")
    if ev:
        dato = (f'<a href="{escape(ev.get("enlace", ""))}">{escape(ev.get("titulo", ""))}</a> '
                f'({escape(ev.get("estado", ""))}, en vigor desde {escape(str(ev.get("en_vigor_desde", "")))}). '
                f'<a href="{escape(ev.get("texto_oficial", ""))}">Texto en el BOE</a>')
    else:
        dato = "<br>".join(f'<a href="{escape(v.get("documento_oficial") or "")}">{escape(v["fecha"])}</a>: '
                           f'{escape(a["grupo"])} «{escape(v["voto"] or "?")}»' for v in r.get("votaciones", []))
    return (f"<tr><td>«{escape(a['cita'])}»</td><td class=\"{escape(veredicto)}\">{escape(veredicto.replace('_', ' '))}</td>"
            f"<td>{dato}</td><td>{escape(expl)}</td></tr>")


def render_decl(decl, res):
    filas = "".join(fila(c, r) for c, r in zip(decl.get("cifras", []), res["cifras"]))
    filas += "".join(fila_afirmacion(a, r) for a, r in zip(decl.get("afirmaciones", []), res.get("afirmaciones", [])))
    fuente = f'<a href="{escape(decl["fuente"])}">fuente</a>' if decl.get("fuente") else ""
    body = (f"<h1>{escape(decl['persona'])}, {escape(decl['fecha'])}</h1>"
            f"<blockquote>{escape(decl.get('texto', ''))}</blockquote><p>{fuente}</p>"
            f"<table><tr><th>Cita</th><th>Veredicto</th><th>Dato oficial</th><th>Explicación</th></tr>{filas}</table>")
    return PAGE.format(title=f"{decl['persona']} · {decl['fecha']}", body=body)


def render_index(items):
    por_persona = defaultdict(list)
    for id_, decl, res in items:
        por_persona[decl["persona"]].append((id_, decl, res))
    body = "<h1>Verificaciones</h1>"
    for persona, ds in sorted(por_persona.items()):
        total = defaultdict(int)
        for _, decl, res in ds:
            for k, n in recuento(decl, res).items():
                total[k] += n
        resumen = ", ".join(f"{k.replace('_', ' ')}: {n}" for k, n in sorted(total.items()))
        body += f"<h2>{escape(persona)}</h2><p>{escape(resumen)}</p><ul>"
        body += "".join(f'<li><a href="{escape(id_)}.html">{escape(d["fecha"])}</a>: {escape(d.get("texto", "")[:120])}</li>'
                        for id_, d, _ in sorted(ds, key=lambda x: x[1]["fecha"], reverse=True))
        body += "</ul>"
    return PAGE.format(title="Verificaciones", body=body)


def main(root=pathlib.Path(".")):
    (root / "resultados").mkdir(exist_ok=True)
    out = root / "site" / "verificaciones"
    out.mkdir(parents=True, exist_ok=True)
    items = []
    for f in sorted((root / "declaraciones").glob("*.json")):
        decl = json.loads(f.read_text())
        rf = root / "resultados" / f.name
        if not rf.exists():
            rf.write_text(json.dumps(verificar(decl), ensure_ascii=False, indent=1))
            print("verificada", f.name)
        res = json.loads(rf.read_text())
        if decl.get("afirmaciones") and "afirmaciones" not in res:  # declaración ampliada después de verificarla
            res["afirmaciones"] = verificar_afirmaciones(decl)
            rf.write_text(json.dumps(res, ensure_ascii=False, indent=1))
            print("afirmaciones verificadas", f.name)
        (out / f"{f.stem}.html").write_text(render_decl(decl, res))
        items.append((f.stem, decl, res))
    (out / "index.html").write_text(render_index(items))
    print(f"ok: {len(items)} declaraciones en {out}")


if __name__ == "__main__":
    main()
