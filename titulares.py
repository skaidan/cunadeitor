#!/usr/bin/env python3
"""Titulares con cifras: recogida diaria, extracción (la hace una sesión de Claude), verificación y página.

  python3 titulares.py              recoge titulares_de_prensa por tema y por palabra (CONSULTAS), guarda los candidatos con cifras y regenera la página
  python3 titulares.py --pendientes lista los candidatos sin extracción (lo que lee la sesión)
  python3 titulares.py --extraer F  fusiona en data/titulares/extraccion/ un mapa id -> {cifras, motivo} (sin pisar ids ya extraídos)
  python3 titulares.py --verificar  pasa por comprobar_cifras las extracciones sin verificar (fijado por id) y anota los fallos en el bloque «verificacion» de estado.json;
                                    lo hace el workflow diario (la tarea en la nube no llega a comovaespana.es: su proxy da un 403)
Código de salida 1 si fallan las peticiones. Ver «Verificar titulares» en CLAUDE.md.
"""
import datetime
import hashlib
import json
import pathlib
import re
import sys
from collections import defaultdict
from html import escape

from cunadeitor import call_tool
from legislatura import anotar, fijar, guardar, leer, motivo
import pagina

TEMAS = ("economia", "politica", "sociedad", "actualidad")
# Palabras sueltas: el servidor une las palabras de una búsqueda y «paro registrado» devolvió un terremoto «registrado»; «por ciento» sí funciona.
# «%» da «respuesta demasiado extensa». Se buscan además de los temas porque el servidor clasifica casi todo como «actualidad» y solo se leen 25 noticias por petición.
CONSULTAS = ("millones", "euros", "por ciento", "sube", "subida", "baja", "récord", "precio", "alquiler", "vivienda", "pensiones", "salario", "empleo", "paro",
             "IPC", "inflación", "PIB", "deuda", "déficit", "hipoteca", "luz", "impuestos", "coste")
MAX_CIFRAS = 20  # por llamada a comprobar_cifras
MAX_PENDIENTES = 60  # por ejecución de la sesión, para no agotar la cuota
CITA = "Titulares recogidos de cada medio, con su enlace, vía ¿Cómo va España? (https://comovaespana.es/noticias/)."
MAX_CIFRAS_TITULAR = 5
AVISO = ("Las cifras las extrae automáticamente un modelo de IA (Claude) y pueden estar mal interpretadas; cada veredicto es sobre una cifra, "
         "no sobre el medio; con pocos titulares el recuento no es representativo.")
MESES = "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|setiembre|octubre|noviembre|diciembre"
RE_HORA = re.compile(r"\b\d{1,2}:\d{2}\b")
RE_FECHA = re.compile(rf"\b\d{{1,2}}\s+de\s+(?:{MESES})(?:\s+de\s+\d{{4}})?|\b(?:{MESES})\s+de\s+\d{{4}}|\b\d{{1,4}}/\d{{1,4}}(?:/\d{{2,4}})?\b", re.I)
RE_ELECCION = re.compile(r"\b\d{1,2}-?N\b")  # «29N», «29-N»
RE_NO_CIFRA = re.compile(rf"\b\d+\s+años\b|\b(?:lunes|martes|miércoles|jueves|viernes|sábado|domingo)\s+\d{{1,2}}\b"
                         r"|\b\d{1,2}\s*[-–—]\s*\d{1,2}\b(?!\s*(?:%|por ciento|millon|euro|€|miles|puntos?\b|mil\b))"
                         r"|\b\d+\s+(?:minutos|segundos)\b|\ba las \d{1,2}\b", re.I)  # edades, «lunes 14», marcadores «2-1» o «1 – 0» (no «3-4 %»), duraciones, horas
