#!/usr/bin/env python3
"""Precio de la luz desde el 29-N (site/luz.html), a partir de `en_directo` con `tipo` = precio_luz_pvpc y precio_luz_mayorista.

PVPC es la tarifa regulada peninsular de los hogares; el mayorista (OMIE) no es la factura. Se pide siempre con `fecha`: sin ella el mayorista devuelve el día de mañana
si ya está publicado. Si la respuesta trae otra fecha que la pedida, es un fallo de ese día.

Guarda un fichero por día en data/luz/AAAA-MM-DD.json, desde BASE hasta hoy (Madrid), sin mañana:
  {"pvpc": {media_euros_mwh, media_centimos_kwh, mas_cara: [hora, euros_mwh], mas_barata: [hora, euros_mwh], horas: [[hora, euros_mwh], ...]}, "mayorista": {igual}}
`horas` son pares [hora, valor] en el orden de la fuente: así no se rompe con el cambio de hora (23 o 25 horas).
Incremental e idempotente: pide solo los días sin fichero o con una de las dos partes que falta (hoy, el día de la base y, de los demás pasados, hasta MAX_PETICIONES por ejecución, del más reciente al más antiguo); nunca reescribe un día completo. Una parte que falla no impide guardar la otra, y el día se
reintenta la próxima vez. Los fallos van a data/estado.json (script «luz») y no ponen el job en rojo.
Uso: python3 luz.py   (antes de feed.py)
"""
import datetime
import math
import pathlib
from html import escape

import pagina
from cunadeitor import call_tool
from legislatura import anotar, fecha_corta, guardar, leer, motivo

PAGINA = "luz.html"
BASE = "2026-11-29"  # el día de las elecciones
TIPOS = {"pvpc": "precio_luz_pvpc", "mayorista": "precio_luz_mayorista"}
NOMBRES = {"pvpc": "PVPC", "mayorista": "Mayorista (OMIE)"}
MIN_HORAS, MAX_HORAS = 23, 25
MAX_PETICIONES = 30  # a días pasados (sin contar hoy ni el día de la base), por ejecución
TOLERANCIA = 0.01  # €/MWh, por los redondeos de la fuente
PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de Red Eléctrica y OMIE. '
       '<a href="metodologia.html#luz">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Luz", "Precio de la luz desde el 29-N", PIE))
COLORES = {"pvpc": "#1a73b8", "mayorista": "#c0562b"}  # los de las gráficas del sitio (contraste >= 3 sobre blanco); el mayorista, además, discontinuo
TRAZO = {"pvpc": "", "mayorista": ' stroke-dasharray="6 3"'}


def claves(tipo):
    """Rutas (formato de contrato.formas) de lo que `validar` exige; contrato.py comprueba exactamente estas."""
    extra = ("hora_mas_cara.centimos_kwh:num", "hora_mas_barata.centimos_kwh:num") if tipo == "pvpc" else ()
    return ("fecha:str", "media_euros_mwh:num", "media_centimos_kwh:num", "hora_mas_cara.hora:str", "hora_mas_cara.euros_mwh:num", "hora_mas_barata.hora:str",
            "hora_mas_barata.euros_mwh:num", *extra, "por_horas:list", "por_horas[].hora:str", "por_horas[].euros_mwh:num")


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def validar(r, fecha):
    """Lo que se guarda de una respuesta (lista blanca); lanza si no cuadra con la fecha pedida o con sí misma."""
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    exigir(r.get("fecha") == fecha, f"la respuesta es del {r.get('fecha')!r}, no del {fecha}")
    exigir(numero(r.get("media_euros_mwh")) and numero(r.get("media_centimos_kwh")), "las medias no son numéricas")
    horas = r.get("por_horas")
    exigir(isinstance(horas, list) and MIN_HORAS <= len(horas) <= MAX_HORAS, f"las horas no son de {MIN_HORAS} a {MAX_HORAS}")
    pares = []
    for h in horas:
        exigir(isinstance(h, dict) and isinstance(h.get("hora"), str) and h["hora"].strip() and numero(h.get("euros_mwh")), "una hora está incompleta")
        pares.append([h["hora"], h["euros_mwh"]])
    valores = [v for _, v in pares]
    lo, hi = min(valores) - TOLERANCIA, max(valores) + TOLERANCIA
    exigir(lo <= r["media_euros_mwh"] <= hi, "la media no está entre el mínimo y el máximo de las horas")
    extremos = {}
    for k, destino in (("hora_mas_cara", "mas_cara"), ("hora_mas_barata", "mas_barata")):
        x = r.get(k)
        exigir(isinstance(x, dict) and isinstance(x.get("hora"), str) and numero(x.get("euros_mwh")), f"falta «{k}»")
        exigir(lo <= x["euros_mwh"] <= hi, f"«{k}» no está entre el mínimo y el máximo de las horas")
        extremos[destino] = [x["hora"], x["euros_mwh"]]
    return {"media_euros_mwh": r["media_euros_mwh"], "media_centimos_kwh": r["media_centimos_kwh"], **extremos, "horas": pares}


