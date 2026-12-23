#!/usr/bin/env python3
"""Parlamento Europeo (site/europeo.html), a partir de `parlamento_europeo`: qué votó cada partido español en las votaciones finales del Pleno, con un recuento por partido.

  Resumen:     cada día pide `{}` y guarda data/europeo/resumen/AAAA-MM-DD.json solo si cambia lo mostrado (lista blanca de claves; sin enlaces ni textos de ayuda).
               De los eurodiputados solo se guardan nombre, partido, grupo, desde y ficha oficial: NO el porcentaje individual de votos (`voto_en`), que no hace falta
               para el recuento por partido.
  Votaciones:  un fichero por día de Pleno en data/europeo/votaciones/AAAA-MM-DD.json, incremental. La primera vez, y siempre que lo guardado no sume las
               `votaciones_finales` del resumen, recoge todo el periodo por meses (la herramienta devuelve 50 como mucho: si un tramo viene recortado, se parte por la mitad
               hasta llegar a un día; un día que aun así no cabe es un fallo anotado y no se guarda). Después pide desde el último día guardado. Solo reescribe lo que cambia.
Solo recuentos: ni colores de voto ni orden por resultado; los partidos van en el orden de la fuente (por escaños).
Un fallo se anota en data/estado.json (script «europeo») y no pone el job en rojo. Uso: python3 europeo.py   (antes de feed.py)
"""
import datetime
import pathlib
import re
from html import escape

import pagina
from contratos import RespuestaInvalida, comprobar_clave, exigir, sin_textos, tabla
from cunadeitor import call_tool
from legislatura import anotar, fecha_corta, guardar, leer, motivo, slug

PAGINA = "europeo.html"
MAX_PETICION = 50  # votaciones por petición (el máximo de `limite`)
MAX_ULTIMAS = 30  # votaciones que muestra la página
INICIO = "2024-07-16"  # la 10.ª legislatura; si el resumen dice otro, manda el resumen
RE_FECHA = re.compile(r"\d{4}-\d{2}-\d{2}")
RE_PERIODO = re.compile(r"(\d{4}-\d{2}-\d{2}) a (\d{4}-\d{2}-\d{2})")
VOTOS = {"sí": "si", "no": "no", "abstención": "abstencion", "dividido": "dividido", "no votó": "no_voto"}
RUTA_REVISION = ("data", "europeo", "revision.json")
LLAMADA_RESUMEN = {}
LLAMADA_VOTACIONES = {"ver": "votaciones", "limite": MAX_PETICION}

# Las claves que exigen `validar_resumen` y `validar_votaciones`; contrato.py comprueba exactamente estas (con `contrato.formas`), para que no diverjan.
CLAVES_RESUMEN = ("legislatura:str", "periodo_con_datos:str", "eurodiputados_espanoles:int", "votaciones_finales:int", "aprobadas:int", "rechazadas:int",
                  "partidos:list", "partidos[].partido:str", "partidos[].nombre:str", "partidos[].escanos:int", "partidos[].grupo_del_parlamento:str",
                  "partidos[].votaciones:int", "partidos[].votaciones_con_escano:int", "partidos[].no_voto_en:int", "partidos[].si:str", "partidos[].no:str",
                  "partidos[].abstencion:str", "partidos[].dividido:str?", "partidos[].con_el_resultado:str", "partidos[].coincide_con:dict",
                  "eurodiputados:list", "eurodiputados[].nombre:str", "eurodiputados[].partido:str", "eurodiputados[].grupo:str", "eurodiputados[].desde:str",
                  "eurodiputados[].ficha_oficial:str?", "como_leer_el_voto:str", "fuente.nombre:str", "fuente.url:str", "licencia:str", "como_citar:str", "enlace:str")
