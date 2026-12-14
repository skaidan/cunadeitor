#!/usr/bin/env python3
"""Seguimiento de promesas electorales (ver promesas/README.md) y site/promesas/index.html.

Las de tipo `indicador` se calculan sin llamadas: línea base (data/legislatura/linea-base.json)
frente al último data/AAAA-MM-DD/indicadores.json. Las de tipo `ley` piden `buscar_leyes` desde el 29-N
y guardan las normas halladas en data/AAAA-MM-DD/promesas.json como evidencia; el veredicto lo pone
quien revisa. Las de tipo `otra` solo llevan veredicto manual.
Uso: python3 promesas.py
"""
import datetime
import json
import pathlib
import sys
from collections import Counter, defaultdict
from html import escape

from cunadeitor import call_tool
from legislatura import BASE_DIA, guardar, leer, motivo

TIPOS = ("indicador", "ley", "otra")
SENTIDOS = ("sube", "baja", "alcanzar")
ESTADOS = [("cumplida", "cumplida"), ("en_camino", "en camino"), ("sin_avance", "sin avance"), ("en_contra", "en contra"),
           ("vencida", "vencida"), ("sin_datos", "sin datos"), ("pendiente", "pendiente de revisar")]

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Promesas electorales</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
article{{border-top:1px solid #ccc;padding:.5rem 0}}blockquote{{margin:.3rem 0;color:#333}}
.cumplida,.en_camino{{color:#060}}.en_contra,.vencida{{color:#a00}}.sin_avance,.sin_datos,.pendiente{{color:#666}}</style>
</head><body><nav><a href="../">Inicio</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). El estado de las promesas con indicador es
un cálculo sobre la línea base del 29-11-2026 y no atribuye el resultado a nadie. <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a></p></footer></body></html>
"""


def estado_indicador(base, actual, obj, hoy):
    """Pura. Devuelve (estado, progreso): progreso = fracción del camino de la línea base al objetivo (None si no hay)."""
    if base is None or actual is None:
        return "sin_datos", None
    valor, sentido = obj["valor"], obj["sentido"]
    if sentido == "sube":
        cumplida, d = actual >= valor, 1
    elif sentido == "baja":
        cumplida, d = actual <= valor, -1
    else:  # alcanzar: se cumple al llegar al valor desde el lado en que se empezó
        d = 1 if valor >= base else -1
        cumplida = d * (actual - valor) >= 0
    if cumplida:
        return "cumplida", 1.0
    recorrido = abs(valor - base)
    progreso = d * (actual - base) / recorrido if recorrido else None
    if obj.get("fecha_limite") and obj["fecha_limite"] < hoy:
        return "vencida", progreso
    if progreso is None or progreso < 0:
        return "en_contra", progreso
    return ("en_camino" if progreso > 0 else "sin_avance"), progreso


def estado(p, base, actual, hoy):
    """(estado, progreso). El veredicto escrito a mano sustituye al calculado."""
    if p["tipo"] == "indicador":
        calc, progreso = estado_indicador((base.get(p["indicador"]) or {}).get("valor"),
                                          (actual.get(p["indicador"]) or {}).get("valor"), p["objetivo"], hoy)
    else:
        calc, progreso = "pendiente", None
    return p.get("veredicto") or calc, progreso


def validar(p):
    """Lista de problemas de una promesa (vacía si es válida)."""
    if not isinstance(p, dict):
        return ["no es un objeto JSON"]
    falta = [k for k in ("partido", "fuente", "cita", "fecha", "tipo") if k not in p]
    if p.get("tipo") not in TIPOS:
        return falta + ["tipo (indicador|ley|otra)"]
    if p["tipo"] == "ley" and "consulta" not in p:
        falta.append("consulta")
    if p["tipo"] == "indicador":
        falta += [k for k in ("indicador", "objetivo") if k not in p]
        o = p.get("objetivo")
        if isinstance(o, dict):
            v = o.get("valor")
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                falta.append("objetivo.valor numérico")
            if o.get("sentido") not in SENTIDOS:
                falta.append("objetivo.sentido (sube|baja|alcanzar)")
        elif "objetivo" in p:
            falta.append("objetivo (objeto con valor y sentido)")
    return [f"faltan o son inválidos: {', '.join(falta)}"] if falta else []


def cargar(directorio):
    """Las promesas inválidas se saltan con un aviso en stderr: una sola no impide generar la página."""
    out = []
    for f in sorted(directorio.glob("*.json")):
        try:
            p = json.loads(f.read_text())
        except ValueError as e:
            print(f"aviso: {f.name} se salta: JSON mal formado ({e})", file=sys.stderr)
            continue
        problemas = validar(p)
        if problemas:
            print(f"aviso: {f.name} se salta: {problemas[0]}", file=sys.stderr)
            continue
        out.append((f.stem, p))
    return out


def evidencia_ley(consulta):
    r = call_tool("buscar_leyes", {"desde": BASE_DIA, "consulta": consulta, "limite": 10})
    return {"encontradas": r["encontradas"], "normas": [{k: n.get(k) for k in ("titulo", "fecha", "enlace")} for n in r["leyes"]]}


def pct(x):
    return f"{x * 100:.0f} %".replace(".", ",")


def render_promesa(p, est, progreso, base, actual, evid):
    cuerpo = (f"<blockquote>«{escape(p['cita'])}»</blockquote><p>{escape(p['partido'])}, {escape(p['fecha'])}. "
              f"<a href=\"{escape(p['fuente'])}\">Fuente</a>. Estado: <strong class=\"{escape(est)}\">{escape(est.replace('_', ' '))}</strong></p>")
    if p["tipo"] == "indicador":
        o, i = p["objetivo"], p["indicador"]
        b, a = (base.get(i) or {}), (actual.get(i) or {})
        limite = f" antes del {escape(o['fecha_limite'])}" if o.get("fecha_limite") else ""
        cuerpo += (f"<p>Indicador <code>{escape(i)}</code>: objetivo «{escape(o['sentido'])}» hasta {escape(str(o['valor']))}{limite}. "
                   f"Línea base: {escape(b.get('texto', 'sin datos'))}; ahora: {escape(a.get('texto', 'sin datos'))}."
                   f"{(' Progreso: ' + pct(progreso) + '.') if progreso is not None else ''}</p>")
    elif p["tipo"] == "ley" and evid is not None:
        lista = "".join(f'<li>{escape(n["fecha"] or "")} · <a href="{escape(n["enlace"] or "")}">{escape(n["titulo"])}</a></li>' for n in evid["normas"])
        cuerpo += (f"<p>Normas halladas desde el {BASE_DIA} con «{escape(p['consulta'])}»: {evid['encontradas']}. "
                   f"Son evidencia, no veredicto.</p><ul>{lista}</ul>")
    if p.get("explicacion"):
        cuerpo += f"<p>{escape(p['explicacion'])}</p>"
    return f"<article>{cuerpo}</article>"


def render_index(promesas, base, actual, evidencias, hoy):
    if not promesas:
        return PAGE.format(body="<h1>Promesas electorales</h1><p>Todavía no hay promesas registradas.</p>")
    calc = [(id_, p, *estado(p, base, actual, hoy)) for id_, p in promesas]
    por_partido = defaultdict(list)
    for c in calc:
        por_partido[c[1]["partido"]].append(c)

    def recuento(cs):
        n = Counter(c[2] for c in cs)
        return " · ".join(f"{label}: {n[k]}" for k, label in ESTADOS if n[k]) or "ninguna"
    body = f"<h1>Promesas electorales</h1><p>Total: {len(calc)}. {escape(recuento(calc))}</p>"
    for partido, cs in sorted(por_partido.items()):
        body += f"<h2>{escape(partido)}</h2><p>{escape(recuento(cs))}</p>"
        body += "".join(render_promesa(p, e, pr, base, actual, evidencias.get(id_)) for id_, p, e, pr in cs)
    return PAGE.format(body=body)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today().isoformat()
    promesas = cargar(root / "promesas")
    base = leer(root / "data" / "legislatura" / "linea-base.json")
    copias = sorted((root / "data").glob("????-??-??/indicadores.json"))
    actual = leer(copias[-1]) if copias else {}
    path = root / "data" / hoy / "promesas.json"
    evidencias, fallos = leer(path), {}
    for id_, p in promesas:
        if p["tipo"] == "ley" and id_ not in evidencias:
            try:
                evidencias[id_] = evidencia_ley(p["consulta"])
                guardar(path, evidencias)
            except Exception as e:  # se reintenta en la siguiente ejecución
                fallos[id_] = motivo(e)
                print("fallo", id_, fallos[id_])
    out = root / "site" / "promesas"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(render_index(promesas, base, actual, evidencias, hoy))
    print(f"ok {hoy}: {len(promesas)} promesas, {len(fallos)} fallos, {out}")
    return fallos


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