def pedir(tipo, fecha):
    return validar(call_tool("en_directo", {"tipo": TIPOS[tipo], "fecha": fecha}), fecha)


def dias_hasta(hoy):
    d, fin = datetime.date.fromisoformat(BASE), hoy
    while d <= fin:
        yield d.isoformat()
        d += datetime.timedelta(days=1)


def ruta(root, dia):
    return root / "data" / "luz" / f"{dia}.json"


def copias(root):
    """{día: datos} de lo guardado."""
    return {p.stem: leer(p) for p in sorted((root / "data" / "luz").glob("????-??-??.json"))}


def recoger(root, hoy):
    """Pide los días que faltan (o con una parte que falta) y los guarda; devuelve los fallos {«día tipo»: motivo}.
    Hoy y el día de la base se piden siempre; de los demás días pasados, como mucho MAX_PETICIONES por ejecución, del más reciente al más antiguo: un día que la fuente
    no publica nunca no hace crecer el coste. Lo que se queda sin pedir se retoma en la siguiente ejecución."""
    fallos, peticiones = {}, 0
    for dia in reversed(list(dias_hasta(hoy))):
        previo = leer(ruta(root, dia)) if ruta(root, dia).exists() else {}
        nuevo = dict(previo)
        for t in (t for t in TIPOS if t not in previo):
            if dia not in (hoy.isoformat(), BASE):
                if peticiones >= MAX_PETICIONES:
                    break
                peticiones += 1
            try:
                nuevo[t] = pedir(t, dia)
            except Exception as e:
                fallos[f"{dia} {t}"] = motivo(e)
                print("fallo", dia, t, fallos[f"{dia} {t}"])
        if nuevo != previo:
            guardar(ruta(root, dia), nuevo)
    return fallos


# --- página ------------------------------------------------------------------------------------------------------------

def num(x, dec=2, signo=False):
    """Coma decimal y punto de miles; el cero no lleva signo."""
    t = f"{x:+,.{dec}f}" if signo and round(x, dec) != 0 else f"{abs(x) if round(x, dec) == 0 else x:,.{dec}f}"
    return t.replace(",", "\0").replace(".", ",").replace("\0", ".")


def dm(dia):
    return f"{int(dia[8:])}-{int(dia[5:7])}"


def porcentaje(ahora, base):
    """(« , +2,1 %» dentro del paréntesis, aviso tras él): sin porcentaje si el precio de la base no es positivo."""
    if base > 0:
        return f", {num((ahora - base) / base * 100, 1, True)} %", ""
    return "", " (sin porcentaje: el precio de la base no es positivo)"