CLAVES_VOTACIONES = ("encontradas:int", "votaciones:list", "votaciones[].fecha:str", "votaciones[].asunto:str", "votaciones[].resultado:str",
                     "votaciones[].votos_de_todo_el_parlamento.si:int", "votaciones[].votos_de_todo_el_parlamento.no:int", "votaciones[].votos_de_todo_el_parlamento.abstenciones:int",
                     "votaciones[].voto_de_cada_partido_espanol:dict", "votaciones[].que_se_vota:any?", "votaciones[].documento:any?", "votaciones[].votaciones_nominales:str?")


def validar_resumen(r):
    """Lo que se guarda del resumen (lista blanca); lanza RespuestaInvalida si falta algo o no tiene la forma esperada."""
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    for s in CLAVES_RESUMEN:
        comprobar_clave(r, s)
    exigir(r["partidos"] and r["eurodiputados"], "la lista de partidos o de eurodiputados está vacía")
    return {"legislatura": r["legislatura"], "periodo_con_datos": r["periodo_con_datos"], "eurodiputados_espanoles": r["eurodiputados_espanoles"],
            "votaciones_finales": r["votaciones_finales"], "aprobadas": r["aprobadas"], "rechazadas": r["rechazadas"],
            "partidos": [{k: p[k] for k in ("partido", "nombre", "escanos", "grupo_del_parlamento", "votaciones", "votaciones_con_escano", "no_voto_en", "si", "no",
                                              "abstencion", "dividido", "con_el_resultado", "coincide_con") if k in p} for p in r["partidos"]],
            "eurodiputados": [{k: e[k] for k in ("nombre", "partido", "grupo", "desde", "ficha_oficial") if e.get(k) is not None} for e in r["eurodiputados"]],
            "textos": {"como_leer_el_voto": r["como_leer_el_voto"], "fuente": r["fuente"], "licencia": r["licencia"], "como_citar": r["como_citar"], "enlace": r["enlace"]}}


def votacion(v):
    """La votación con las claves que guardamos (lista blanca); lanza si le falta algo."""
    exigir(isinstance(v, dict) and isinstance(v.get("fecha"), str) and RE_FECHA.fullmatch(v["fecha"]), "una votación sin fecha")
    exigir(v.get("resultado") in ("aprobada", "rechazada"), f"la votación del {v['fecha']} no trae resultado")
    exigir(isinstance(v.get("votos_de_todo_el_parlamento"), dict), f"la votación del {v['fecha']} no trae el recuento del Parlamento")
    votos = v.get("voto_de_cada_partido_espanol")
    exigir(isinstance(votos, dict) and votos, f"la votación del {v['fecha']} no trae el voto de cada partido")
    for p, x in votos.items():
        exigir(x in VOTOS, f"la votación del {v['fecha']} trae el voto «{x}» de {p}, que no conocemos")
    exigir(isinstance(v.get("asunto"), str), f"la votación del {v['fecha']} no trae asunto")
    recuento = {k: v["votos_de_todo_el_parlamento"].get(k) for k in ("si", "no", "abstenciones")}
    return {"fecha": v["fecha"], "asunto": v["asunto"], "que_se_vota": v.get("que_se_vota"), "documento": v.get("documento"), "resultado": v["resultado"],
            "votos_de_todo_el_parlamento": recuento, "voto_de_cada_partido_espanol": dict(votos), "votaciones_nominales": v.get("votaciones_nominales")}


def validar_votaciones(r):
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    exigir(isinstance(r.get("encontradas"), int) and not isinstance(r.get("encontradas"), bool) and isinstance(r.get("votaciones"), list), "falta el recuento de votaciones")
    return [votacion(v) for v in r["votaciones"]]


# --- datos guardados ---------------------------------------------------------------------------------------------------

def dias_guardados(root):
    return sorted(p.stem for p in (root / "data" / "europeo" / "votaciones").glob("????-??-??.json"))


def cargar_dias(root):
    """[(fecha, [votaciones])] por orden de fecha."""
    return [(d, leer(root / "data" / "europeo" / "votaciones" / f"{d}.json")) for d in dias_guardados(root)]