RE_NUM = re.compile(r"\d[\d.,]*")
RE_UNIDAD = re.compile(r"%|por ciento|millon|mil millones|miles de|euros?\b|€|\bpuntos?\b|dólares|toneladas|kilómetros|\bbillon", re.I)
RE_UNIDAD_SIN_PUNTOS = re.compile(RE_UNIDAD.pattern.replace("|\\bpuntos?\\b", ""), re.I)
# «puntos» de un partido, una clasificación o la bolsa no son una unidad: con este contexto «20 puntos» no cuenta
RE_DEPORTE = re.compile(r"\b(?:partido|liga|jornada|victoria|derrota|Barça|Real Madrid|Atlético|canastas?|triples|rebotes|ACB|NBA|Euroliga|Champions|Mundial|goles?|clasificación|colista|temporada|equipo|entrenador|Ibex)\b", re.I)
RE_PUNTOS = re.compile(r"\b\d+(?:[.,]\d+)?\s+puntos?\b", re.I)
# Cifras con palabras: números sueltos (un, dos… noventa, cien, ciento, doscientos…, medio) y «mil»
PAL_NUM = (r"(?:un|una|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieciséis|diecisiete|dieciocho|diecinueve|veinte|veinti\w+|treinta|cuarenta|"
           r"cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|doscientos|trescientos|cuatrocientos|quinientos|seiscientos|setecientos|ochocientos|novecientos|medio|media)")
PAL_SECUENCIA = rf"(?:{PAL_NUM}\s+(?:y\s+)?)*"
# número en palabras con unidad: «un millón», «mil millones», «medio millón», «veinte por ciento»: número con unidad
RE_PAL_UNIDAD = re.compile(rf"\b{PAL_SECUENCIA}(?:{PAL_NUM}|mil)\s+(?:millón|millones|billón|billones|por\s+ciento)\b", re.I)
# número en palabras seguido solo de «mil» («dos mil personas»): número sin unidad
RE_PAL_MIL = re.compile(rf"\b{PAL_SECUENCIA}mil\b", re.I)
# fracciones: «la mitad de», «un tercio», «dos tercios», «un cuarto», «tres cuartos», «el doble», «el triple», «una de cada cuatro»
RE_FRACCION = re.compile(rf"\bla\s+mitad\s+de\b|\b(?:un|dos)\s+tercios?\b|\b(?:un|tres)\s+cuartos?\b(?!\s+de\s+(?:hora|final|finales)\b)|\bel\s+(?:doble|triple)\b"
                         rf"|\b(?:uno|una|1)\s+de\s+cada\s+(?:\d+|{PAL_NUM})\b", re.I)

# Por qué un titular extraído no tiene ninguna cifra comprobable (clave -> texto); el orden es el de la tabla de la página
CATEGORIAS = {"deporte": "Deporte", "suceso": "Sucesos y tribunales", "empresa": "Empresas y mercados", "gasto_publico": "Presupuestos, ayudas e inversiones públicas",
              "decision": "Decisiones del Gobierno o de un organismo (tipos, revalorizaciones, plazas)", "encuesta_prevision": "Encuestas, previsiones y promesas",
              "extranjero": "Fuera de España", "sin_indicador": "Otra cifra sin indicador oficial", "sin_cifra": "Sin cifra (fechas, edades, nombres)"}
CATEGORIA_DESDE = "23-12-2026"  # fecha desde la que `--extraer` exige `categoria` en las entradas sin cifras; la usa la nota de «Sin clasificar» de la página
SIN_CLASIFICAR = "sin_clasificar"  # lo extraído antes de existir `categoria`, con un motivo que no encaja en una sola categoría
PALABRAS_CATEGORIA = {"deporte": ("deport", "resultado deportivo", "liga"),
                      "suceso": ("suceso", "detenid", "víctim", "herid", "fallec", "judicial", "sentencia", "juicio", "condena", "multa", "tribunal", "fiscalía", "fiscal general"),
                      "empresa": ("empresa", "bursátil", "bolsa", "ibex", "subasta", "privad"),
                      "gasto_publico": ("presupuesto", "inversi", "ayuda", "subvenci", "gasto", "licitaci", "contrato"),
                      "decision": ("tipos del bce", "revaloriz", "decidida por", "plazas"),
                      "encuesta_prevision": ("encuesta", "previsi", "sondeo", "promesa"),
                      "extranjero": ("extranjero", "internacional", "en china"),
                      "sin_cifra": ("sin cifra", "edad", "fecha")}