def resumen(dias):
    out = ""
    for t in TIPOS:
        con = sorted(d for d, v in dias.items() if t in v)
        nombre = NOMBRES[t]
        if not con:
            out += f"<li><strong>{escape(nombre)}</strong>: sin dato.</li>"
            continue
        ult = con[-1]
        a = dias[ult][t]
        txt = f"<strong>{escape(nombre)}</strong>, {fecha_corta(ult)}: {num(a['media_centimos_kwh'])} c€/kWh ({num(a['media_euros_mwh'])} €/MWh)"
        b = dias.get(BASE, {}).get(t)
        if not b:
            txt += f". No hay dato del {fecha_corta(BASE)} con el que compararlo."
        elif ult == BASE:
            txt += f", el día de la base."
        else:
            d_c, d_m = round(a["media_centimos_kwh"] - b["media_centimos_kwh"], 2), round(a["media_euros_mwh"] - b["media_euros_mwh"], 2)
            frase = f"igual que el {fecha_corta(BASE)}" if d_m == 0 else f"{'más alto' if d_m > 0 else 'más bajo'} que el {fecha_corta(BASE)}"  # por la diferencia que se muestra
            pct, sin_pct = porcentaje(a["media_euros_mwh"], b["media_euros_mwh"])
            txt += (f" frente a {num(b['media_centimos_kwh'])} c€/kWh ({num(b['media_euros_mwh'])} €/MWh) el {fecha_corta(BASE)}: "
                    f"{num(d_c, 2, True)} c€/kWh ({num(d_m, 2, True)} €/MWh{pct}){sin_pct}; {frase}.")
        out += f"<li>{txt}</li>"
    return out


def escala(lo, hi, a, b):
    return lambda v: round(a + (b - a) * ((v - lo) / (hi - lo) if hi > lo else .5), 1)


def ticks_redondos(lo, hi, n=5):
    """(valores, decimales): unos 5 valores redondos (1, 2 o 5 por una potencia de 10) que cubren de `lo` a `hi`."""
    if hi <= lo:
        lo, hi = lo - 1, hi + 1
    crudo = (hi - lo) / (n - 1)
    pot = 10 ** math.floor(math.log10(crudo))
    paso = next(m * pot for m in (1, 2, 5, 10) if m * pot >= crudo)
    ini = math.floor(lo / paso + 1e-9)
    fin = math.ceil(hi / paso - 1e-9)
    dec = max(0, -math.floor(math.log10(paso) + 1e-9))
    return [round(i * paso, 10) for i in range(ini, fin + 1)], dec


def union_horas(listas):
    """Las horas de todas las series en orden, sin repetir: cada hora es (texto, nº de veces vista en su serie), para que la hora repetida del cambio de hora siga siendo una por serie."""
    union = []
    for horas in listas:
        vistas, anterior = {}, None
        for h in horas:
            vistas[h] = vistas.get(h, 0) + 1
            k = (h, vistas[h])
            if k not in union:
                union.insert(0 if anterior is None else union.index(anterior) + 1, k)
            anterior = k
    return union


def grafica(titulo, descripcion, id_, series, xs, etiquetas_x, base_x=None, unidad="", ancho=640, alto=260):
    """SVG en línea sin JS. series: {tipo: [(x, valor)]} con x ya normalizado en 0..1; xs/etiquetas_x: posición (0..1) y texto de las marcas del eje horizontal."""
    ml, mr, mt, mb = 56, 12, 24, 34
    vals = [v for pts in series.values() for _, v in pts]
    marcas, dec = ticks_redondos(min(vals), max(vals))
    lo, hi = marcas[0], marcas[-1]
    px = lambda x: round(ml + (ancho - ml - mr) * x, 1)
    py = escala(lo, hi, alto - mb, mt)
    out = f'<title id="{id_}-t">{escape(titulo)}</title><desc id="{id_}-d">{escape(descripcion)}</desc>'
    for v in marcas:  # valores redondos del eje vertical
        out += (f'<line x1="{ml}" x2="{ancho - mr}" y1="{py(v)}" y2="{py(v)}" stroke="#ddd"/>'
                f'<text x="{ml - 4}" y="{py(v) + 3}" text-anchor="end" font-size="10" fill="#555">{escape(num(v, dec))}</text>')
    for x, t in zip(xs, etiquetas_x):
        out += (f'<line x1="{px(x)}" x2="{px(x)}" y1="{alto - mb}" y2="{alto - mb + 4}" stroke="#555"/>'
                f'<text x="{px(x)}" y="{alto - mb + 16}" text-anchor="middle" font-size="10" fill="#555">{escape(t)}</text>')
    out += f'<line x1="{ml}" x2="{ml}" y1="{mt}" y2="{alto - mb}" stroke="#555"/><line x1="{ml}" x2="{ancho - mr}" y1="{alto - mb}" y2="{alto - mb}" stroke="#555"/>'
    if base_x is not None:
        out += (f'<line x1="{px(base_x)}" x2="{px(base_x)}" y1="{mt}" y2="{alto - mb}" stroke="#555" stroke-width="1.5" stroke-dasharray="2 3"/>'
                f'<text x="{px(base_x) + 4}" y="{alto - mb - 6}" font-size="10" fill="#555">29-N</text>')
    for t, pts in series.items():
        if len(pts) > 1:
            out += (f'<polyline points="{" ".join(f"{px(x)},{py(v)}" for x, v in pts)}" fill="none" stroke="{COLORES[t]}" stroke-width="2"{TRAZO[t]}/>')
        elif pts:
            out += f'<circle cx="{px(pts[0][0])}" cy="{py(pts[0][1])}" r="3" fill="{COLORES[t]}"/>'
    out += f'<text x="2" y="10" font-size="10" fill="#555">{escape(unidad)}</text>'
    return (f'<svg role="img" aria-labelledby="{id_}-t {id_}-d" viewBox="0 0 {ancho} {alto}" width="100%" style="max-width:{ancho}px" font-family="sans-serif">{out}</svg>')