def votaciones_guardadas(root):
    """Todas las votaciones guardadas, de la más reciente a la más antigua."""
    return [v for _, lista in reversed(cargar_dias(root)) for v in lista]


def ultimo_resumen(root):
    ps = sorted((root / "data" / "europeo" / "resumen").glob("????-??-??.json"))
    return (ps[-1].stem, leer(ps[-1])) if ps else None


def meses(desde, hasta):
    """[(primer día, último día)] de cada mes entre las dos fechas, sin pasar de `hasta`."""
    out, d = [], desde.replace(day=1)
    while d <= hasta:
        sig = (d.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
        out.append((max(d, desde), min(sig - datetime.timedelta(days=1), hasta)))
        d = sig
    return out


class Recogida:
    def __init__(self, fallos):
        self.dias, self.fallos, self.llamadas, self.no_caben = {}, fallos, 0, []

    def tramo(self, a, b):
        """Pide [a, b]; si viene recortado lo parte por la mitad; un día que no cabe es un fallo y no se guarda."""
        try:
            self.llamadas += 1
            r = call_tool("parlamento_europeo", {**LLAMADA_VOTACIONES, "desde": a.isoformat(), "hasta": b.isoformat()})
            lista = validar_votaciones(r)
        except Exception as e:
            self.fallos[f"{a.isoformat()} a {b.isoformat()}"] = motivo(e)
            return
        if r["encontradas"] > len(lista):
            if a == b:
                self.fallos[a.isoformat()] = f"{r['encontradas']} votaciones no caben en una petición (máximo {MAX_PETICION}): no se guarda el día"
                self.no_caben.append(a.isoformat())
                return
            medio = a + (b - a) // 2
            self.tramo(a, medio)
            self.tramo(medio + datetime.timedelta(days=1), b)
            return
        for v in lista:
            self.dias.setdefault(v["fecha"], []).append(v)


def escribir(root, dias):
    escritos = []
    for d, lista in sorted(dias.items()):
        path = root / "data" / "europeo" / "votaciones" / f"{d}.json"
        if leer(path) != lista:
            guardar(path, lista)
            escritos.append(d)
    return escritos


def recoger(root, hoy, fallos, resumen):
    """Guarda los días de Pleno que faltan o han cambiado. Devuelve (días escritos, llamadas).
    Con días guardados pide desde el último. Si después lo guardado no suma las `votaciones_finales` del resumen (o no hay nada guardado), recoge todo el periodo por meses,
    pero solo si `votaciones_finales` ha cambiado desde la última recogida completa (data/europeo/revision.json); si no, anota la diferencia y no vuelve a pedirlo todo."""
    esperado = (resumen or {}).get("votaciones_finales")
    guardados = dias_guardados(root)
    escritos, llamadas = [], 0
    if guardados:
        rec = Recogida(fallos)
        rec.tramo(datetime.date.fromisoformat(guardados[-1]), hoy)
        escritos, llamadas = escribir(root, rec.dias), rec.llamadas
        total = sum(len(l) for _, l in cargar_dias(root))
        if esperado is None or total == esperado:
            return escritos, llamadas
        if leer(root.joinpath(*RUTA_REVISION)).get("votaciones_finales") == esperado:
            fallos["suma"] = f"guardadas {total}, la fuente dice {esperado}"
            return escritos, llamadas
        fallos.clear()  # los fallos de la recogida completa sustituyen a los de la incremental
    rec = Recogida(fallos)
    m = RE_PERIODO.match((resumen or {}).get("periodo_con_datos") or "")
    for a, b in meses(datetime.date.fromisoformat(m[1] if m else INICIO), hoy):
        rec.tramo(a, b)
    escritos = sorted(set(escritos) | set(escribir(root, rec.dias)))
    if esperado is not None and set(fallos) <= set(rec.no_caben):  # los días que no caben quedan anotados; un fallo de red o de validación no marca la revisión
        guardar(root.joinpath(*RUTA_REVISION), {"votaciones_finales": esperado, **({"no_caben": sorted(rec.no_caben)} if rec.no_caben else {})})
        total = sum(len(l) for _, l in cargar_dias(root))
        if total != esperado:
            fallos["suma"] = f"guardadas {total}, la fuente dice {esperado}"
    return escritos, llamadas + rec.llamadas


# --- recuento propio ---------------------------------------------------------------------------------------------------

def recuento(votaciones, partidos):
    """{partido: contadores} con lo guardado, sin valorar: votaciones en que el partido aparece, sí, no, abstención, dividido, no votó, y las veces que votó sí con
    la votación aprobada o no con la rechazada (del lado del resultado, sobre sus síes y noes)."""
    out = {p: {"votaciones": 0, "si": 0, "no": 0, "abstencion": 0, "dividido": 0, "no_voto": 0, "del_lado": 0} for p in partidos}
    for v in votaciones:
        for p, x in v["voto_de_cada_partido_espanol"].items():
            e = out.setdefault(p, {"votaciones": 0, "si": 0, "no": 0, "abstencion": 0, "dividido": 0, "no_voto": 0, "del_lado": 0})
            c = VOTOS[x]
            e["votaciones"] += 1
            e[c] += 1
            e["del_lado"] += c in ("si", "no") and (c == "si") == (v["resultado"] == "aprobada")
    for e in out.values():
        e["del_lado_pct"] = round(100 * e["del_lado"] / (e["si"] + e["no"]), 1) if e["si"] + e["no"] else None
    return out


def porcentaje(texto):
    """«91,7 %» -> 91.7; None si no es un porcentaje."""
    m = re.fullmatch(r"\s*(\d+(?:,\d+)?)\s*%\s*", texto or "")
    return float(m[1].replace(",", ".")) if m else None


# --- página ------------------------------------------------------------------------------------------------------------

def fecha_es(iso):
    return fecha_corta(iso)


def periodo_es(periodo):
    """«2024-07-16 a 2026-12-17» -> «16-7-2024 a 17-12-2026»."""
    return RE_FECHA.sub(lambda m: fecha_corta(m[0]), periodo)


def sin_comillas_de_campo(texto):
    return pagina.sin_comillas(texto, (("votaciones_con_escano", "las votaciones con escaño"), ("no_voto_en", "las veces que no votó")))


def n(x):
    return f"{x:,}".replace(",", ".") if isinstance(x, int) else "—"


def pct(x):
    return f"{x:.1f}".replace(".", ",") + " %" if isinstance(x, (int, float)) else "—"


def ancla(partido):
    return f"partido-{slug(partido)}"


PIE = ('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0), a partir de los datos abiertos del Parlamento Europeo. '
       '<a href="metodologia.html#europeo">Metodología</a> · <a href="erratas.html">Erratas</a></p>')
PAGE = pagina.Plantilla(pagina.plantilla("", "Europa", "Parlamento Europeo", PIE))


def seccion_partidos(r, propio):
    filas = [f'<th scope="row" id="{ancla(p["partido"])}">{escape(p["partido"])}</th><td>{escape(p["nombre"])}</td><td>{n(p["escanos"])}</td><td>{escape(p["grupo_del_parlamento"])}</td>'
             f'<td>{n(p["votaciones_con_escano"])}</td><td>{escape(p["si"])}</td><td>{escape(p["no"])}</td><td>{escape(p["abstencion"])}</td><td>{escape(p.get("dividido", "—"))}</td>'
             f'<td>{n(p["no_voto_en"])}</td><td>{escape(p["con_el_resultado"])}</td>' for p in r["partidos"]]
    fuente = tabla(["Partido", "Nombre", "Escaños", "Grupo del Parlamento", "Votaciones con escaño", "Sí", "No", "Abstención", "Dividido", "No votó (votaciones)", "Con el resultado"], filas)
    filas, difieren = [], []
    for p in r["partidos"]:
        e = propio.get(p["partido"])
        if not e:
            continue
        f = porcentaje(p["con_el_resultado"])
        dif = e["del_lado_pct"] is not None and f is not None and abs(e["del_lado_pct"] - f) > 0.1
        if dif:
            difieren.append(p["partido"])
        filas.append(f'<th scope="row">{escape(p["partido"])}</th><td>{n(e["votaciones"])}</td><td>{n(e["si"])}</td><td>{n(e["no"])}</td><td>{n(e["abstencion"])}</td>'
                     f'<td>{n(e["dividido"])}</td><td>{n(e["del_lado"])}</td><td>{pct(e["del_lado_pct"])}</td><td>{escape(p["con_el_resultado"])}</td>'
                     f'<td>{"distinto" if dif else "igual"}</td>')
    nota = (f"<p>Nuestro porcentaje difiere del de la fuente en: {escape(', '.join(difieren))}. Mostramos los dos: la fuente puede contar de otra manera "
            "(por ejemplo, qué votaciones o qué votos entran en el cálculo).</p>" if difieren else "<p>Nuestro porcentaje coincide con el de la fuente en todos los partidos.</p>")
    return ('<h2 id="partidos">Por partido, según la fuente</h2>' + fuente
            + '<h2 id="recuento">Nuestro recuento por partido</h2><p>Calculado por nosotros con las votaciones guardadas: cuántas veces votó cada partido sí, no, abstención, dividido, '
              "y cuántas veces votó lo mismo que el resultado final (sí con la votación aprobada o no con la rechazada), sobre sus síes y noes. Cuando un partido no votó, la fuente no lo lista en esa votación: por eso «Votaciones» puede ser menor que las votaciones con escaño, y las veces que no votó están en la tabla de la fuente.</p>"
            + tabla(["Partido", "Votaciones", "Sí", "No", "Abstención", "Dividido", "Del lado del resultado", "% nuestro", "% de la fuente", "Comparación"], filas) + nota)


def seccion_coincidencia(r):
    cols = [p["partido"] for p in r["partidos"]]
    filas = [f'<th scope="row">{escape(p["partido"])}</th>' + "".join(f"<td>{'—' if p['partido'] == c else escape(p['coincide_con'].get(c, '—'))}</td>" for c in cols) for p in r["partidos"]]
    return ('<h2 id="coincidencia">Coincidencia entre partidos</h2><p>Porcentaje de votaciones en que dos partidos votaron lo mismo, tal como lo da la fuente.</p>'
            + tabla(["Partido", *(escape(c) for c in cols)], filas))


def seccion_ultimas(votaciones, partidos):
    ultimas = votaciones[:MAX_ULTIMAS]
    filas = []
    for v in ultimas:
        asunto = escape(v["asunto"])
        if v.get("documento"):
            asunto += f" ({escape(v['documento'])})"
        enlace = f'<a href="{escape(v["votaciones_nominales"])}">Votaciones nominales</a>' if v.get("votaciones_nominales") else "—"
        vs = v["votos_de_todo_el_parlamento"]
        filas.append(f"<td>{escape(fecha_es(v['fecha']))}</td><td>{asunto}</td><td>{escape(v['resultado'])}</td><td>{n(vs.get('si'))} sí, {n(vs.get('no'))} no, {n(vs.get('abstenciones'))} abst.</td>"
                     + "".join(f"<td>{escape(v['voto_de_cada_partido_espanol'].get(p, '—'))}</td>" for p in partidos) + f"<td>{enlace}</td>")
    return (f'<h2 id="ultimas">Las {len(ultimas)} últimas votaciones</h2>'
            + tabla(["Fecha", "Asunto", "Resultado", "Votos del Parlamento", *(escape(p) for p in partidos), "Enlace oficial"], filas))


def ficha(e):
    return f'<a href="{escape(e["ficha_oficial"])}">Ficha oficial</a>' if e.get("ficha_oficial") else "—"


def seccion_eurodiputados(r):
    filas = [f"<td>{escape(e['nombre'])}</td><td>{escape(e['partido'])}</td><td>{escape(e['grupo'])}</td><td>{escape(fecha_es(e['desde']))}</td>"
             f"<td>{ficha(e)}</td>" for e in r["eurodiputados"]]
    return ('<h2 id="eurodiputados">Eurodiputados españoles</h2><p>Sin porcentajes individuales de voto: esta página cuenta por partido.</p>'
            + tabla(["Nombre", "Partido", "Grupo", "Desde", "Enlace oficial"], filas))


def render(resumen, votaciones):
    cab = ("<h1>Parlamento Europeo</h1><p>Qué votó cada partido español en las votaciones finales del Pleno del Parlamento Europeo, con un recuento por partido. "
           "Solo recuentos: no se ordena por resultado ni se valora. Los partidos van en el orden de la fuente, por escaños.</p>")
    if not resumen:
        return PAGE.format(body=cab + "<p>Todavía no se han podido recoger los datos; se reintenta cada día.</p>")
    r = resumen
    t = r["textos"]
    partidos = [p["partido"] for p in r["partidos"]]
    propio = recuento(votaciones, partidos)
    suma = (f"<p>{escape(r['legislatura'])}. Periodo con datos: {escape(periodo_es(r['periodo_con_datos']))}. {n(r['eurodiputados_espanoles'])} eurodiputados españoles. "
            f"{n(r['votaciones_finales'])} votaciones finales: {n(r['aprobadas'])} aprobadas y {n(r['rechazadas'])} rechazadas. "
            f"Votaciones guardadas por nosotros: {n(len(votaciones))}.</p>")
    leer_voto = f'<h2 id="como-leer">Cómo leer el voto</h2><p>{escape(sin_comillas_de_campo(t["como_leer_el_voto"]))}</p>'
    fin = (f'<h2 id="fuente">Fuente y licencia</h2><p>Fuente: <a href="{escape(t["fuente"]["url"])}">{escape(t["fuente"]["nombre"])}</a>, vía <a href="{escape(t["enlace"])}">¿Cómo va España?</a>. '
           f"Licencia de los datos: {escape(t['licencia'])}. {escape(t['como_citar'])}</p>")
    return PAGE.format(body=cab + suma + leer_voto + seccion_partidos(r, propio) + seccion_coincidencia(r) + seccion_ultimas(votaciones, partidos) + seccion_eurodiputados(r) + fin)


# --- ejecución ---------------------------------------------------------------------------------------------------------

def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    f_res, f_vot = {}, {}
    ultimo = ultimo_resumen(root)
    resumen = ultimo[1] if ultimo else {}
    try:
        nuevo = validar_resumen(call_tool("parlamento_europeo", LLAMADA_RESUMEN))
        if not resumen or sin_textos(nuevo) != sin_textos(resumen):
            guardar(root / "data" / "europeo" / "resumen" / f"{hoy.isoformat()}.json", nuevo)
        resumen = nuevo
    except Exception as e:
        f_res["resumen"] = motivo(e)
        print("fallo europeo resumen", f_res["resumen"])
    escritos, llamadas = recoger(root, hoy, f_vot, resumen)
    anotar(root, "europeo", {"resumen": f_res, "votaciones": f_vot}, hoy)
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    (site / PAGINA).write_text(render(resumen, votaciones_guardadas(root)), encoding="utf-8")
    print(f"ok {hoy.isoformat()}: {len(escritos)} días escritos, {llamadas} llamadas de votaciones, {len(f_res) + len(f_vot)} fallos, {site / PAGINA}")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