# Se busca con límite de palabra al principio (las raíces valen como prefijo: «detenid», «inversi») y, en estas palabras completas, también al final
# (con plural: «edades», «fechas»)
PALABRAS_COMPLETAS = {"liga", "edad", "fecha", "bolsa", "ibex", "plazas"}
RE_CATEGORIA = {c: re.compile("|".join(rf"\b{re.escape(p)}" + (r"(?:e?s)?\b" if p in PALABRAS_COMPLETAS else "") for p in palabras)) for c, palabras in PALABRAS_CATEGORIA.items()}

PAGE = pagina.Plantilla(pagina.plantilla('../', 'Titulares', 'Titulares con cifras', '<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). {cita} <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a></p>',
                                      css='.coincide{color:#060}.no_coincide{color:#a00}.no_comprobable{color:#666}'))


def id_titular(medio, titular, url):
    return hashlib.sha1((url or f"{medio}|{titular}").encode()).hexdigest()[:12]


def puntuacion_cifras(titular):
    """0: sin cifra comprobable (solo años, fechas, horas, marcadores o puntos deportivos); 1: algún número; 2: número con unidad (%, millones, euros, puntos…).
    Reconoce también cifras con palabras: «un millón», «mil millones», «medio millón» o «veinte por ciento» son número con unidad (2); «dos mil personas», una fracción
    («la mitad de», «un tercio», «tres cuartos», «el doble», «el triple», «una de cada cuatro») o «mil» suelto son un número (1), o 2 si hay unidad en otra parte.
    Si el titular habla de deporte o de bolsa (RE_DEPORTE), «N puntos» se quita y «puntos» no cuenta como unidad."""
    deporte = bool(RE_DEPORTE.search(titular))
    t = RE_NO_CIFRA.sub(" ", RE_ELECCION.sub(" ", RE_FECHA.sub(" ", RE_HORA.sub(" ", titular))))
    if deporte:
        t = RE_PUNTOS.sub(" ", t)
    unidad = RE_UNIDAD_SIN_PUNTOS if deporte else RE_UNIDAD
    nums = [n.strip(".,") for n in RE_NUM.findall(t)]
    nums = [n for n in nums if n and not (re.fullmatch(r"(19|20)\d{2}", n))]
    if RE_PAL_UNIDAD.search(t):
        return 2
    if nums or RE_PAL_MIL.search(t) or RE_FRACCION.search(t):
        return 2 if unidad.search(t) else 1
    return 0


def aplanar(r, fecha, consulta=None):
    """Titulares de una respuesta; con `consulta` (búsqueda por palabra), cada uno lleva la palabra que lo encontró."""
    out = []
    for n in r["noticias"]:
        for t in n["titulares"]:
            d = {"id": id_titular(t["medio"], t["titular"], t.get("url")), "medio": t["medio"], "orientacion": t.get("orientacion"),
                 "titular": t["titular"], "url": t.get("url"), "hora": t.get("hora"), "noticia": n["noticia"], "tema": n.get("tema"), "fecha": fecha}
            if consulta:
                d["consulta"] = consulta
            out.append(d)
    return out


def candidatos_nuevos(titulares, vistos):
    """Con cifras, sin ids vistos (ni repetidos dentro de la tanda), los de unidad primero."""
    out, ids = [], set(vistos)
    for t in titulares:
        if t["id"] not in ids and puntuacion_cifras(t["titular"]):
            ids.add(t["id"])
            out.append(t)
    return sorted(out, key=lambda t: -puntuacion_cifras(t["titular"]))


def ficheros(root, carpeta):
    return sorted((root / "data" / "titulares" / carpeta).glob("????-??-??.json"))


def cargar_candidatos(root):
    return [c for f in ficheros(root, "candidatos") for c in leer(f)]


def cargar_mapa(root, carpeta):
    out = {}
    for f in ficheros(root, carpeta):
        out.update(leer(f))
    return out