def leyenda(tipos):
    return ("<ul>" + "".join(
        f'<li><svg width="36" height="8" aria-hidden="true"><line x1="0" x2="36" y1="4" y2="4" stroke="{COLORES[t]}" stroke-width="2"{TRAZO[t]}/></svg> '
        f"{escape(NOMBRES[t])}{' (línea discontinua)' if TRAZO[t] else ' (línea continua)'}</li>" for t in tipos) + "</ul>")


def grafica_diaria(dias):
    con = sorted(d for d in dias if any(t in dias[d] for t in TIPOS))
    if not con:
        return ""
    d0 = datetime.date.fromisoformat(BASE)
    total = max((datetime.date.fromisoformat(con[-1]) - d0).days, 1)
    pos = lambda d: (datetime.date.fromisoformat(d) - d0).days / total
    series = {t: [(pos(d), dias[d][t]["media_centimos_kwh"]) for d in con if t in dias[d]] for t in TIPOS}
    series = {t: p for t, p in series.items() if p}
    marcas = sorted({0, *(round(total * i / 4) for i in range(1, 5))})
    ejes = [(m / total, dm((d0 + datetime.timedelta(days=m)).isoformat())) for m in marcas]
    desc = "; ".join(f"{NOMBRES[t]}: de {num(p[0][1])} c€/kWh a {num(p[-1][1])} c€/kWh" for t, p in series.items())
    svg = grafica("Precio medio diario de la luz desde el 29-N", f"Media diaria en c€/kWh desde el {fecha_corta(BASE)} hasta el {fecha_corta(con[-1])}. {desc}. "
                  "Los mismos datos están en la tabla de debajo.", "g-diaria", series, [x for x, _ in ejes], [t for _, t in ejes], 0.0, "c€/kWh")
    return ('<h2 id="diaria">Precio medio diario</h2><p>Media de cada día en c€/kWh; la línea vertical marca el 29-N. Los mismos datos están en la tabla de debajo.</p>'
            + leyenda(series) + svg)


MARCAS_HORA = ("00:00", "06:00", "12:00", "18:00", "23:00")


def grafica_horas(dias):
    con = sorted(d for d in dias if any(t in dias[d] for t in TIPOS))
    if not con:
        return ""
    ult = con[-1]
    tipos = [t for t in TIPOS if t in dias[ult]]
    union = union_horas([[h for h, _ in dias[ult][t]["horas"]] for t in tipos])
    pos = {k: i / max(len(union) - 1, 1) for i, k in enumerate(union)}
    series, textos, valores = {}, "", {}
    for t in tipos:
        v, vistas = dias[ult][t], {}
        series[t] = []
        for h, val in v["horas"]:
            vistas[h] = vistas.get(h, 0) + 1
            series[t].append((pos[(h, vistas[h])], val))
            valores.setdefault((h, vistas[h]), {})[t] = val
        textos += (f"<li><strong>{escape(NOMBRES[t])}</strong>: la hora más barata es {escape(v['mas_barata'][0])} ({num(v['mas_barata'][1])} €/MWh) y la más cara "
                   f"{escape(v['mas_cara'][0])} ({num(v['mas_cara'][1])} €/MWh).</li>")
    marcas = [(pos[(h, 1)], h) for h in MARCAS_HORA if (h, 1) in pos]
    desc = f"Precio por hora del {fecha_corta(ult)} en €/MWh. " + " ".join(
        f"{NOMBRES[t]}: entre {num(min(v for _, v in dias[ult][t]['horas']))} y {num(max(v for _, v in dias[ult][t]['horas']))} €/MWh." for t in series)
    svg = grafica(f"Precio de la luz hora a hora, {fecha_corta(ult)}", desc, "g-horas", series, [x for x, _ in marcas], [h for _, h in marcas], None, "€/MWh")
    filas = "".join(f"<tr><td>{escape(k[0])}</td>" + "".join(f"<td>{num(valores[k][t]) if t in valores[k] else 'sin dato'}</td>" for t in TIPOS) + "</tr>" for k in union)
    cab = "".join(f"<th>{escape(NOMBRES[t])} (€/MWh)</th>" for t in TIPOS)
    alternativa = (f'<details><summary>Ver los datos hora a hora</summary><div class="tabla"><table><tr><th>Hora</th>{cab}</tr>{filas}</table></div></details>')
    return (f'<h2 id="horas">Hora a hora, {fecha_corta(ult)}</h2>' + leyenda(series) + svg + f"<ul>{textos}</ul>" + alternativa)


def tabla(dias, hoy):
    filas = ""
    for d in reversed(list(dias_hasta(hoy))):
        v = dias.get(d, {})
        p, m = v.get("pvpc"), v.get("mayorista")
        filas += (f"<tr><th>{fecha_corta(d)}</th><td>{num(p['media_centimos_kwh']) if p else 'sin dato'}</td>"
                  f"<td>{escape(p['mas_barata'][0]) if p else 'sin dato'}</td><td>{escape(p['mas_cara'][0]) if p else 'sin dato'}</td>"
                  f"<td>{num(m['media_euros_mwh']) if m else 'sin dato'}</td></tr>")
    return ('<h2 id="tabla">Datos por día</h2><div class="tabla"><table><tr><th>Fecha</th><th>PVPC media (c€/kWh)</th><th>Hora más barata (PVPC)</th>'
            f"<th>Hora más cara (PVPC)</th><th>Mayorista media (€/MWh)</th></tr>{filas}</table></div>")


def render(dias, hoy):
    cab = ("<h1>Precio de la luz desde el 29-N</h1>"
           "<p class=\"aviso\">PVPC es la tarifa regulada peninsular de los hogares: aquí, el precio medio del día con todos los términos que da la fuente. "
           "El precio mayorista (OMIE) es el de la electricidad en el mercado, no la factura. Los días sin dato salen como «sin dato».</p>")
    if not dias:
        return PAGE.format(body=cab + "<p>Todavía no hay datos recogidos.</p>")
    return PAGE.format(body=cab + f'<h2 id="resumen">Último día frente al {fecha_corta(BASE)}</h2><ul>{resumen(dias)}</ul>'
                       + grafica_diaria(dias) + grafica_horas(dias) + tabla(dias, hoy))


def generar(root, hoy=None):
    hoy = hoy or pagina.hoy_madrid()
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / PAGINA).write_text(render(copias(root), hoy), encoding="utf-8")
    return site / PAGINA


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or pagina.hoy_madrid()
    fallos = recoger(root, hoy)
    anotar(root, "luz", {"recogida": fallos}, hoy)
    destino = generar(root, hoy)
    print(f"ok {hoy.isoformat()}: {len(fallos)} fallos, {destino}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