def pendientes(root):
    """Candidatos sin extracción, los más recientes primero (y dentro de cada día, los de unidad)."""
    cands, extr = cargar_candidatos(root), cargar_mapa(root, "extraccion")
    p = [c for c in cands if c["id"] not in extr]
    return sorted(p, key=lambda c: (c["fecha"], puntuacion_cifras(c["titular"])), reverse=True)


def texto_pendientes(p, limite=MAX_PENDIENTES):
    """Agrupa por noticia: un titular representativo y debajo (con «+») los demás ids. El límite cuenta grupos."""
    if not p:
        return "Sin pendientes."
    grupos = defaultdict(list)
    for c in p:
        grupos[(c["fecha"], c["noticia"])].append(c)
    lineas, fecha = [], None
    for (f, _), cs in list(grupos.items())[:limite]:
        if f != fecha:
            fecha = f
            lineas.append(f"# {f}")
        lineas.append(f"{cs[0]['id']} | {cs[0]['medio']} | {cs[0]['titular']}")
        lineas += [f"  + {c['id']} | {c['medio']} | {c['titular']}" for c in cs[1:]]
    if len(grupos) > limite:
        lineas.append(f"(quedan {len(grupos) - limite} grupos más para otra ejecución)")
    return "\n".join(lineas)


def fusionar(existente, nueva):
    """Añade los ids de nueva que no estén en existente. Devuelve (mapa, ids_añadidos)."""
    anadidos = [i for i in nueva if i not in existente]
    return {**existente, **{i: nueva[i] for i in anadidos}}, anadidos


def validar_cifra(c):
    if not isinstance(c, dict):
        return "no es un objeto"
    for k in ("cita", "dato"):
        if not isinstance(c.get(k), str) or not c[k].strip():
            return f"`{k}` debe ser texto no vacío"
    if c.get("tipo") not in ("nivel", "variacion", "otra"):
        return "`tipo` debe ser nivel, variacion u otra"
    if "matiz" in c and c["matiz"] not in ("exacta", "mas_de", "menos_de", "aproximada"):
        return "`matiz` debe ser exacta, mas_de, menos_de o aproximada"
    v = c.get("valor")
    if c["tipo"] != "otra" and (isinstance(v, bool) or not isinstance(v, (int, float))):
        return "`valor` debe ser numérico (solo `tipo: otra` puede no tenerlo)"
    if "unidad" in c and not isinstance(c["unidad"], str):
        return "`unidad` debe ser texto"
    return None


def validar_entrada(e):
    if not isinstance(e, dict) or not isinstance(e.get("cifras"), list):
        return "falta la lista `cifras`"
    if "ids" in e and (not isinstance(e["ids"], list) or not all(isinstance(i, str) for i in e["ids"])):
        return "`ids` debe ser una lista de ids"
    if not e["cifras"]:
        if not (isinstance(e.get("motivo"), str) and e["motivo"].strip()):
            return "sin cifras hace falta `motivo`"
        if e.get("categoria") not in CATEGORIAS:
            return f"sin cifras hace falta `categoria`, una de: {', '.join(CATEGORIAS)}"
        return None
    if len(e["cifras"]) > MAX_CIFRAS_TITULAR:
        return f"hay {len(e['cifras'])} cifras y el máximo es {MAX_CIFRAS_TITULAR} por titular"
    for n, c in enumerate(e["cifras"], 1):
        if p := validar_cifra(c):
            return f"cifra {n}: {p}"
    return None


def categoria_de(e):
    """La categoría de una extracción sin cifras: la explícita; en lo antiguo, la que case con las palabras del `motivo` si es una sola; si no, «sin_indicador»
    cuando el motivo dice «sin indicador» o «no oficial», y «sin_clasificar» en otro caso (ninguna palabra clave que case, o varias categorías a la vez)."""
    if e.get("categoria") in CATEGORIAS:
        return e["categoria"]
    m = (e.get("motivo") or "").lower()
    casan = [c for c, r in RE_CATEGORIA.items() if r.search(m)]
    if len(casan) == 1:
        return casan[0]
    if len(casan) == 2 and "extranjero" in casan:  # un suceso o una empresa de fuera: lo que importa es que no es de España
        return "extranjero"
    if not casan and ("sin indicador" in m or "no oficial" in m):
        return "sin_indicador"
    return SIN_CLASIFICAR


def validar_extraccion(m):
    """{id: problema} de las entradas rechazadas (cada titular se acepta o se rechaza entero)."""
    if not isinstance(m, dict):
        return {"(fichero)": "no es un objeto id -> {cifras, motivo}"}
    return {i: p for i, e in m.items() if (p := validar_entrada(e))}


def ids_repetidos(tanda):
    """Ids que aparecen más de una vez en la tanda (como clave y en `ids`, o en dos `ids`)."""
    vistos, repetidos = set(), []
    for clave, e in tanda.items():
        for i in [clave, *(e.get("ids", []) if isinstance(e, dict) and isinstance(e.get("ids"), list) else [])]:
            if i in vistos and i not in repetidos:
                repetidos.append(i)
            vistos.add(i)
    return repetidos


def extraer(root, tanda):
    """Reparte un mapa id -> extracción en data/titulares/extraccion/<fecha del titular>.json sin pisar lo ya extraído."""
    fecha = {c["id"]: c["fecha"] for c in cargar_candidatos(root)}
    por_fecha, desconocidos = defaultdict(dict), []
    for clave, e in tanda.items():
        for i in [clave, *e.get("ids", [])]:  # `ids`: la misma extracción para varios titulares de un grupo
            if i in fecha:
                por_fecha[fecha[i]][i] = {k: v for k, v in e.items() if k != "ids"}
            else:
                desconocidos.append(i)
    nuevos = 0
    for f, m in por_fecha.items():
        path = root / "data" / "titulares" / "extraccion" / f"{f}.json"
        fusion, anadidos = fusionar(leer(path), m)
        if anadidos:
            guardar(path, fusion)
        nuevos += len(anadidos)
    return nuevos, desconocidos


def resumen_cifra(r):
    d = r.get("nuestro_dato") or r.get("dato_actual") or {}
    return {"cita": r.get("cita"), "veredicto": r.get("veredicto"), "veredicto_texto": r.get("veredicto_texto"),
            "explicacion": r.get("explicacion"), "dato": d.get("texto"), "enlace": r.get("enlace")}


def verificar(root, motivos=None):
    """comprobar_cifras para cada id extraído con cifras y sin verificar, de 20 en 20 cifras (sin recortar nunca).
    Un id solo se da por verificado cuando tiene el resultado de todas sus cifras. Devuelve el número de fallos y, en `motivos` (si se pasa), {«fecha, lote N»: motivo}."""
    fallos = 0
    for f in ficheros(root, "extraccion"):
        fecha = f.stem
        ver_path = root / "data" / "titulares" / "verificados" / f"{fecha}.json"
        ver = leer(ver_path)
        plano = [(i, c) for i, e in leer(f).items() if e["cifras"] and i not in ver for c in e["cifras"]]
        total, hechas = {}, defaultdict(list)
        for i, _ in plano:
            total[i] = total.get(i, 0) + 1
        for k in range(0, len(plano), MAX_CIFRAS):
            lote = plano[k:k + MAX_CIFRAS]
            try:
                r = call_tool("comprobar_cifras", {"fecha_del_texto": fecha, "cifras": [c for _, c in lote]})
                if len(r["cifras"]) != len(lote):
                    raise RuntimeError(f"se enviaron {len(lote)} cifras y volvieron {len(r['cifras'])}")
                for (i, _), x in zip(lote, r["cifras"]):
                    hechas[i].append(resumen_cifra(x))
                for i in {i for i, _ in lote if len(hechas[i]) == total[i]}:
                    ver[i] = {"cifras": hechas[i], "verificado_el": datetime.date.today().isoformat()}
                guardar(ver_path, ver)
            except Exception as e:  # los ids incompletos se reintentan en la siguiente ejecución
                fallos += 1
                if motivos is not None:
                    motivos[f"{fecha}, lote {k // MAX_CIFRAS + 1}"] = motivo(e)
                print("fallo", fecha, sorted({i for i, _ in lote}), motivo(e), file=sys.stderr)
    return fallos


def recuento_por_medio(cands, verif):
    """{medio: {orientacion, titulares, coincide, no_coincide, no_comprobable, otros}} con los titulares verificados."""
    por_id = {c["id"]: c for c in cands}
    out = {}
    for i, v in verif.items():
        c = por_id.get(i)
        if not c:
            continue
        m = out.setdefault(c["medio"], {"orientacion": c.get("orientacion"), "titulares": 0, "coincide": 0, "no_coincide": 0, "no_comprobable": 0, "otros": 0})
        m["titulares"] += 1
        for x in v["cifras"]:
            m[x["veredicto"] if x["veredicto"] in ("coincide", "no_coincide", "no_comprobable") else "otros"] += 1
    return out


def seccion_no_comprobable(cands, extr, verif):
    """Por qué no se puede comprobar un titular extraído: recuento por categoría (en el orden de CATEGORIAS y al final «Sin clasificar») con el titular más reciente de ejemplo,
    y las cifras cotejadas por veredicto. Sin colores ni valorar a los medios."""
    if not extr:
        return ""
    por_id = {c["id"]: c for c in cands}
    sin = {i: e for i, e in extr.items() if not e["cifras"]}
    cuenta, ejemplo = defaultdict(int), {}
    for i, e in sin.items():
        cat = categoria_de(e)
        cuenta[cat] += 1
        c = por_id.get(i)
        if c and (cat not in ejemplo or (c["fecha"], c["id"]) > (ejemplo[cat]["fecha"], ejemplo[cat]["id"])):
            ejemplo[cat] = c
    pct = f"{100 * len(sin) / len(extr):.1f}".replace(".", ",")
    out = (f'<h2 id="no-comprobable">Lo que no se puede comprobar</h2><p>De {len(extr)} titulares extraídos, {len(sin)} ({pct} %) no tienen ninguna cifra que se pueda cotejar con un indicador oficial.</p>')
    filas = ""
    for cat, nombre in [*CATEGORIAS.items(), (SIN_CLASIFICAR, "Sin clasificar")]:
        if not cuenta[cat]:
            continue
        c = ejemplo.get(cat)
        ej = "—"
        if c:
            ej = (f'<a href="{escape(c["url"])}">{escape(c["titular"])}</a>' if (c.get("url") or "").startswith(("http://", "https://")) else escape(c["titular"]))
        filas += f"<tr><td>{escape(nombre)}</td><td>{cuenta[cat]}</td><td>{ej}</td></tr>"
    if filas:
        out += f"<table><tr><th>Categoría</th><th>Titulares</th><th>Ejemplo</th></tr>{filas}</table>"
    if cuenta[SIN_CLASIFICAR]:
        out += f"<p>Sin clasificar: extraídos antes de que la categoría fuera obligatoria ({CATEGORIA_DESDE}), con un motivo que mezcla varias razones. Se mantienen así porque el motivo no dice cuál de esas razones corresponde a cada titular.</p>"
    out += "<p>Sirve para ajustar el filtro que elige los candidatos.</p>"
    veredictos = defaultdict(int)
    for v in verif.values():
        for x in v["cifras"]:
            veredictos[x.get("veredicto_texto") or x.get("veredicto") or "—"] += 1
    if veredictos:
        out += ("<h3>Cifras cotejadas por veredicto</h3><table><tr><th>Veredicto</th><th>Cifras</th></tr>"
                + "".join(f"<tr><td>{escape(str(k))}</td><td>{n}</td></tr>" for k, n in sorted(veredictos.items(), key=lambda t: (-t[1], str(t[0])))) + "</table>")
    return out


def render(cands, extr, verif, cita_medios=""):
    por_id = {c["id"]: c for c in cands}
    rec = recuento_por_medio(cands, verif)
    filas_m = "".join(f"<tr><td>{escape(m)}</td><td>{'' if r['orientacion'] is None else escape(str(r['orientacion']).replace('.', ','))}</td><td>{r['titulares']}</td>"
                      f"<td>{r['coincide']}</td><td>{r['no_coincide']}</td><td>{r['no_comprobable']}</td><td>{r['otros']}</td></tr>"
                      for m, r in sorted(rec.items(), key=lambda t: (-t[1]["titulares"], t[0])))
    items = sorted(((por_id[i], v) for i, v in verif.items() if i in por_id), key=lambda t: (t[0]["fecha"], t[0]["id"]), reverse=True)
    filas = ""
    for c, v in items:
        tit = (f'<a href="{escape(c["url"])}">{escape(c["titular"])}</a>'
               if (c.get("url") or "").startswith(("http://", "https://")) else escape(c["titular"]))
        for x in v["cifras"]:
            filas += (f"<tr><td>{escape(c['fecha'])}</td><td>{tit}</td><td>{escape(c['medio'])}</td><td>«{escape(x['cita'] or '')}»</td>"
                      f"<td class=\"{escape(x['veredicto'] or '')}\">{escape(x['veredicto_texto'] or x['veredicto'] or '')}</td>"
                      f"<td>{escape(x['dato'] or '')}</td><td>{escape(x['explicacion'] or '')}</td></tr>")
    pend = defaultdict(int)
    for c in cands:
        if c["id"] not in extr:
            pend[c["fecha"]] += 1
    sin_cifra = sum(1 for e in extr.values() if not e["cifras"])
    por_verificar = sum(1 for i, e in extr.items() if e["cifras"] and i not in verif)
    no_comp = seccion_no_comprobable(cands, extr, verif)
    texto_pend = ", ".join(f"{escape(f)}: {n}" for f, n in sorted(pend.items(), reverse=True)) or "ninguno"
    body = (f"<h1>Titulares con cifras</h1><p class=\"aviso\">{escape(AVISO)}</p>"
            f"<h2>Recuento por medio</h2>"
            + (f"<p>Una fila por medio; los números son cifras. «Orientación»: nota de 1 (izquierda) a 10 (derecha) del CIS, no una valoración de esta web.</p>"
               f"<table><tr><th>Medio</th><th>Orientación</th><th>Titulares</th><th>Coincide</th><th>No coincide</th><th>No comprobable</th><th>Otros (p. ej. no comparable)</th></tr>{filas_m}</table>"
               if rec else "<p>Todavía no hay titulares verificados.</p>")
            + f"<h2>Pendientes</h2><p>Candidatos sin extraer: {sum(pend.values())} (por fecha: {texto_pend}). Extraídos pendientes de verificar: {por_verificar}. "
              f"Titulares sin cifra comprobable: {sin_cifra}.</p>"
            + no_comp
            + (f"<h2>Titulares verificados</h2><table><tr><th>Fecha</th><th>Titular</th><th>Medio</th><th>Cifra</th><th>Veredicto</th><th>Dato oficial</th><th>Explicación</th></tr>{filas}</table>"
               if filas else ""))
    return PAGE.format(body=body, cita=escape(f"{CITA} {cita_medios}".strip()))


def generar(root):
    out = root / "site" / "titulares"
    out.mkdir(parents=True, exist_ok=True)
    cita = leer(root / "data" / "titulares" / "medios.json").get("como_citar", "")
    (out / "index.html").write_text(render(cargar_candidatos(root), cargar_mapa(root, "extraccion"), cargar_mapa(root, "verificados"), cita))
    return out


def pedir_medios():
    r = call_tool("medios_de_comunicacion", {})
    return {k: r[k] for k in ("estudio", "como_citar", "fuente")}


def pedir(args, limite=25, por_noticia=30, minimo=10):
    """titulares_de_prensa con `args` ({"tema": t} o {"consulta": palabra}); si la respuesta es «demasiado extensa» se reintenta con la mitad del límite
    (hasta `minimo`) y después con un solo titular por noticia. Devuelve (respuesta, límite usado); el error se propaga si ya no se puede reducir."""
    while True:
        try:
            return call_tool("titulares_de_prensa", {**args, "limite": limite, "titulares_por_noticia": por_noticia}), limite
        except Exception as e:
            if "demasiado extensa" not in str(e):
                raise
            if limite > minimo:
                limite = max(minimo, limite // 2)
            elif por_noticia > 1:
                por_noticia = 1
            else:
                raise


def pedir_tema(tema, limite=25, por_noticia=30, minimo=10):
    return pedir({"tema": tema}, limite, por_noticia, minimo)


def recoger(root, fecha):
    """Devuelve (nuevos candidatos, {tema o «consulta palabra»: motivo de los que han fallado}). Primero los temas y después la búsqueda por
    palabra (CONSULTAS), en serie y en la misma lista: un titular que sale por tema y por palabra conserva su origen de tema (sin clave `consulta`)."""
    vistos = {c["id"] for c in cargar_candidatos(root)}
    todos, fallos, por_tema = [], {}, 0
    peticiones = [(t, {"tema": t}, None) for t in TEMAS] + [(f"consulta {p}", {"consulta": p}, p) for p in CONSULTAS]
    for nombre, args, palabra in peticiones:  # en serie
        try:
            r, limite = pedir(args)
            if limite != 25:
                print(f"aviso {nombre}: respuesta demasiado extensa, recogido con limite={limite}", file=sys.stderr)
            todos += aplanar(r, fecha, palabra)
        except Exception as e:
            fallos[nombre] = motivo(e)
            print("fallo", nombre, fallos[nombre], file=sys.stderr)
        if palabra is None:
            por_tema = len(todos)
    nuevos = candidatos_nuevos(todos, vistos)
    if nuevos:
        path = root / "data" / "titulares" / "candidatos" / f"{fecha}.json"
        guardar(path, leer(path) + nuevos if path.exists() else nuevos)
    # la referencia del CIS se fija una vez, tal como la da la tool; si falla se reintenta, sin poner el job en rojo
    fijar(root / "data" / "titulares" / "medios.json", pedir_medios, {})
    print(f"ok {fecha}: {len(todos)} titulares ({por_tema} por tema, {len(todos) - por_tema} por palabra), {len(nuevos)} candidatos nuevos con cifras, {len(fallos)} fallos")
    return nuevos, fallos


def main(argv, root=pathlib.Path(".")):
    if argv[:1] == ["--pendientes"]:
        print(texto_pendientes(pendientes(root)))
        return 0
    if argv[:1] == ["--extraer"]:
        tanda = json.loads(pathlib.Path(argv[1]).read_text())
        repetidos = ids_repetidos(tanda) if isinstance(tanda, dict) else []
        if repetidos:
            print(f"tanda rechazada, sin guardar nada: ids repetidos {repetidos}", file=sys.stderr)
            return 1
        rechazadas = validar_extraccion(tanda)
        for i, p in rechazadas.items():
            print(f"rechazado {i}: {p}", file=sys.stderr)
        validas = {i: e for i, e in tanda.items() if i not in rechazadas} if isinstance(tanda, dict) else {}
        nuevos, desconocidos = extraer(root, validas)  # las válidas se guardan aunque otras se rechacen
        generar(root)
        print(f"{nuevos} extracciones añadidas; rechazadas: {len(rechazadas)}; ids desconocidos: {desconocidos or 'ninguno'}")
        return 1 if rechazadas or desconocidos else 0
    if argv[:1] == ["--verificar"]:
        motivos = {}
        fallos = verificar(root, motivos)
        anotar(root, "titulares", {"verificacion": motivos})  # sin tocar «recogida»: anotar solo cambia los bloques que recibe
        generar(root)
        return 1 if fallos else 0
    _, fallos = recoger(root, datetime.date.today().isoformat())
    anotar(root, "titulares", {"recogida": fallos})
    generar(root)
    # con 27 peticiones, una sola palabra que falle no pone el job en rojo (se ve en estado.html); un tema, o todas las palabras, sí
    palabras = [f for f in fallos if f.startswith("consulta ")]
    return 1 if len(palabras) < len(fallos) or len(palabras) == len(CONSULTAS) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
