#!/usr/bin/env python3
"""Informe de la legislatura: último dato de cada indicador frente a la línea base del 29-11-2026.

Fija en data/legislatura/ lo que no cambia (línea base, contexto XV, política XV), guarda
cada día en data/AAAA-MM-DD/ el dato actual y genera site/legislatura/ (index, una página
por área y datos.csv). Es incremental e idempotente: solo pide lo que falta.
Uso: python3 legislatura.py
"""
import csv
import datetime
import io
import json
import os
import pathlib
import sys
import re
import statistics
import unicodedata
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from html import escape

from cunadeitor import call_tool, read_resource
from desgloses import POR_ID, recoger, render_desgloses
import comparar
import elecciones
import municipios as M
import pagina

BASE_DIA = "2026-11-29"
BASE_LIMITE = "2026-12-06"  # una edición posterior a esta ya no es «la del 29-N»
XV_DESDE, XV_HASTA = "2023-11-17", "2026-11-28"
BALANCE = {"presidente": "Sánchez", "desde_gobierno": "2023"}
RE_EMPIEZA = re.compile(r"empieza el (\d{4}-\d{2}-\d{2})")
SIN_DATOS = re.compile(r"Sin observaciones|no tiene datos")
RE_ERROR = re.compile(r'"error":"(.*?)"')
NIVELES = ("paises_ue", "comunidades")
NIVELES_BALANCE = ("comunidades", "provincias")  # las páginas de site/legislatura/territorios/
PREFIJO = {"comunidades": "ccaa-", "provincias": "prov-"}  # Madrid, Navarra, Ceuta… son comunidad y provincia a la vez
NOMBRE_NIVEL = {"comunidades": "las comunidades autónomas", "provincias": "las provincias"}
CATEGORIAS = [("mejor", "mejor"), ("peor", "peor"), ("sin_cambio", "sin cambio"),
              ("sin_dato_nuevo", "sin dato nuevo"), ("sin_valorar", "sin valorar"), ("sin_datos", "sin datos")]
HIST_COLS = ["fecha_vista", "id", "periodo", "valor", "revisado"]
CSV_COLS = ["id", "nombre", "seccion", "unidad", "base_periodo", "base_valor", "edicion_base", "actual_periodo",
            "actual_valor", "valoracion", "xv_al_empezar", "xv_al_acabar", "xv_valoracion", "interanual_base", "interanual_ahora",
            "valor_base_revisado", "parte_revision", "tipo_revision"]

TIPOS_REVISION = {"solo_revision": "solo revisión", "sobre_todo_revision": "sobre todo revisión", "en_parte": "en parte"}
CSS_PAGE = ".mejor{color:#060}.peor{color:#a00}.sin_cambio,.sin_dato_nuevo,.sin_valorar,.sin_datos{color:#666}"
PIE_PAGE = '<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0); cada indicador cita su fuente.\n<a href="index.html">Informe de la legislatura</a> · <a href="datos.csv">datos.csv</a> · <a href="../metodologia.html">Metodología</a> · <a href="../erratas.html">Erratas</a></p>'
PAGE = pagina.Plantilla(pagina.plantilla("../", "Legislatura", "{title}", PIE_PAGE, css=CSS_PAGE))


def redondear(x, decimales):
    """Redondea como los textos («84,05» con 1 decimal es 84,1): mitad hacia arriba, lejos del cero, sin errores de coma flotante."""
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)


def valorar(base, actual, mejor_si, decimales):
    if base["periodo"] == actual["periodo"]:
        return "sin_dato_nuevo"
    if base["valor"] is None or actual["valor"] is None:
        return "sin_valorar"
    if redondear(base["valor"], decimales) == redondear(actual["valor"], decimales):
        return "sin_cambio"
    if mejor_si not in ("sube", "baja"):  # nulo o «neutral»
        return "sin_valorar"
    sube = actual["valor"] > base["valor"]
    return "mejor" if sube == (mejor_si == "sube") else "peor"


MARCA_ESTACIONAL_TERR = ("Serie estacional con otro mes o trimestre que la línea base: sin serie por territorio, no se valora; el puesto sí se muestra.")
MARCA_ESTACIONAL = "Serie estacional: se valora el ritmo interanual, no el valor frente al 29-N"
YA_VARIACION = "ya es una variación anual"
CORRELACION_MINIMA = 0.5  # correlación media entre los perfiles anuales: el patrón tiene que repetirse
UMBRAL_ESTACIONAL = 0.6  # fuerza estacional (0-1) desde la que una serie se considera estacional
PERIODOS_ANIO = {"mensual": 12, "trimestral": 4}
RE_FECHA = re.compile(r"\d{4}-\d\d-\d\d")


def subperiodo(p):
    """El mes o trimestre dentro del año: «2026-11» → «11», «2026-Q3» → «Q3», «octubre de 2026» → «octubre de»."""
    p = str(p)
    m = re.fullmatch(r"\d{4}-(.+)", p)
    return m[1] if m else re.sub(r"\d{4}", "", p).strip()


def un_ano_antes(serie, periodo):
    """El punto de la serie un año antes de `periodo`: mismo mes, trimestre o año; en fechas, la más cercana a 365 días (±3)."""
    p = str(periodo)
    if RE_FECHA.fullmatch(p):
        objetivo = datetime.date.fromisoformat(p) - datetime.timedelta(days=365)
        cand = [(abs((datetime.date.fromisoformat(q[0]) - objetivo).days), q) for q in serie if RE_FECHA.fullmatch(str(q[0]))]
        cand = [c for c in cand if c[0] <= 3 and c[1][1] is not None]
        return min(cand, key=lambda c: c[0])[1] if cand else None
    m = re.fullmatch(r"(\d{4})(.*)", p)
    if not m:
        return None
    ant = f"{int(m[1]) - 1}{m[2]}"
    return next((q for q in serie if str(q[0]) == ant and q[1] is not None), None)


RE_RATIO = re.compile(r"por cada .*(resuelto|ingresado)")
UNIDADES_DIFERENCIA = {"años", "meses", "días", "hijos", "veces"}


def tipo_interanual(unidad):
    """(tipo, etiqueta): «puntos» (diferencia en puntos) para %, índices y base 100; «unidad» (diferencia en la unidad del
    indicador) para años, meses, días, hijos, veces, puntos y «por cada … resuelto»; «%» (cambio relativo) para cantidades."""
    u = (unidad or "").lower()
    if "%" in u or "= 100" in u or "índice" in u or u == "puntos":
        return "puntos", "puntos"
    if u in UNIDADES_DIFERENCIA or u.startswith("puntos") or RE_RATIO.search(u):
        return "unidad", unidad
    return "%", "%"


def interanual(serie, periodo, unidad):
    """Variación frente al mismo periodo un año antes: {periodo, desde, antes, ahora, valor, tipo, etiqueta}; None si falta algún dato.
    Diferencia (en puntos o en la unidad) o cambio relativo según `tipo_interanual`; el relativo no existe con base 0."""
    ahora = next((q[1] for q in serie if str(q[0]) == str(periodo) and q[1] is not None), None)
    previo = un_ano_antes(serie, periodo)
    if ahora is None or previo is None:
        return None
    tipo, etiqueta = tipo_interanual(unidad)
    if tipo != "%":
        valor = ahora - previo[1]
    elif previo[1] == 0:
        return None
    else:
        valor = (ahora - previo[1]) / abs(previo[1]) * 100
    return {"periodo": str(periodo), "desde": str(previo[0]), "antes": previo[1], "ahora": ahora, "valor": valor, "tipo": tipo, "etiqueta": etiqueta}


def decimales_interanual(tipo, decimales):
    return 1 if tipo == "%" else (2 if decimales is None else decimales)


def texto_interanual(i, decimales):
    if not i:
        return "sin dato"
    d = decimales_interanual(i["tipo"], decimales)
    return f"{i['valor']:+.{d}f} {i['etiqueta']}".replace(".", ",")


def residuos(serie, frecuencia):
    """(idx, resid, m): el resto de cada punto tras quitar la tendencia con la media móvil centrada 2×12 (2×4); None si la serie
    no sirve (no es mensual ni trimestral, tiene huecos o menos de 3 años)."""
    m = PERIODOS_ANIO.get(frecuencia)
    if not m or any(len(p) < 2 or p[1] is None for p in serie):
        return None
    try:
        idx = [int(str(p[0])[:4]) * m + int(re.sub(r"\D", "", str(p[0])[5:])) for p in serie]
    except ValueError:
        return None
    if len(serie) < 3 * m or any(b - a != 1 for a, b in zip(idx, idx[1:])):
        return None
    x, h = [p[1] for p in serie], m // 2
    return idx, {t: x[t] - (0.5 * x[t - h] + sum(x[t - h + 1:t + h]) + 0.5 * x[t + h]) / m for t in range(h, len(x) - h)}, m


def fuerza_estacional(serie, frecuencia):
    """Fuerza de la estacionalidad (0-1) de una serie mensual o trimestral con al menos 3 años seguidos; None si no se puede.
    Método: se quita la tendencia con la media móvil centrada de 12 (o 4) puntos (2×12, 2×4), la parte estacional es la media
    por mes (o trimestre) de lo que queda, centrada, y fuerza = max(0, 1 - var(resto) / var(estacional + resto))."""
    r = residuos(serie, frecuencia)
    if not r:
        return None
    idx, resid, m = r
    medias = {k: statistics.fmean(v) for k in range(m) if (v := [x for t, x in resid.items() if idx[t] % m == k])}
    centro = statistics.fmean(medias.values())
    resto = [x - (medias[idx[t] % m] - centro) for t, x in resid.items()]
    total = statistics.pvariance(list(resid.values()))
    return max(0.0, 1 - statistics.pvariance(resto) / total) if total > 0 else None


def correlacion_anual(serie, frecuencia):
    """Correlación media entre los perfiles de años consecutivos (bloques de 12 o 4 puntos del resto sin tendencia, ordenados por
    mes o trimestre). Un patrón que se repite da valores altos; un escalón de un solo año, bajos. None con menos de 2 bloques."""
    r = residuos(serie, frecuencia)
    if not r:
        return None
    idx, resid, m = r
    ts = sorted(resid)
    bloques = [sorted(ts[k:k + m], key=lambda t: idx[t] % m) for k in range(0, len(ts) - m + 1, m)]
    perfiles = [[resid[t] for t in b] for b in bloques]
    if len(perfiles) < 2:
        return None
    def corr(a, b):
        try:
            return statistics.correlation(a, b)
        except statistics.StatisticsError:  # un perfil plano no se repite
            return 0.0
    cs = [corr(perfiles[i], perfiles[j]) for i in range(len(perfiles)) for j in range(i + 1, len(perfiles))]
    return statistics.fmean(cs)


def estacionalidad(serie, periodo):
    """{fuerza, correlacion, estacional, frecuencia} de un indicador mensual o trimestral; None si el periodo no es ninguno de los dos.
    Estacional: fuerza >= UMBRAL_ESTACIONAL y patrón que se repite (correlación entre años >= CORRELACION_MINIMA)."""
    p = str(periodo)
    frec = "trimestral" if re.fullmatch(r"\d{4}-Q\d", p) else "mensual" if re.fullmatch(r"\d{4}-\d\d", p) else None
    if not frec:
        return None
    f, c = fuerza_estacional(serie, frec), correlacion_anual(serie, frec)
    return {"fuerza": None if f is None else round(f, 3), "correlacion": None if c is None else round(c, 3),
            "estacional": f is not None and c is not None and f >= UMBRAL_ESTACIONAL and c >= CORRELACION_MINIMA, "frecuencia": frec}


def valoracion(b, a, estacional=False):
    """(valoración, ritmo). Un indicador estacional con otro mes o trimestre del año que la línea base se valora por su ritmo
    interanual (el de la base frente al de ahora, con la serie actual); si falta alguno, «sin_valorar». ritmo es None si no se usa."""
    if not estacional or a.get("ya_variacion_anual") or b["periodo"] == a["periodo"] or subperiodo(b["periodo"]) == subperiodo(a["periodo"]):
        return valorar(b, a, b["mejor_si"], b["decimales"]), None
    unidad = b["unidad"] + (" índice" if "ndice" in b.get("nombre", "") else "")
    ib, ia = interanual(a["serie"], b["periodo"], unidad), interanual(a["serie"], a["periodo"], unidad)
    ritmo = {"base": ib, "ahora": ia}
    if not ib or not ia:
        return "sin_valorar", ritmo
    d = decimales_interanual(ia["tipo"], b["decimales"])
    return valorar({"periodo": b["periodo"], "valor": ib["valor"]}, {"periodo": a["periodo"], "valor": ia["valor"]}, b["mejor_si"], d), ritmo


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def leer(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def guardar(path, datos, compacto=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")) if compacto else json.dumps(datos, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    os.replace(tmp, path)  # un corte no deja el fichero fijado a medias


def motivo(e):
    m = RE_ERROR.search(str(e))
    return m.group(1) if m else str(e)[:200]


class SinBase(RuntimeError):
    """El historial del indicador empieza después de BASE_LIMITE: respuesta definitiva, nunca tendrá línea base."""
    def __init__(self, desde):
        super().__init__(f"el historial empieza el {desde}, después de {BASE_LIMITE}")
        self.desde = desde


def completar(path, claves, fetch, compacto=False, sin_base=None):
    """Pide solo las claves que faltan en path (nunca sobrescribe) y devuelve (datos, fallos).
    sin_base: ruta de un fichero fijado y acumulativo {id: desde}: sus ids no se piden, y las claves en las que fetch lanza SinBase se añaden (nunca se borran) y no son fallo."""
    datos, fallos, nuevos = leer(path), {}, 0
    definitivos = leer(sin_base) if sin_base else {}
    nuevos_def = 0
    try:
        for k in [k for k in claves if k not in datos and k not in definitivos]:
            try:
                datos[k] = fetch(k)
                nuevos += 1
            except SinBase as e:
                definitivos[k] = e.desde
                nuevos_def += 1
                if nuevos_def % 25 == 0:
                    guardar(sin_base, definitivos, True)
            except Exception as e:  # el fallo se reintenta en la siguiente ejecución
                fallos[k] = motivo(e)
                print("fallo", k, fallos[k])
            if nuevos and nuevos % 25 == 0:
                guardar(path, datos, compacto)
    finally:
        if nuevos:
            guardar(path, datos, compacto)
        if nuevos_def:
            guardar(sin_base, definitivos, True)
    return datos, fallos


def fijar(path, fetch, fallos):
    """Devuelve lo guardado en path, o lo pide una vez y lo guarda. None si falla (y lo anota en fallos)."""
    if path.exists():
        return leer(path)
    try:
        datos = fetch()
    except Exception as e:
        fallos[path.name] = motivo(e)
        print("fallo", path.name, fallos[path.name])
        return None
    guardar(path, datos)
    return datos


def consultar_base(id_):
    """La edición del 29-N; si el historial empieza después (pero dentro del margen), esa."""
    dia = BASE_DIA
    while True:
        try:
            return dia, call_tool("consultar_indicador", {"indicador": id_, "publicado_el": dia})
        except RuntimeError as e:
            m = RE_EMPIEZA.search(str(e))
            if dia == BASE_DIA and m and m.group(1) > BASE_LIMITE:
                raise SinBase(m.group(1)) from e
            if dia != BASE_DIA or not m or not BASE_DIA <= m.group(1) <= BASE_LIMITE:
                raise
            dia = m.group(1)


def base_indicador(c):
    dia, r = consultar_base(c["id"])
    mejor_si = call_tool("consultar_indicador", {"indicador": c["id"], "max_puntos": 2}).get("mejor_si")
    u = r["ultimo_dato"]
    return {"id": c["id"], "nombre": c["nombre"], "seccion": c["seccion"], "unidad": c["unidad"],
            "mejor_si": mejor_si, "decimales": 2 if r["indicador"].get("decimales") is None else r["indicador"]["decimales"], "edicion": dia,
            "periodo": u["periodo"], "valor": u["valor"], "texto": u["texto"]}


def dato_actual(id_):
    r = call_tool("consultar_indicador", {"indicador": id_, "desde": "2023", "max_puntos": 60})
    u = r["ultimo_dato"]
    out = {"periodo": u["periodo"], "valor": u["valor"], "texto": u["texto"], "serie": r["serie"]["puntos"]}
    if (r.get("indicador") or {}).get("nombre"):  # para nombrar los indicadores que no están en la línea base
        out["nombre"] = r["indicador"]["nombre"]
    if r.get("contexto_historico"):  # récords y mínimos; solo si los hay
        out["contexto_historico"] = r["contexto_historico"]
    if r.get("variacion_anual"):  # la del MCP (texto, comparado_con, sentido), para contrastarla con la calculada
        out["variacion_anual"] = r["variacion_anual"]
        if YA_VARIACION in (r["variacion_anual"].get("texto") or ""):  # el propio valor ya es una variación anual (IPC, PIB…)
            out["ya_variacion_anual"] = True
    return out


def contexto_xv(leg):
    """Balance XV: principales (sin todos) y, por área, todos. Devuelve (principales, {id: entrada}, fallos)."""
    fallos = {}
    principales = fijar(leg / "xv-principales.json", lambda: call_tool("balance_presidente", BALANCE), fallos)
    por_id = {}
    for area in (principales or {}).get("areas", []):
        def pedir(area=area):
            r = call_tool("balance_presidente", {**BALANCE, "area": area, "todos": True})
            return {"consulta": datetime.date.today().isoformat(), "periodo_analizado": r["periodo_analizado"],
                    "aviso_de_contexto": r["aviso_de_contexto"], "indicadores": r["indicadores"]}
        d = fijar(leg / "xv" / f"{slug(area)}.json", pedir, fallos)
        por_id.update({i["indicador"]: {**i, "consulta": d["consulta"]} for i in (d or {}).get("indicadores", [])})
    return principales, por_id, fallos


def periodo_anterior(p):
    if m := re.fullmatch(r"(\d{4})-Q([1-4])", p):
        y, q = int(m[1]), int(m[2])
        return f"{y}-Q{q - 1}" if q > 1 else f"{y - 1}-Q4"
    if m := re.fullmatch(r"(\d{4})-(\d{2})", p):
        y, mes = int(m[1]), int(m[2])
        return f"{y}-{mes - 1:02d}" if mes > 1 else f"{y - 1}-12"
    return str(int(p) - 1) if re.fullmatch(r"\d{4}", p) else None


def territorio(id_, nivel, periodo):
    """Eurostat va por detrás del dato nacional: para la UE se prueban hasta 2 periodos anteriores."""
    for _ in range(3 if nivel == "paises_ue" else 1):
        try:
            r = call_tool("comparar_territorios", {"indicador": id_, "nivel": nivel, "periodo": periodo})
            break
        except RuntimeError as e:
            if not SIN_DATOS.search(str(e)):
                raise
            periodo = periodo_anterior(periodo) if "Sin observaciones" in str(e) else None
            if periodo is None:
                return None
    else:
        return None
    if nivel == "paises_ue":
        es = next((x for x in r["clasificacion"] if x.get("es_espana")), None)
        return {"periodo": periodo, "puesto": es["puesto"], "de": r["territorios_con_dato"],
                "orden": r["orden"]} if es else None
    return {"periodo": periodo, "valores": {x["nombre"]: x["valor"] for x in r["clasificacion"]
                                            if not x.get("referencia") and x.get("valor") is not None}}


def territorios(id_, periodo):
    return {n: territorio(id_, n, periodo) for n in NIVELES}


def ids_territoriales(catalogo_ids, fallos=None):
    """Indicadores del catálogo que `consultar_territorio` lista para una comunidad y una provincia (unión ordenada)."""
    def recoger(x, out):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("indicador", "id") and isinstance(v, str) and v in catalogo_ids:
                    out.add(v)
                recoger(v, out)
        elif isinstance(x, list):
            for v in x:
                recoger(v, out)
    out = set()
    try:
        for tipo in ("comunidad", "provincia"):
            recoger(call_tool("consultar_territorio", {"lugar": "Madrid", "tipo": tipo}), out)
    except Exception as e:
        if fallos is not None:
            fallos["ids_territoriales"] = motivo(e)
        print("fallo ids_territoriales", motivo(e))
        return []
    return sorted(out)


def balance_territorial(id_, nivel, periodo):
    """Todos los territorios de un nivel en una llamada, en el periodo exacto (sin reintentar periodos anteriores):
    {periodo, orden, de, espana, territorios: {nombre: {puesto, valor, texto}}}. None si el nivel no tiene datos."""
    try:
        r = call_tool("comparar_territorios", {"indicador": id_, "nivel": nivel, "periodo": periodo})
    except RuntimeError as e:
        if SIN_DATOS.search(str(e)):
            return None
        raise
    terr = {x["nombre"]: {k: x[k] for k in ("puesto", "valor", "texto")} for x in r["clasificacion"]
            if not x.get("referencia") and x.get("valor") is not None}
    es = next((x for x in r["clasificacion"] if x.get("referencia")), None)
    return {"periodo": periodo, "orden": r["orden"], "de": r["territorios_con_dato"],
            "espana": es["texto"] if es else None, "territorios": terr} if terr else None


def balance_territorios(id_, periodo):
    return {n: balance_territorial(id_, n, periodo) for n in NIVELES_BALANCE}


def n_leyes(tipo):
    return call_tool("buscar_leyes", {"desde": XV_DESDE, "hasta": XV_HASTA, "tipo": tipo, "limite": 1})["encontradas"]


def iniciativas_aprobadas():
    r = call_tool("iniciativas_legislativas", {"desde": XV_DESDE, "hasta": XV_HASTA, "estado": "aprobada", "limite": 50})
    return {"encontradas": r["encontradas"], "devueltas": len(r["iniciativas"]),
            "por_autor": dict(Counter(i["autor"] for i in r["iniciativas"]))}


def votaciones_decretos(resultado):
    """Votaciones de convalidación o derogación, sin las de tramitación como proyecto de ley.
    Todas comparten `tipo`; se distinguen por el asunto. Se pide por años porque el máximo es 50."""
    n = 0
    for desde, hasta in [(XV_DESDE, "2023-12-31"), ("2024-01-01", "2024-12-31"), ("2025-01-01", "2025-12-31"), ("2026-01-01", XV_HASTA)]:
        r = call_tool("buscar_votaciones", {"desde": desde, "hasta": hasta, "tipo": "decretos-leyes", "resultado": resultado, "limite": 50})
        if r["encontradas"] > len(r["votaciones"]):
            raise RuntimeError(f"hay {r['encontradas']} votaciones entre {desde} y {hasta} y solo se devuelven {len(r['votaciones'])}")
        n += sum(not v["asunto"].startswith("Tramitación") for v in r["votaciones"])
    return n


def presupuesto(ano):
    r = call_tool("presupuestos_del_estado", {"ano": ano, "limite": 1})
    return {"ano": ano, "situacion": r["situacion"], "total_texto": r["total_texto"]}


def normas_desde_29n():
    r = call_tool("buscar_leyes", {"desde": BASE_DIA, "limite": 50})
    return {"encontradas": r["encontradas"], "normas": [{k: n.get(k) for k in ("titulo", "fecha", "enlace")} for n in r["leyes"]]}


CLAVES_SEGUIMIENTO = ("situacion:str", "pasos_hasta_el_gobierno[].paso:str", "pasos_hasta_el_gobierno[].estado:str", "pasos_hasta_el_gobierno[].fecha:str?",
                      "dias_en_funciones:int", "dias_hasta_tener_gobierno.ahora.elecciones:str", "dias_hasta_tener_gobierno.ahora.dias:int",
                      "dias_hasta_tener_gobierno.ahora.terminado:bool", "dias_hasta_tener_gobierno.antes[].elecciones:str", "dias_hasta_tener_gobierno.antes[].dias:int",
                      "dias_hasta_tener_gobierno.antes[].nota:str?", "dias_hasta_tener_gobierno.como_se_cuenta:str", "dias_hasta_tener_gobierno.fuente",
                      "marcador.que_es:str", "marcador.datos[].id:str", "marcador.datos[].nombre:str", "marcador.datos[].texto:str", "marcador.datos[].valor:num?",
                      "marcador.datos[].unidad:str?", "marcador.datos[].periodo:str?", "marcador.datos[].fuente?", "aviso:str?")


def es_texto(x):
    return isinstance(x, str) and bool(x.strip())


def es_entero(x):
    return isinstance(x, int) and not isinstance(x, bool)


def es_numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf")


def texto_o_nada(x):
    return x if isinstance(x, str) else None


def fuente_de(x):
    """Una fuente que puede venir como texto o como {nombre, url}: se guarda con solo esas dos claves."""
    if isinstance(x, dict):
        return {k: x[k] for k in ("nombre", "url") if isinstance(x.get(k), str)}
    return {"nombre": x} if isinstance(x, str) else {}


def exige(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def seguimiento():
    r = call_tool("seguimiento_del_gobierno", {})
    d = r.get("dias_hasta_tener_gobierno")
    m = r.get("marcador")
    exige(es_entero(r.get("dias_en_funciones")), "dias_en_funciones no es un entero")
    exige(isinstance(d, dict) and isinstance(d.get("ahora"), dict), "falta dias_hasta_tener_gobierno.ahora")
    a = d["ahora"]
    exige(es_texto(a.get("elecciones")) and es_entero(a.get("dias")) and isinstance(a.get("terminado"), bool), "dias_hasta_tener_gobierno.ahora incompleto")
    exige(isinstance(d.get("antes"), list) and all(isinstance(x, dict) and es_texto(x.get("elecciones")) and es_entero(x.get("dias")) for x in d["antes"]), "dias_hasta_tener_gobierno.antes incompleto")
    exige(es_texto(d.get("como_se_cuenta")), "falta como_se_cuenta")
    exige(isinstance(m, dict) and es_texto(m.get("que_es")) and isinstance(m.get("datos"), list), "falta marcador")
    exige(all(isinstance(x, dict) and es_texto(x.get("id")) and es_texto(x.get("nombre")) and es_texto(x.get("texto")) and (x.get("valor") is None or es_numero(x["valor"]))
              for x in m["datos"]), "un dato del marcador está incompleto")
    return {"situacion": r["situacion"], "pasos": [{k: p.get(k) for k in ("paso", "fecha", "estado")} for p in r["pasos_hasta_el_gobierno"]],
            "dias_en_funciones": r["dias_en_funciones"],
            "dias_hasta_tener_gobierno": {"ahora": {k: a[k] for k in ("elecciones", "dias", "terminado")},
                                          "antes": [{"elecciones": x["elecciones"], "dias": x["dias"], "nota": texto_o_nada(x.get("nota"))} for x in d["antes"]],
                                          "como_se_cuenta": d["como_se_cuenta"], "fuente": fuente_de(d.get("fuente"))},
            "marcador": {"que_es": m["que_es"],
                         "datos": [{**{k: x.get(k) for k in ("id", "nombre", "texto", "valor")}, "unidad": texto_o_nada(x.get("unidad")), "periodo": texto_o_nada(x.get("periodo")),
                                    "fuente": texto_o_nada(x.get("fuente"))} for x in m["datos"]]},
            "aviso": texto_o_nada(r.get("aviso"))}


def cis(**args):
    r = call_tool("barometro_cis", args)
    return {"barometro": r["barometro"], "problemas": r["principales_problemas_de_espana"]}


def cis_base():
    lista = call_tool("barometro_cis", {"ver": "lista"})["barometros"]
    antes = [b for b in lista if b["fecha"] < BASE_DIA and b["titulo"].startswith("Barómetro")]
    return cis(estudio=max(antes, key=lambda b: b["fecha"])["estudio"])


def escanos():
    r = call_tool("congreso_de_los_diputados", {})
    return {**{k: r.get(k) for k in ("legislatura", "estado", "nota", "escanos", "mayoria_absoluta", "participacion", "fuente")},
            "reparto": [{k: p.get(k) for k in ("partido", "escanos", "voto_pct", "cambio_de_escanos")} for p in r["reparto"]]}


def gobierno():
    """Se pide cada día, pero solo se muestra cuando hay presidente nombrado (Gobierno nuevo investido)."""
    r = call_tool("gobierno", {})
    return {"situacion": r["situacion"], "investido": bool(r["legislatura"].get("presidente_nombrado")), "presidente": r["presidente"],
            "ministros": [{k: m.get(k) for k in ("nombre", "cargo", "partido")} for m in r["vicepresidentes_y_ministros"]]}


CLAVES_COMUNIDADES = ("gobiernos_autonomicos:list", "gobiernos_autonomicos[].comunidad:str", "gobiernos_autonomicos[].presidente:str", "gobiernos_autonomicos[].partido:str",
                      "gobiernos_autonomicos[].preside_desde?", "gobiernos_autonomicos[].partidos_en_el_gobierno:list?", "gobiernos_autonomicos[].tipo_de_gobierno:str?",
                      "gobiernos_autonomicos[].ultimas_elecciones?", "gobiernos_autonomicos[].fuente_toma_de_posesion:str?", "comprobado_el:str?", "fuente?")


def comunidades():
    """Quién gobierna cada comunidad autónoma (`gobierno` con ver=comunidades). No se guarda `como_gobierna`: es texto libre."""
    r = call_tool("gobierno", {"ver": "comunidades"})
    lista = r.get("gobiernos_autonomicos")
    exige(isinstance(lista, list) and lista, "falta la lista gobiernos_autonomicos")
    exige(all(isinstance(g, dict) and es_texto(g.get("comunidad")) and es_texto(g.get("presidente")) and es_texto(g.get("partido")) for g in lista),
          "un gobierno autonómico no trae comunidad, presidente o partido")
    cuando = lambda x: x if isinstance(x, (str, int)) and not isinstance(x, bool) else None
    return {"comprobado_el": texto_o_nada(r.get("comprobado_el")), "fuente": fuente_de(r.get("fuente")),
            "gobiernos": [{"comunidad": g["comunidad"], "presidente": g["presidente"], "partido": g["partido"], "preside_desde": texto_o_nada(g.get("preside_desde")),
                           "partidos_en_el_gobierno": [p for p in g.get("partidos_en_el_gobierno") or [] if isinstance(p, str)],
                           "tipo_de_gobierno": texto_o_nada(g.get("tipo_de_gobierno")), "ultimas_elecciones": cuando(g.get("ultimas_elecciones")),
                           "fuente_toma_de_posesion": texto_o_nada(g.get("fuente_toma_de_posesion"))} for g in lista]}


# Cómo llama la fuente a cada comunidad (sin tildes ni mayúsculas, con los guiones sin espacios) y cómo la llamamos nosotros, que es el nombre de su página.
NOMBRES_COMUNIDAD = {
    "andalucia": "Andalucía", "aragon": "Aragón", "asturias": "Asturias", "principado de asturias": "Asturias", "asturias, principado de": "Asturias",
    "baleares": "Baleares", "illes balears": "Baleares", "islas baleares": "Baleares", "balears, illes": "Baleares",
    "canarias": "Canarias", "cantabria": "Cantabria", "castilla y leon": "Castilla y León", "castilla-la mancha": "Castilla-La Mancha",
    "cataluna": "Cataluña", "catalunya": "Cataluña", "comunidad valenciana": "Comunidad Valenciana", "comunitat valenciana": "Comunidad Valenciana",
    "extremadura": "Extremadura", "galicia": "Galicia", "la rioja": "La Rioja", "rioja, la": "La Rioja", "madrid": "Madrid", "comunidad de madrid": "Madrid",
    "madrid, comunidad de": "Madrid", "murcia": "Murcia", "region de murcia": "Murcia", "murcia, region de": "Murcia",
    "navarra": "Navarra", "comunidad foral de navarra": "Navarra", "navarra, comunidad foral de": "Navarra",
    "pais vasco": "País Vasco", "euskadi": "País Vasco", "pais vasco/euskadi": "País Vasco",
    "ceuta": "Ceuta", "ciudad de ceuta": "Ceuta", "ciudad autonoma de ceuta": "Ceuta", "melilla": "Melilla", "ciudad de melilla": "Melilla", "ciudad autonoma de melilla": "Melilla",
}


def comunidad_de_pagina(nombre):
    """El nombre de nuestra página de comunidad para un nombre de la fuente; None si no casa."""
    n = unicodedata.normalize("NFKD", nombre or "").encode("ascii", "ignore").decode().lower()
    return NOMBRES_COMUNIDAD.get(re.sub(r"\s*-\s*", "-", re.sub(r"\s+", " ", n)).strip())


def quien_gobierna(bloque):
    """({nombre de nuestra página: gobierno}, comprobado_el, fuente, [nombres de la fuente que no casan]); None si no hay bloque."""
    if not bloque or not bloque.get("gobiernos"):
        return None
    por_pagina, sin_casar = {}, []
    for g in bloque["gobiernos"]:
        n = comunidad_de_pagina(g["comunidad"])
        if n:
            por_pagina[n] = g
        else:
            sin_casar.append(g["comunidad"])
    if sin_casar:
        print("comunidades de la fuente sin página:", ", ".join(sin_casar))
    return por_pagina, bloque.get("comprobado_el"), bloque.get("fuente") or {}, sin_casar


def fecha_o_texto(x):
    return fecha_corta(x) if isinstance(x, str) and RE_FECHA.fullmatch(x) else (x or "")


def render_quien_gobierna(nombre, quien):
    """Bloque «Quién gobierna» de la página de una comunidad; "" si no hay datos de ninguna."""
    if not quien:
        return ""
    por_pagina, comprobado, fuente, _ = quien
    g = por_pagina.get(nombre)
    cuerpo = '<h2 id="quien-gobierna">Quién gobierna</h2>'
    if not g:
        return cuerpo + f"<p>La fuente no incluye el gobierno de {escape(nombre)}. Contexto: no se relaciona con los datos de esta página.</p>"
    partidos = ", ".join(escape(p) for p in g["partidos_en_el_gobierno"])
    toma = g.get("fuente_toma_de_posesion") or ""
    enlace_toma = f' <a href="{escape(toma)}">Toma de posesión</a>.' if toma.startswith(("http://", "https://")) else ""
    origen = f' Fuente: <a href="{escape(fuente["url"])}">{escape(fuente.get("nombre") or fuente["url"])}</a>' if fuente.get("url") else (f" Fuente: {escape(fuente['nombre'])}" if fuente.get("nombre") else "")
    cuerpo += (f"<p>Presidente: {escape(g['presidente'])} ({escape(g['partido'])})"
               + (f", desde el {escape(fecha_o_texto(g['preside_desde']))}" if g.get("preside_desde") else "") + "."
               + (f" Tipo de gobierno: {escape(g['tipo_de_gobierno'])}." if g.get("tipo_de_gobierno") else "")
               + (f" Partidos en el gobierno: {partidos}." if partidos else "")
               + (f" Últimas elecciones: {escape(str(fecha_o_texto(g['ultimas_elecciones'])))}." if g.get("ultimas_elecciones") else "")
               + f"{enlace_toma}{origen}{(' (comprobado el ' + escape(fecha_o_texto(comprobado)) + ')') if comprobado else ''}.</p>"
               "<p>Contexto: no se relaciona con los datos de esta página.</p>")
    return cuerpo


def votaciones_xvi():
    r = call_tool("buscar_votaciones", {"desde": BASE_DIA, "limite": 50})
    return {"encontradas": r["encontradas"], "votaciones": [{k: v.get(k) for k in ("fecha", "asunto", "resultado", "votos")} for v in r["votaciones"]]}


POLITICA_XV = {
    "leyes": lambda: {t: n_leyes(t) for t in ("ley", "ley-organica", "real-decreto-ley")},
    "iniciativas_aprobadas": iniciativas_aprobadas,
    "votaciones_decretos_ley": lambda: {r: votaciones_decretos(r) for r in ("aprobada", "rechazada")},
    "presupuestos": lambda: [presupuesto(a) for a in range(2023, 2027)],
}
POLITICA_HOY = {"seguimiento": seguimiento, "escanos": escanos, "gobierno": gobierno, "comunidades": comunidades, "normas": normas_desde_29n,
                "votaciones_xvi": votaciones_xvi, "cis_actual": cis}


MAX_FALLOS_ESTADO = 20  # motivos que se guardan por bloque en data/estado.json


def anotar(root, script, fallos, hoy=None):
    """Registra en data/estado.json el resultado de cada bloque de un script: fallos = {bloque: {clave: motivo}}.
    Solo fechas (no horas), para no generar un commit por ejecución. Llamarlo con todos los bloques, también los vacíos."""
    hoy = (hoy or datetime.date.today()).isoformat()
    path = root / "data" / "estado.json"
    datos = leer(path)
    previos = datos.setdefault("scripts", {}).setdefault(script, {})
    for bloque, f in fallos.items():
        f = f or {}
        previos[bloque] = {"ultima_ejecucion": hoy,
                           "ultima_sin_fallos": previos.get(bloque, {}).get("ultima_sin_fallos") if f else hoy,
                           "n_fallos": len(f), "fallos": dict(list(f.items())[:MAX_FALLOS_ESTADO])}
    guardar(path, datos)


def cambio(b, a):
    if b["periodo"] == a["periodo"] or b["valor"] is None or a["valor"] is None:
        return ""
    return f"{diferencia(a['valor'], b['valor'], b.get('decimales'))} {b['unidad']}"


def diferencia(ahora, antes, decimales=None):
    """Texto «+1,5» de ahora - antes con los dos valores ya redondeados a `decimales` (lo que ve el lector; sin decimales, tal cual) y el cero sin signo."""
    r = (lambda x: redondear(x, decimales)) if decimales is not None else (lambda x: Decimal(str(x)))
    d = r(ahora) - r(antes)
    return (str(d) if d == 0 else format(d, "+f")).replace(".", ",")


def revision_base(base, actual):
    """Si el valor que la serie actual da hoy al periodo de la línea base es otro (al redondear a `decimales`), la revisión del pasado:
    {periodo, antes, revisado, parte_revision, parte_dato_nuevo, tipo} con Decimals redondeados. None si el periodo no está en la serie,
    si no cambia o si falta algún valor. tipo: «solo_revision» (mismo periodo que la base), «sobre_todo_revision» (la revisión pesa al menos
    lo que el dato nuevo) o «en_parte». La valoración no usa esto."""
    dec = base["decimales"]
    revisado = next((p[1] for p in actual.get("serie") or [] if p and str(p[0]) == str(base["periodo"])), None)
    if revisado is None or base["valor"] is None or actual["valor"] is None:
        return None
    antes, rev = Decimal(str(base["valor"])), Decimal(str(revisado))
    if redondear(antes, dec) == redondear(rev, dec):
        return None
    # todo sale de los valores ya redondeados, los que se ven: las partes cuadran con ellos y suman el total
    antes, rev, ahora = redondear(antes, dec), redondear(rev, dec), redondear(actual["valor"], dec)
    parte_rev, parte_nuevo = rev - antes, ahora - rev
    tipo = ("solo_revision" if actual["periodo"] == base["periodo"]
            else "sobre_todo_revision" if abs(parte_rev) >= abs(parte_nuevo) else "en_parte")
    return {"periodo": base["periodo"], "antes": antes, "revisado": rev,
            "parte_revision": parte_rev, "parte_dato_nuevo": parte_nuevo, "tipo": tipo}


def num_es(d, signo=False):
    """Con punto de miles y coma decimal, como `miles` de municipios.py pero con decimales. El cero no lleva signo (nunca «-0,0» ni «+0,00»)."""
    if d == 0:
        d, signo = abs(d), False
    return (f"{d:+,f}" if signo else f"{d:,f}").replace(",", "\0").replace(".", ",").replace("\0", ".")


def num_u(d, unidad, signo=False):
    """Como `cambio`: el número y la unidad del indicador tras un espacio."""
    return f"{num_es(d, signo)} {unidad}"


def nota_revision(f):
    """Frase para la ficha de un indicador con la base revisada; "" si no hay revisión."""
    r = f.get("rev")
    if not r:
        return ""
    u = f["b"]["unidad"]
    txt = (f"Revisión del dato de la base: el de {r['periodo']} era {num_u(r['antes'], u)} y ahora es {num_u(r['revisado'], u)} "
           f"({num_u(r['parte_revision'], u, True)}). ")
    if r["tipo"] == "solo_revision":
        txt += "No hay dato nuevo: todo el cambio es una revisión del mismo periodo."
    else:
        txt += (f"Del cambio total ({num_u(r['parte_revision'] + r['parte_dato_nuevo'], u, True)}), "
                f"{num_u(r['parte_revision'], u, True)} viene de esa revisión y {num_u(r['parte_dato_nuevo'], u, True)} del dato nuevo.")
    return txt


def historico(snapshots):
    """snapshots: [(fecha, {id: {periodo, valor}})] por orden de fecha, la línea base la primera.
    Devuelve {id: [{fecha, periodo, valor, revisado}]} con solo lo que cambia: periodo nuevo o valor revisado."""
    ultimo, periodos, out = {}, {}, {}
    for fecha, snap in snapshots:
        for id_, d in snap.items():
            if ultimo.get(id_) == (d["periodo"], d["valor"]):  # igual que la copia inmediatamente anterior
                continue
            vistos = periodos.setdefault(id_, set())
            out.setdefault(id_, []).append({"fecha": fecha, "periodo": d["periodo"], "valor": d["valor"],
                                            "revisado": d["periodo"] in vistos})
            vistos.add(d["periodo"])
            ultimo[id_] = (d["periodo"], d["valor"])
    return out


def novedades(anterior, actual):
    """Ids cuyo periodo o valor ha cambiado entre dos copias: [(id, antes, ahora)]."""
    return [(i, anterior[i], a) for i, a in actual.items()
            if i in anterior and (anterior[i]["periodo"], anterior[i]["valor"]) != (a["periodo"], a["valor"])]


def cargar_copias(root):
    """[(fecha, {id: indicador})] por orden. Los campos que no cambian entre copias (serie, contexto…) comparten objeto con la última aparición del
    indicador: un año de copias idénticas ocupaba 1,1 GB en memoria. Se comparan con su tipo (6 y 6.0 son distintos); los consumidores no los modifican."""
    out, ultimo, reprs = [], {}, {}  # ultimo: id -> última aparición (un indicador puede faltar un día); reprs: (id, campo) -> (objeto, repr)
    for p in sorted((root / "data").glob("????-??-??/indicadores.json")):
        copia = leer(p)
        for id_, v in copia.items():
            a = ultimo.get(id_)
            if isinstance(v, dict) and isinstance(a, dict):
                nuevo = {k: a[k] if k in a and _mismo(a[k], w, reprs, (id_, k)) else w for k, w in v.items()}
                if list(nuevo) == list(a) and all(nuevo[k] is a[k] for k in nuevo):
                    nuevo = a
                copia[id_] = nuevo
        ultimo.update(copia)
        out.append((p.parent.name, copia))
    return out


def _mismo(x, y, reprs, clave):
    """Igual y del mismo tipo en todo el valor (== daría 1 == 1.0 == True); los float, también por su repr (0.0 y -0.0 son ==); en listas y dicts, por su repr, que se guarda para no repetirlo."""
    if type(x) is not type(y) or x != y:
        return False
    if isinstance(x, float):
        return repr(x) == repr(y)
    if not isinstance(x, (list, dict)):
        return True
    r = reprs.get(clave)
    if r is None or r[0] is not x:
        r = reprs[clave] = (x, repr(x))
    return r[1] == repr(y)


def filas(catalogo, base, actual, xv, hist=None, estac=frozenset()):
    out = []
    for c in catalogo:
        b, a = base.get(c["id"]), actual.get(c["id"])
        est = c["id"] in estac
        val, ritmo = valoracion(b, a, est) if b and a else ("sin_datos", None)
        unidad = c["unidad"] + (" índice" if "ndice" in c["nombre"] else "")
        out.append({"c": c, "b": b, "a": a, "xv": xv.get(c["id"]), "val": val, "cambio": cambio(b, a) if b and a else "",
                    "rev": revision_base(b, a) if b and a else None, "hist": (hist or {}).get(c["id"], []), "est": est, "ritmo": ritmo, "ya_va": bool(a and a.get("ya_variacion_anual")),
                    "ia_ahora": interanual(a["serie"], a["periodo"], unidad) if a and not a.get("ya_variacion_anual") else None,
                    "ia_base": interanual(a["serie"], b["periodo"], unidad) if a and b and not a.get("ya_variacion_anual") else None})
    return out


def sparkline(puntos, base_periodo=None, etiqueta="", decimales=None):
    """SVG en línea de 160×36: España (continua), media UE si hay (discontinua) y línea base (vertical). "" con menos de 3 valores."""
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    pts = [p for p in puntos if len(p) > 1 and num(p[1])]
    if len(pts) < 3:
        return ""
    ue = [(i, p[2]) for i, p in enumerate(pts) if len(p) > 2 and num(p[2])]
    vals = [p[1] for p in pts] + [v for _, v in ue]
    lo, hi, ancho, alto, m = min(vals), max(vals), 160, 36, 3
    x = lambda i: round(m + (ancho - 2 * m) * i / (len(pts) - 1), 1)
    y = lambda v: round(alto - m - (alto - 2 * m) * ((v - lo) / (hi - lo) if hi > lo else .5), 1)
    linea = lambda xs, extra: f'<polyline points="{" ".join(f"{a},{b}" for a, b in xs)}" fill="none" {extra}/>'
    out = linea([(x(i), y(p[1])) for i, p in enumerate(pts)], 'stroke="#036" stroke-width="1.5"')
    if len(ue) > 1:
        out += linea([(x(i), y(v)) for i, v in ue], 'stroke="#888" stroke-width="1.2" stroke-dasharray="3"')
    ib = max((i for i, p in enumerate(pts) if str(p[0]) <= base_periodo), default=None) if base_periodo else None
    if ib is not None:
        out += f'<line x1="{x(ib)}" x2="{x(ib)}" y1="0" y2="{alto}" stroke="#a60" stroke-dasharray="2"/>'
    fmt = lambda v: (f"{v:.{decimales}f}" if decimales is not None else str(v)).replace(".", ",")
    desc = f"Evolución de {etiqueta}: {pts[0][0]} {fmt(pts[0][1])} → {pts[-1][0]} {fmt(pts[-1][1])}"
    return f'<svg role="img" aria-label="{escape(desc, quote=True)}" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}">{out}</svg>'


def rango_comunidades(t):
    v = list((t or {}).get("valores", {}).values())
    return max(v) - min(v) if v else None


def bloque_territorios(tb, th, mejor_si):
    out = ""
    ue = [(t or {}) for t in (tb["paises_ue"], th["paises_ue"])] if tb and th else []
    if ue and any(ue):
        txt = " → ".join(f"{t['puesto']} de {t['de']} (UE: {escape(t['periodo'])}, {escape(t['orden'])})" if t else "sin dato" for t in ue)
        out += f"<li>Puesto de España entre los países de la UE: {txt}</li>"
    cc = [(t or {}) for t in (tb["comunidades"], th["comunidades"])] if tb and th else []
    d0, d1 = (rango_comunidades(t) for t in cc) if cc and all(cc) else (None, None)
    if d0 is not None and d1 is not None:
        out += f"<li>Dispersión entre comunidades (máximo menos mínimo): {d0:.2f} → {d1:.2f}</li>".replace(".", ",")
        comunes = set(cc[0]["valores"]) & set(cc[1]["valores"])
        if mejor_si in ("sube", "baja") and comunes and cc[0]["periodo"] != cc[1]["periodo"]:
            signo = 1 if mejor_si == "sube" else -1
            mejora = {n: signo * (cc[1]["valores"][n] - cc[0]["valores"][n]) for n in comunes}
            mas, menos = max(mejora, key=mejora.get), min(mejora, key=mejora.get)
            out += f"<li>Mejora más: {escape(mas)}. Mejora menos: {escape(menos)}.</li>"
    return f"<ul>{out}</ul>" if out else ""


def render_indicador(f, terr=None, nivel=3):
    c, b, a, x = f["c"], f["b"], f["a"], f["xv"]
    cuerpo = f'<h{nivel}><a href="{escape(c["enlace"])}">{escape(c["nombre"])}</a></h{nivel}>'
    if b and a:
        cuerpo += (f"<p>Línea base (edición {escape(b['edicion'])}): {escape(b['texto'])} → ahora: {escape(a['texto'])}. "
                   f"{('Cambio: ' + escape(f['cambio']) + '. ') if f['cambio'] else ''}"
                   f"Valoración del indicador: <strong class=\"{f['val']}\">{escape(f['val'].replace('_', ' '))}</strong></p>")
        dec = b["decimales"]
        if f["ya_va"]:
            cuerpo += "<p>Ya es una variación anual.</p>"
        else:
            cuerpo += (f"<p>Interanual ahora: {escape(texto_interanual(f['ia_ahora'], dec))}. Interanual en la línea base: "
                       f"{escape(texto_interanual(f['ia_base'], dec))} (con la serie actual, que puede haber sido revisada).")
            va = a.get("variacion_anual")
            if va:
                cuerpo += f" Según el MCP: {escape(va.get('texto') or '')} (frente a {escape(va.get('comparado_con') or '')})."
            cuerpo += "</p>"
        if f["ritmo"]:
            cuerpo += f"<p class=\"aviso\">{escape(MARCA_ESTACIONAL)}</p>"
        if f.get("rev"):
            cuerpo += f'<p class="aviso">{escape(nota_revision(f))} <a href="../memoria/revisiones.html">Revisiones de los datos</a>.</p>'
    else:
        cuerpo += f"<p class=\"sin_datos\">Sin datos suficientes (línea base: {'sí' if b else 'no'}, dato actual: {'sí' if a else 'no'}).</p>"
    if x:
        cuerpo += (f"<p>Desde el inicio del Gobierno (17-11-2023), hasta el día de la consulta ({escape(x['consulta'])}): {escape(x['al_empezar'] + ' → ' + x['al_acabar'] if 'al_empezar' in x else 'media ' + x.get('media_del_mandato', ''))}"
                   f" ({escape(x['valoracion'])}). {escape(x.get('frente_a_la_ue', ''))}</p>")
    if a:
        cuerpo += sparkline(a["serie"], b["periodo"] if b else None, c["nombre"], b["decimales"] if b else None)
    if terr:
        cuerpo += terr
    if f["hist"]:
        filas_ = "".join(f"<tr><td>{escape(h['fecha'])}</td><td>{escape(h['periodo'])}</td><td>{escape(str(h['valor']))}</td>"
                         f"<td>{'revisado' if h['revisado'] else ''}</td></tr>" for h in f["hist"])
        cuerpo += (f"<details><summary>Histórico desde la línea base ({len(f['hist'])} valores)</summary>"
                   f"<table><tr><th>Visto el</th><th>Periodo</th><th>Valor</th><th></th></tr>{filas_}</table></details>")
    return f'<article id="{escape(c["id"])}">{cuerpo}<p>Fuente: {escape(c.get("fuente", ""))}</p></article>'


def texto_recuento(vals):
    n = Counter(vals)
    return " · ".join(f"{label}: {n[k]}" for k, label in CATEGORIAS)


def render_politica(xv, hoy, cis_b):
    out = f"<h2>Política</h2><h3>Desde el inicio del Gobierno, 17-11-2023 ({XV_DESDE} a {XV_HASTA})</h3><ul>"
    if "leyes" in xv:
        L = xv["leyes"]
        out += f"<li>Leyes: {L['ley']}; leyes orgánicas: {L['ley-organica']}; reales decretos-ley: {L['real-decreto-ley']}.</li>"
    if "iniciativas_aprobadas" in xv:
        i = xv["iniciativas_aprobadas"]
        por = ", ".join(f"{escape(a)}: {n}" for a, n in sorted(i["por_autor"].items(), key=lambda t: -t[1]))
        dev = i.get("devueltas", sum(i["por_autor"].values()))
        parcial = f" (por autor, de las {dev} primeras)" if i["encontradas"] > dev else ""
        out += f"<li>Iniciativas legislativas aprobadas (presentadas en el periodo): {i['encontradas']}. Por autor{parcial}: {por}.</li>"
    if "votaciones_decretos_ley" in xv:
        v = xv["votaciones_decretos_ley"]
        out += (f"<li>Votaciones del Pleno de convalidación o derogación de decretos-ley (sin las de tramitación como proyecto de ley): aprobadas {v['aprobada']}, "
                f"rechazadas {v['rechazada']}.</li>")
    for p in xv.get("presupuestos", []):
        out += f"<li>Presupuestos {p['ano']}: {escape(p['situacion'])} ({escape(p['total_texto'])})</li>"
    out += "</ul>"
    if cis_b and "cis_actual" in hoy:
        base = {p["problema"]: p["lo_citan_pct"] for p in cis_b["problemas"]}
        act = {p["problema"]: p["lo_citan_pct"] for p in hoy["cis_actual"]["problemas"]}
        filas_ = "".join(f"<tr><td>{escape(p)}</td><td>{base.get(p, '–')}</td><td>{act.get(p, '–')}</td></tr>" for p in [*base, *(q for q in act if q not in base)])
        out += (f"<h3>Principales problemas según el CIS (% que los cita)</h3><p>Base: {escape(cis_b['barometro']['titulo'])}; "
                f"actual: {escape(hoy['cis_actual']['barometro']['titulo'])}.</p>"
                f"<table><tr><th>Problema</th><th>Base</th><th>Actual</th></tr>{filas_}</table>")
    return out


MAX_LISTA = 20


def recorte(devueltas, total):
    """' Se muestran 20 de N.' si la lista se corta (por MAX_LISTA o porque el MCP devolvió menos)."""
    n = min(devueltas, MAX_LISTA)
    return f". Se muestran {n} de {total}" if total > n else ""


MESES_CORTOS = {m: i for i, nombres in enumerate(
    (("enero", "ene"), ("febrero", "feb"), ("marzo", "mar"), ("abril", "abr"), ("mayo", "may"), ("junio", "jun"), ("julio", "jul"), ("agosto", "ago"),
     ("septiembre", "sep", "sept", "setiembre"), ("octubre", "oct"), ("noviembre", "nov"), ("diciembre", "dic")), 1) for m in nombres}


def clave_cronologica(elecciones):
    """(año, mes o 0) de un texto como «2015-16», «2019 (abr)» o «abril de 2019»: el año es el primer grupo de 4 dígitos y el mes, el primer nombre o abreviatura de mes.
    Sin año, al final."""
    m = re.search(r"\d{4}", elecciones)
    if not m:
        return (10 ** 9, 0)
    palabras = re.findall(r"[a-z]+", unicodedata.normalize("NFKD", elecciones).encode("ascii", "ignore").decode().lower())
    return (int(m[0]), next((MESES_CORTOS[p] for p in palabras if p in MESES_CORTOS), 0))


def render_dias_gobierno(s):
    """Tabla de días hasta tener Gobierno en orden cronológico (no el de la fuente), con las elecciones en curso marcadas. "" si la copia no lo trae."""
    d = s.get("dias_hasta_tener_gobierno")
    if not d:
        return ""
    ahora = {**d["ahora"], "nota": None, "en_curso": not d["ahora"]["terminado"]}
    filas_ = sorted([*d["antes"], ahora], key=lambda x: clave_cronologica(x["elecciones"]))
    celdas = "".join(f"<tr><td>{escape(x['elecciones'])}{' (en curso)' if x.get('en_curso') else ''}</td><td>{x['dias']}</td><td>{escape(x.get('nota') or '')}</td></tr>" for x in filas_)
    f = d.get("fuente") or {}
    fuente = (f' Fuente: <a href="{escape(f["url"])}">{escape(f.get("nombre") or f["url"])}</a>.' if f.get("url") else (f" Fuente: {escape(f['nombre'])}." if f.get("nombre") else ""))
    en_funciones = f"<p>Días en funciones: {s['dias_en_funciones']}.</p>" if isinstance(s.get("dias_en_funciones"), int) else ""
    return (f"<h3>Días hasta tener Gobierno</h3>{en_funciones}<table><tr><th>Elecciones</th><th>Días</th><th>Nota</th></tr>{celdas}</table>"
            f"<p>{escape(d['como_se_cuenta'])}{fuente}</p>")


def render_marcador(s, investido, base, actual):
    """Los datos del marcador desde la toma de posesión junto a nuestra línea base y el último dato; sin valorar. "" si la copia no lo trae."""
    m = s.get("marcador")
    if not m or not m.get("datos"):
        return ""
    d = s.get("dias_hasta_tener_gobierno") or {}
    provisional = not (investido and (d.get("ahora") or {}).get("terminado"))
    con_periodo = lambda texto, periodo: f"{texto} ({periodo})" if periodo and periodo not in texto else texto
    filas_ = ""
    for x in m["datos"]:
        b, a = (base or {}).get(x["id"]), (actual or {}).get(x["id"])
        filas_ += (f"<tr><td>{escape(x['nombre'])}</td><td>{escape(con_periodo(x['texto'], x.get('periodo')))}</td>"
                   f"<td>{escape(b['texto']) if b else 'no está en la línea base'}</td><td>{escape(a['texto']) if a else 'sin dato'}</td></tr>")
    titulo = "Marcador: punto de partida provisional" if provisional else "Marcador desde la toma de posesión"
    aviso = f'<p class="aviso">{escape(s["aviso"])}</p>' if s.get("aviso") else ""
    return (f"<h3>{titulo}</h3>{aviso}<p>{escape(m['que_es'])}"
            + (" Todavía no hay toma de posesión: lo que sigue es un punto de partida provisional." if provisional else "") + " No se valora.</p>"
            f"<table><tr><th>Dato</th><th>Punto de partida del marcador</th><th>Nuestra línea base 29-N</th><th>Último dato</th></tr>{filas_}</table>")


def render_xvi(hoy, dia, base=None, actual=None):
    dias = (datetime.date.fromisoformat(dia) - datetime.date.fromisoformat(BASE_DIA)).days
    out = (f"<h2>Legislatura XVI (desde el 29-N)</h2><p>Días transcurridos desde las elecciones del {BASE_DIA}: {dias}. "
           f"<a href=\"../boe.html\">BOE diario</a> · <a href=\"../parametros.html\">Parámetros oficiales</a>.</p>")
    if "seguimiento" in hoy:
        s = hoy["seguimiento"]
        pasos = "".join(f"<li>{escape(p['paso'])}{(' (' + escape(p['fecha']) + ')') if p['fecha'] else ''}: {escape(p['estado'])}</li>" for p in s["pasos"])
        out += f"<h3>Estado del Gobierno</h3><p>{escape(s['situacion'])}</p><ol>{pasos}</ol>"
        out += render_dias_gobierno(s) + render_marcador(s, bool((hoy.get("gobierno") or {}).get("investido")), base, actual)
    g = hoy.get("gobierno")
    if g and g["investido"]:
        p = g["presidente"] or {}
        partido = lambda x: f" ({escape(x['partido'])})" if x.get("partido") else ""
        mins = "".join(f"<li>{escape(m.get('nombre') or '')}: {escape(m.get('cargo') or '')}{partido(m)}</li>" for m in g["ministros"])
        out += (f"<h3>Gobierno nuevo</h3><p>Presidente: {escape(p.get('nombre') or '')}{partido(p)}. "
                f"{escape(g.get('situacion') or '')}</p><ul>{mins}</ul>")
    if "escanos" in hoy:
        e = hoy["escanos"]
        filas_ = "".join(f"<tr><td>{escape(p.get('partido') or '')}</td><td>{p.get('escanos', '')}</td><td>{escape(str(p.get('voto_pct') or ''))}</td>"
                         f"<td>{escape(str(p['cambio_de_escanos'])) if p.get('cambio_de_escanos') is not None else ''}</td></tr>" for p in e["reparto"])
        f = e.get("fuente") or {}
        fuente = f"<a href=\"{escape(f.get('url') or '')}\">{escape(f.get('nombre') or '')}</a>" if f.get("url") else escape(f.get("nombre") or "")
        out += (f"<h3>Reparto de escaños{(' (' + escape(e['estado']) + ')') if e.get('estado') else ''}</h3><p>{escape(e.get('nota') or '')} "
                f"Mayoría absoluta: {e.get('mayoria_absoluta')} de {e.get('escanos')}. Fuente: {fuente}.</p>"
                f"<table><tr><th>Partido</th><th>Escaños</th><th>% de voto</th><th>Cambio de escaños</th></tr>{filas_}</table>")
    if "normas" in hoy:
        n = hoy["normas"]
        lista = "".join(f'<li>{escape(x["fecha"] or "")} · <a href="{escape(x["enlace"] or "")}">{escape(x["titulo"] or "")}</a></li>' for x in n["normas"][:MAX_LISTA])
        out += (f"<h3>Normas y reales decretos-ley publicados desde el 29-11-2026</h3><p>Encontradas: {n['encontradas']}"
                f"{recorte(len(n['normas']), n['encontradas'])}</p><ul>{lista}</ul>")
    if "votaciones_xvi" in hoy:
        v = hoy["votaciones_xvi"]
        lista = "".join(f"<li>{escape(x['fecha'] or '')} · {escape(x['asunto'] or '')}: {escape(x['resultado'] or '')}</li>" for x in v["votaciones"][:MAX_LISTA])
        out += ("<h3>Votaciones del Pleno</h3>" + (f"<p>Encontradas: {v['encontradas']}{recorte(len(v['votaciones']), v['encontradas'])}</p><ul>{lista}</ul>"
                if v["encontradas"] else "<p>La legislatura XVI aún no tiene votaciones.</p>")
                + '<p><a href="../votaciones.html">Votaciones por grupo</a></p>')
    return out


def render_novedades(nov, fs, dia):
    if nov is None:
        return f"<h2>Novedades de hoy ({escape(dia)})</h2><p>Primera copia diaria: aún no hay una anterior con la que comparar.</p>"
    por_id = {f["c"]["id"]: f for f in fs}
    filas_ = "".join(f"<tr><td><a href=\"{slug(por_id[i]['c']['seccion'])}.html#{escape(i)}\">{escape(por_id[i]['c']['nombre'])}</a></td>"
                     f"<td>{escape(antes['texto'])} → {escape(ahora['texto'])}</td>"
                     f"<td class=\"{por_id[i]['val']}\">{escape(por_id[i]['val'].replace('_', ' '))}</td></tr>"
                     for i, antes, ahora in nov if i in por_id)
    if not filas_:
        return f"<h2>Novedades de hoy ({escape(dia)})</h2><p>Ningún indicador ha cambiado desde la copia anterior.</p>"
    return (f"<h2>Novedades de hoy ({escape(dia)})</h2><p>Indicadores cuyo dato ha cambiado desde la copia anterior; "
            f"la valoración es frente a la línea base.</p>"
            f"<table><tr><th>Indicador</th><th>Antes → ahora</th><th>Valoración</th></tr>{filas_}</table>")


def render_historico_csv(hist):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(HIST_COLS)
    for id_, rows in hist.items():
        for h in rows:
            w.writerow([h["fecha"], id_, h["periodo"], h["valor"], "sí" if h["revisado"] else "no"])
    return buf.getvalue()


def render_csv(fs):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLS)
    for f in fs:
        c, b, a, x = f["c"], f["b"] or {}, f["a"] or {}, f["xv"] or {}
        w.writerow([c["id"], c["nombre"], c["seccion"], c["unidad"], b.get("periodo"), b.get("valor"), b.get("edicion"),
                    a.get("periodo"), a.get("valor"), f["val"], x.get("al_empezar"), x.get("al_acabar"), x.get("valoracion"),
                    "ya es una variación anual" if f["ya_va"] else (texto_interanual(f["ia_base"], b.get("decimales")) if f["ia_base"] else None),
                    "ya es una variación anual" if f["ya_va"] else (texto_interanual(f["ia_ahora"], b.get("decimales", c.get("decimales"))) if f["ia_ahora"] else None),
                    *([r["revisado"], r["parte_revision"], r["tipo"]] if (r := f.get("rev")) else [None, None, None])])
    return buf.getvalue()


def render_revisiones_base(fs):
    """(línea del recuento, sección con la tabla) de los indicadores cuya base se ha revisado; ("", "") si ninguno."""
    con = sorted((f for f in fs if f.get("rev")), key=lambda f: (f["c"]["seccion"], f["c"]["nombre"]))
    if not con:
        return "", ""
    sobre = [f for f in con if f["rev"]["tipo"] in ("solo_revision", "sobre_todo_revision")]
    sin_nuevo = sum(f["rev"]["tipo"] == "solo_revision" for f in con)
    linea = (f"<p>En {len(sobre)} indicadores el cambio viene sobre todo de una revisión del dato de la base ({sin_nuevo} sin dato nuevo). "
             f'<a href="#revisiones">Ver la lista</a>.</p>')
    fila = lambda f: (f"<tr><td><a href=\"{slug(f['c']['seccion'])}.html#{escape(f['c']['id'])}\">{escape(f['c']['nombre'])}</a></td><td>{escape(str(f['rev']['periodo']))}</td>"
                      f"<td>{escape(num_u(f['rev']['antes'], f['b']['unidad']))}</td><td>{escape(num_u(f['rev']['revisado'], f['b']['unidad']))}</td>"
                      f"<td>{escape(num_u(f['rev']['parte_revision'], f['b']['unidad'], True))}</td>"
                      f"<td>{escape(num_u(f['rev']['parte_revision'] + f['rev']['parte_dato_nuevo'], f['b']['unidad'], True)) if f['cambio'] else 'sin dato nuevo'}</td><td>{escape(TIPOS_REVISION[f['rev']['tipo']])}</td></tr>")
    tabla = (f'<h2 id="revisiones">Indicadores con la base revisada</h2><p>El dato del periodo de la línea base es hoy otro que el fijado el 29-N. '
             f'La valoración sigue siendo el último dato frente al valor fijado; aquí se separa cuánto del cambio es esa revisión. '
             f'Incluye también los de «en parte», donde la revisión pesa menos que el dato nuevo. Solo informe nacional: los territorios no tienen serie. <a href="../memoria/revisiones.html">Revisiones de los datos</a>.</p>'
             f"<table><tr><th>Indicador</th><th>Periodo</th><th>Antes</th><th>Revisado</th><th>Parte de la revisión</th><th>Cambio total</th><th>Tipo</th></tr>"
             f"{''.join(fila(f) for f in con)}</table>")
    return linea, tabla


def render_sin_base(sin_base, fs):
    if not sin_base:
        return ""
    nombres = {f["c"]["id"]: f["c"]["nombre"] for f in fs}
    li = "".join(f"<li>{escape(nombres.get(i, i))}: {escape(m)}</li>" for i, m in sin_base.items())
    return f"<h2>Indicadores sin línea base ({len(sin_base)})</h2><p>Se muestran sin valorar y se reintentan en cada ejecución.</p><ul>{li}</ul>"


def fecha_corta(iso):
    a, m, d = iso.split("-")
    return f"{int(d)}-{int(m)}-{a}"


def render_sin_base_definitiva(n):
    """Una frase con el recuento, sin lista: son miles. Se muestran con su dato actual, sin línea base ni valoración."""
    if not n:
        return ""
    return (f"<p>{f'{n:,}'.replace(',', '.')} indicadores tienen un historial que empieza después del {fecha_corta(BASE_LIMITE)}: "
            "se muestran con su dato actual, sin línea base ni valoración.</p>")


def render_area(area, fs, aviso, consulta):
    body = (f"<h1>{escape(area)}</h1><p><a href=\"index.html\">Volver al resumen</a></p>"
            f"<p class=\"aviso\">{escape(aviso)}</p><p>{texto_recuento(f['val'] for f in fs)}</p>"
            f"<p>Contexto desde el inicio del Gobierno (17-11-2023) hasta el día de la consulta ({escape(consulta)}).</p>"
            + "".join(render_indicador(f, nivel=2) for f in fs))
    return PAGE.format(title=escape(f"{area} · Legislatura"), body=body)


# una carpeta más abajo que el resto de la legislatura
TERR_PAGE = pagina.Plantilla(pagina.plantilla("../../", "Legislatura", "{title}", PIE_PAGE.replace('href="index.html"', 'href="../index.html"')
                                              .replace('href="datos.csv"', 'href="../datos.csv"').replace('href="../metodologia.html"', 'href="../../metodologia.html"')
                                              .replace('href="../erratas.html"', 'href="../../erratas.html"'), css=CSS_PAGE))
NOTA_BASE = (f"La línea base es la edición archivada más cercana al {BASE_DIA} (29-N) de cada indicador. "
             "Solo se muestran los indicadores con datos para este nivel territorial; los puestos siguen el orden indicado "
             "y no dicen qué es mejor: la valoración sale solo de lo que la web considera mejor para cada indicador.")


def con_atom(html, href, titulo):
    """Añade al <head> el <link rel="alternate"> de un feed Atom."""
    return html.replace("</head>", f'<link rel="alternate" type="application/atom+xml" title="{escape(titulo, quote=True)}" href="{escape(href)}"></head>', 1)


SUSCRIBETE = "Suscríbete (RSS/Atom)"


def pagina_territorio(nivel, nombre):
    return f"{PREFIJO[nivel]}{slug(nombre)}.html"


def balance_territorio(nivel, nombre, ids, base, terr_base, terr_hoy, estac=frozenset()):
    """Una fila por indicador principal en el que el territorio tiene dato en la base o ahora."""
    out = []
    for i in ids:
        tb, th = ((t.get(i) or {}).get(nivel) for t in (terr_base, terr_hoy))
        b, a = (t["territorios"].get(nombre) if t else None for t in (tb, th))
        if not b and not a:
            continue
        vb = {**base[i], "periodo": tb["periodo"], "valor": b["valor"]} if b else None
        va = {"periodo": th["periodo"], "valor": a["valor"]} if a else None
        # sin serie por territorio: un estacional en otro mes o trimestre del año que la base no se puede valorar
        ritmo = bool(b and a and i in estac and tb["periodo"] != th["periodo"] and subperiodo(tb["periodo"]) != subperiodo(th["periodo"]))
        out.append({"id": i, "tb": tb, "th": th, "b": b, "a": a, "ritmo": ritmo,
                    "val": ("sin_valorar" if ritmo else valorar(vb, va, base[i]["mejor_si"], base[i]["decimales"])) if b and a else "sin_datos",
                    "cambio": cambio(vb, va) if b and a else ""})
    return out


def nombres_territorios(nivel, terr_base, terr_hoy):
    return sorted({n for t in (terr_base, terr_hoy) for d in t.values() for n in ((d or {}).get(nivel) or {}).get("territorios", {})},
                  key=lambda n: (slug(n), n))


def puesto(p, t):
    return f"{p['puesto']}.º de {t['de']}" if p else "sin dato"


def render_fila_territorio(nivel, f, por_id):
    c = por_id[f["id"]]["c"]
    b, a, tb, th = f["b"], f["a"], f["tb"], f["th"]
    ahora = f"{escape(a['texto'])} ({escape(th['periodo'])})" if a else "sin dato en este periodo"
    antes = f"{escape(b['texto'])} ({escape(tb['periodo'])})" if b else "sin dato en la línea base"
    orden = (th or tb)["orden"]
    es = " → ".join(escape(t["espana"]) if t and t.get("espana") else "sin dato" for t in (tb, th))
    marca = '<p class="aviso">' + escape(MARCA_ESTACIONAL_TERR) + '</p>' if f.get("ritmo") else ""
    return (f'<article id="{escape(f["id"])}"><h2><a href="{escape(c["enlace"])}">{escape(c["nombre"])}</a></h2>'
            f"<p>Línea base: {antes} → ahora: {ahora}. {('Cambio: ' + escape(f['cambio']) + '. ') if f['cambio'] else ''}"
            f"Valoración del indicador: <strong class=\"{f['val']}\">{escape(f['val'].replace('_', ' '))}</strong></p>"
            f"{marca}"
            f"<p>Puesto entre {NOMBRE_NIVEL[nivel]} ({escape(orden)}): {escape(puesto(b, tb))} → {escape(puesto(a, th))}.</p>"
            f"<p>España (referencia, no cuenta en el puesto): {es}.</p></article>")


CSV_TERR = ["id", "nombre", "seccion", "unidad", "periodo_base", "valor_base", "periodo_ahora", "valor_ahora",
            "puesto_base", "puesto_ahora", "de", "orden", "valoracion"]
CITA_CSV = "Datos con licencia CC BY 4.0: cita ¿Cómo va España? (comovaespana.es)."


def filas_csv_territorio(filas_, por_id):
    out = []
    for f in filas_:
        c, b, a, tb, th = por_id[f["id"]]["c"], f["b"], f["a"], f["tb"], f["th"]
        t = th or tb
        out.append([c["id"], c["nombre"], c["seccion"], c["unidad"], tb["periodo"] if b else None, b["valor"] if b else None,
                    th["periodo"] if a else None, a["valor"] if a else None, b["puesto"] if b else None, a["puesto"] if a else None,
                    t["de"], t["orden"], f["val"]])
    return out


def render_csv_filas(filas_, extra=()):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([*extra, *CSV_TERR] if extra else CSV_TERR)
    w.writerows(filas_)
    return buf.getvalue()


def render_territorio(nivel, nombre, filas_, por_id, aviso, duplicados=frozenset(), quien=None, resultado=None):
    body = (f"<h1>{escape(nombre)} ({'comunidad autónoma' if nivel == 'comunidades' else 'provincia'})</h1>"
            f"{render_quien_gobierna(nombre, quien) if nivel == 'comunidades' else ''}{elecciones.render_seccion(resultado)}"
            f"<p><a href=\"index.html\">Todos los territorios</a> · "
            f"<a href=\"{comparar.enlace(nombre, comparar.clave(nombre, comparar.GRUPO_NIVEL[nivel], duplicados))}\">Comparar con otro</a></p><p class=\"aviso\">{escape(aviso)}</p>"
            f"<p>{escape(NOTA_BASE)}</p><p>{texto_recuento(f['val'] for f in filas_)}</p>"
            f"<p><a href=\"{pagina_territorio(nivel, nombre)[:-5]}.csv\">Descargar CSV</a>. {escape(CITA_CSV)} "
            f"<a href=\"{pagina_territorio(nivel, nombre)[:-5]}.xml\">{SUSCRIBETE}</a>.</p>"
            + "".join(render_fila_territorio(nivel, f, por_id) for f in filas_))
    return con_atom(TERR_PAGE.format(title=escape(f"{nombre} · Legislatura"), body=body), f"{pagina_territorio(nivel, nombre)[:-5]}.xml",
                    f"{nombre}: indicadores con dato nuevo")


def render_territorios_index(tablas, aviso):
    """tablas: {nivel: [(nombre, [filas])]} ya en orden alfabético."""
    secciones = ""
    for nivel, lista in tablas.items():
        filas_ = "".join(f"<tr><td><a href=\"{pagina_territorio(nivel, n)}\">{escape(n)}</a></td><td>{texto_recuento(f['val'] for f in fs)}</td></tr>"
                         for n, fs in lista)
        secciones += (f"<h2>{'Comunidades autónomas' if nivel == 'comunidades' else 'Provincias'} ({len(lista)})</h2>"
                      + (f"<table><tr><th>Territorio</th><th>Recuento de indicadores</th></tr>{filas_}</table>" if filas_
                         else "<p>Todavía no hay datos de este nivel.</p>"))
    body = (f"<h1>Balance de la legislatura por territorio</h1><p><a href=\"../index.html\">Informe de la legislatura</a> · <a href=\"diferencias.html\">Diferencias entre territorios</a> · <a href=\"comparar.html\">Comparar dos territorios</a></p>"
            f"<p class=\"aviso\">{escape(aviso)}</p><p>{escape(NOTA_BASE)}</p>"
            f"<p><a href=\"datos.csv\">Descargar CSV de todos los territorios</a>. {escape(CITA_CSV)}</p>"
            f"<p>Cada comunidad y cada provincia tiene su propio feed Atom ({SUSCRIBETE}) en su página, con los indicadores que cambian.</p>{secciones}")
    return TERR_PAGE.format(title="Por territorio · Legislatura", body=body)


def generar_territorios(out, ids, base, fs, terr_base, terr_hoy, aviso, estac=frozenset(), quien=None, resultados=None):
    """Escribe out/territorios/index.html y una página por comunidad y provincia. Devuelve cuántas páginas."""
    carpeta = out / "territorios"
    carpeta.mkdir(parents=True, exist_ok=True)
    por_id = {f["c"]["id"]: f for f in fs}
    ids = [i for i in ids if i in por_id and i in base]
    tablas, n, todo, textos = {}, 0, [], []
    duplicados = comparar.duplicados_de((nom, comparar.GRUPO_NIVEL[nv]) for nv in NIVELES_BALANCE for nom in nombres_territorios(nv, terr_base, terr_hoy))
    for nivel in NIVELES_BALANCE:
        tablas[nivel] = []
        for nombre in nombres_territorios(nivel, terr_base, terr_hoy):
            filas_ = balance_territorio(nivel, nombre, ids, base, terr_base, terr_hoy, estac)
            (carpeta / pagina_territorio(nivel, nombre)).write_text(render_territorio(nivel, nombre, filas_, por_id, aviso, duplicados, quien, (resultados or {}).get(f"{nivel}/{nombre}")))
            tablas[nivel].append((nombre, filas_))
            datos = filas_csv_territorio(filas_, por_id)
            (carpeta / pagina_territorio(nivel, nombre).replace(".html", ".csv")).write_text(render_csv_filas(datos))
            todo += [[nivel, nombre, *r] for r in datos]
            textos += [(f["b"]["texto"] if f["b"] else None, f["a"]["texto"] if f["a"] else None) for f in filas_]  # como las páginas
            n += 1
    (carpeta / "datos.csv").write_text(render_csv_filas(todo, ("nivel", "territorio")))
    comparar.escribir_json(carpeta, comparar.datos_territorios(todo, textos))  # las mismas filas que el CSV
    (carpeta / comparar.PAGINA).write_text(comparar.render(TERR_PAGE, "territorios", "Comparar dos territorios", "Territorio", "Todos los territorios", "datos.csv de todos los territorios"))
    (carpeta / "index.html").write_text(render_territorios_index(tablas, aviso))
    (carpeta / "diferencias.html").write_text(render_diferencias(ids, por_id, terr_base, terr_hoy, aviso))
    return n


def dispersion(t):
    """Cuánto se separan los territorios de una entrada de balance; None con menos de 2."""
    v = {n: x for n, x in ((t or {}).get("territorios") or {}).items() if x.get("valor") is not None}
    if len(v) < 2:
        return None
    vals = [x["valor"] for x in v.values()]
    alto, bajo = max(v, key=lambda n: v[n]["valor"]), min(v, key=lambda n: v[n]["valor"])
    desv, media = statistics.pstdev(vals), statistics.fmean(vals)
    return {"periodo": t["periodo"], "n": len(vals), "max": (alto, v[alto]["valor"], v[alto]["texto"]),
            "min": (bajo, v[bajo]["valor"], v[bajo]["texto"]), "rango": max(vals) - min(vals), "desv": desv,
            "cv": desv / media if min(vals) > 0 and media != 0 else None}


def cambio_dispersion(db, dh, tolerancia=0.01):
    if not db or not dh:
        return "sin datos"
    k = "cv" if db["cv"] is not None and dh["cv"] is not None else "desv"
    antes, ahora = db[k], dh[k]
    if abs(ahora - antes) <= tolerancia * abs(antes):
        return "igual"
    return "más dispersión" if ahora > antes else "menos dispersión"


UNIDADES_TOTALES = {"personas", "lanzamientos", "asuntos", "oficinas", "reclamaciones", "pensiones", "hogares", "cabezas", "concursos",
                    "sociedades", "pernoctaciones", "toneladas", "hectáreas", "miles de pasajeros", "miles de viajeros",
                    "millones €", "miles de millones €"}
NOTA_DISPERSION = ("La dispersión mide cuánto se separan los territorios entre sí (coeficiente de variación si todos los valores "
                   "son positivos; si no, desviación típica). No dice si eso es mejor o peor. "
                   "En los totales absolutos (personas, euros, asuntos…) no se calcula: miden el tamaño de cada territorio.")


TOTAL = "no aplica: es un total y depende del tamaño de cada territorio"


def render_diferencias(ids, por_id, bal_base, bal_hoy, aviso):
    def celda(d):
        if not d:
            return "sin dato"
        (a, _, ta), (b, _, tb) = d["max"], d["min"]
        return f"máx {escape(a)} {escape(ta)} · mín {escape(b)} {escape(tb)} ({escape(d['periodo'])})"
    secciones = ""
    for nivel in NIVELES_BALANCE:
        filas_ = ""
        for i in ids:
            if i not in por_id:
                continue
            db, dh = (dispersion((t.get(i) or {}).get(nivel)) for t in (bal_base, bal_hoy))
            if not db and not dh:
                continue
            c = por_id[i]["c"]
            filas_ += (f'<tr><td><a href="{escape(c["enlace"])}">{escape(c["nombre"])}</a></td><td>{celda(db)}</td><td>{celda(dh)}</td>'
                       f"<td>{escape(cambio_dispersion(db, dh)) if c.get('unidad') not in UNIDADES_TOTALES else TOTAL}</td></tr>")
        secciones += (f"<h2>Entre {NOMBRE_NIVEL[nivel]}</h2>"
                      + (f"<table><tr><th>Indicador</th><th>Línea base</th><th>Ahora</th><th>Dispersión</th></tr>{filas_}</table>"
                         if filas_ else "<p>Todavía no hay datos de este nivel.</p>"))
    body = (f"<h1>Diferencias entre territorios</h1><p><a href=\"index.html\">Todos los territorios</a></p>"
            f"<p class=\"aviso\">{escape(aviso)}</p><p>{escape(NOTA_BASE)}</p><p>{escape(NOTA_DISPERSION)}</p>{secciones}")
    return TERR_PAGE.format(title="Diferencias entre territorios · Legislatura", body=body)


def frente_ue(base_i, serie):
    """España frente a la media UE en la línea base y ahora: {base, ahora: {periodo, es, ue, dif}, tendencia}."""
    def punto(periodo, es, ue):
        return {"periodo": periodo, "es": es, "ue": ue, "dif": es - ue if es is not None and ue is not None else None}
    pb = next((p for p in serie if str(p[0]) == base_i["periodo"]), None)
    b = punto(base_i["periodo"], base_i["valor"], pb[2] if pb and len(pb) > 2 else None)
    u = next((p for p in reversed(serie) if len(p) > 1 and p[1] is not None), None)  # último punto de España
    a = punto(u[0], u[1], u[2] if len(u) > 2 else None) if u else punto(None, None, None)
    if b["dif"] is None or a["dif"] is None:
        tendencia = "sin datos"
    else:
        antes, ahora = (abs(round(x["dif"], base_i["decimales"])) for x in (b, a))  # con los decimales que se muestran
        tendencia = "igual" if antes == ahora else ("se acerca a la media UE" if ahora < antes else "se aleja de la media UE")
    return {"base": b, "ahora": a, "tendencia": tendencia}


NOTA_EUROPA = ("Diferencia = España menos media UE, en la unidad del indicador. Acercarse o alejarse de la media no es en sí mejor ni peor. "
               "La media UE de la línea base es la de la serie actual (puede estar revisada).")


def render_europa(ids, por_id, base, actual, ue_base, ue_hoy, aviso):
    def cel(p, dec, unidad):
        if p["es"] is None:
            return "sin dato"
        n = lambda v: f"{v:.{dec}f}".replace(".", ",")
        if p["ue"] is None:
            return f"{escape(n(p['es']))} · sin dato UE ({escape(str(p['periodo']))})"
        dif = f"{p['dif']:+.{dec}f}".replace(".", ",")
        return f"{escape(n(p['es']))} · {escape(n(p['ue']))} · {escape(dif)} {escape(unidad)} ({escape(str(p['periodo']))})"

    def puesto(t):
        return f"{t['puesto']}.º de {t['de']} ({t['orden']})" if t else "sin dato"
    areas = {}
    for i in ids:
        areas.setdefault(por_id[i]["c"]["seccion"], []).append(i)
    secciones = ""
    for area, lista in sorted(areas.items()):
        filas_ = ""
        for i in sorted(lista, key=lambda i: por_id[i]["c"]["nombre"]):
            c, bi = por_id[i]["c"], base[i]
            r = frente_ue(bi, actual[i]["serie"])
            filas_ += (f'<tr><td><a href="{escape(c["enlace"])}">{escape(c["nombre"])}</a></td><td>{cel(r["base"], bi["decimales"], c["unidad"])}</td>'
                       f'<td>{cel(r["ahora"], bi["decimales"], c["unidad"])}</td><td>{escape(r["tendencia"])}</td>'
                       f'<td>{escape(puesto(ue_base.get(i)))} → {escape(puesto(ue_hoy.get(i)))}</td>'
                       f'<td>{sparkline(actual[i]["serie"], bi["periodo"], c["nombre"], bi["decimales"])}</td></tr>')
        secciones += (f"<h2>{escape(area)}</h2><table><tr><th>Indicador</th><th>Línea base (España · UE · diferencia)</th>"
                      f"<th>Ahora (España · UE · diferencia)</th><th>Tendencia</th><th>Puesto entre los 27</th><th>Evolución</th></tr>{filas_}</table>")
    body = (f"<h1>España frente a la UE</h1><p class=\"aviso\">{escape(aviso)}</p><p>{escape(NOTA_EUROPA)} "
            f"Gráficas: España (línea continua), media UE (discontinua) y línea base (vertical).</p>{secciones}")
    return PAGE.format(title="España frente a la UE · Legislatura", body=body)


def render_index(fs, principales, base, aviso, consulta, politica, terr_base, terr_hoy, novedades_html="", sin_base=None, n_sin_base=0):
    areas = {}
    for f in fs:
        areas.setdefault(f["c"]["seccion"], []).append(f)
    ediciones = ", ".join(f"{escape(e)}: {n} indicadores" for e, n in sorted(Counter(b["edicion"] for b in base.values()).items()))
    por_area = "".join(f"<tr><td><a href=\"{slug(a)}.html\">{escape(a)}</a></td><td>{texto_recuento(f['val'] for f in v)}</td></tr>"
                       for a, v in sorted(areas.items()))
    linea_rev, tabla_rev = render_revisiones_base(fs)
    ids = [i["indicador"] for i in (principales or {}).get("indicadores", [])]
    por_id = {f["c"]["id"]: f for f in fs}
    prin = "".join(render_indicador(por_id[i], bloque_territorios(terr_base.get(i), terr_hoy.get(i), (por_id[i]["b"] or {}).get("mejor_si")))
                   for i in ids if i in por_id)
    body = (f"<h1>Informe de la legislatura: último dato frente a la línea base del 29-11-2026</h1>"
            f"<p class=\"aviso\">{escape(aviso)}</p>{novedades_html}"
            f"<p><a href=\"territorios/\">Por territorio</a>: el balance de cada comunidad autónoma y de cada provincia. "
            f"<a href=\"territorios/diferencias.html\">Diferencias entre territorios</a>: cuánto se separan entre sí. "
            f"<a href=\"municipios/\">Municipios grandes y capitales</a> · <a href=\"europa.html\">España frente a la UE</a> · <a href=\"desgloses.html\">Desgloses por sexo y edad</a> · "
            f"<a href=\"../feed.xml\">{SUSCRIBETE}</a> a las novedades.</p>"
            f"<h2>Qué es la línea base</h2><p>El valor de cada indicador tal como estaba publicado el {BASE_DIA} (día de las elecciones). "
            f"Cada indicador usa la edición archivada más cercana al 29-N (la primera disponible, hasta el {BASE_LIMITE}); "
            f"las ediciones van del {min(b['edicion'] for b in base.values())} al {max(b['edicion'] for b in base.values())}. "
            f"Ediciones usadas: {ediciones}. Se compara con el último dato publicado; «mejor» y «peor» dicen cómo se movió el indicador, "
            f"según lo que la web considera mejor, y no se atribuyen a nadie.</p>"
            f"<p>Contexto desde el inicio del Gobierno (17-11-2023): el balance va hasta el día de la consulta ({escape(consulta)}); "
            f"su «al acabar» es ese día.</p>"
            f"<p>Series estacionales: un indicador mensual o trimestral con al menos 3 años de datos es estacional aquí si su fuerza estacional "
            f"(parte de la variación que explica el patrón repetido de cada mes o trimestre, de 0 a 1) es de {UMBRAL_ESTACIONAL:.1f} o más; se calcula una vez, "
            f"con la serie del primer día. Si un indicador estacional tiene dato de otro mes o trimestre del año que la línea base, se compara el ritmo "
            f"interanual de la base con el de ahora: dice cómo ha cambiado el ritmo, no el nivel. «Interanual» es la variación frente al mismo periodo "
            f"un año antes, calculada con la serie actual (que puede haber sido revisada).</p>"
            f"<h2>Recuento desde el 29-N</h2><p>Total: {texto_recuento(f['val'] for f in fs)}</p>"
            f"<table><tr><th>Área</th><th>Recuento</th></tr>{por_area}</table>{linea_rev}"
            f"{render_sin_base(sin_base or {}, fs)}{render_sin_base_definitiva(n_sin_base)}{tabla_rev}"
            f"<h2>Indicadores principales</h2><p>Gráficas: España (línea continua), media UE (discontinua) y línea base (vertical).</p>{prin}{politica}")
    return con_atom(PAGE.format(title="Informe de la legislatura", body=body), "../feed.xml", "Cuñadeitor: novedades")


def main(root=pathlib.Path(".")):
    t0 = datetime.datetime.now()
    day = datetime.date.today().isoformat()
    leg, hoy = root / "data" / "legislatura", root / "data" / day
    catalogo = read_resource("comovaespana://indicadores")["indicadores"]
    por_cat = {c["id"]: c for c in catalogo}
    ids = list(por_cat)
    base, f_base = completar(leg / "linea-base.json", ids, lambda i: base_indicador(por_cat[i]), sin_base=leg / "sin-base.json")
    n_sin_base = sum(1 for i in leer(leg / "sin-base.json") if i in por_cat)
    principales, xv, f_ctx = contexto_xv(leg)
    actual, f_act = completar(hoy / "indicadores.json", ids, dato_actual)
    est_datos, f_es = completar(leg / "estacionales.json", [i for i in ids if i in actual and not actual[i].get("ya_variacion_anual") and estacionalidad(actual[i]["serie"], actual[i]["periodo"])],
                                lambda i: estacionalidad(actual[i]["serie"], actual[i]["periodo"]))  # fijado con la serie del primer día
    estac = frozenset(i for i, e in est_datos.items() if e["estacional"])
    ids_p = [i["indicador"] for i in (principales or {}).get("indicadores", []) if i["indicador"] in base and i["indicador"] in actual]
    terr_base, f_tb = completar(leg / "territorios-base.json", ids_p, lambda i: territorios(i, base[i]["periodo"]))
    terr_hoy, f_th = completar(hoy / "territorios.json", ids_p, lambda i: territorios(i, actual[i]["periodo"]))
    f_it = {}
    extra = sorted((i for i in ids_territoriales(set(por_cat), f_it) if i not in ids_p and i in base and i in actual),
                   key=lambda i: (por_cat[i]["seccion"], por_cat[i]["nombre"]))
    ids_t = ids_p + extra  # primero los principales, en su orden
    bal_base, f_bb = completar(leg / "territorios-balance-base.json", ids_t, lambda i: balance_territorios(i, base[i]["periodo"]))
    bal_hoy, f_bh = completar(hoy / "territorios-balance.json", ids_t, lambda i: balance_territorios(i, actual[i]["periodo"]))
    ids_ue = [i for i in ids if i in base and i in actual and any(len(p) > 2 and p[2] is not None for p in actual[i]["serie"])]
    ue_base, f_ub = completar(leg / "ue-base.json", ids_ue, lambda i: territorio(i, "paises_ue", base[i]["periodo"]))
    ue_hoy, f_uh = completar(hoy / "ue.json", ids_ue, lambda i: territorio(i, "paises_ue", actual[i]["periodo"]))
    d_base, f_db = completar(leg / "desgloses-base.json", list(POR_ID), lambda k: recoger(POR_ID[k]))
    d_hoy, f_dh = completar(hoy / "desgloses.json", list(POR_ID), lambda k: recoger(POR_ID[k]))
    f_ml = {}
    muni = fijar(leg / "municipios.json", lambda: M.lista_municipios(nombres_territorios("comunidades", bal_base, bal_hoy), f_ml), f_ml) or []
    fetch_m = M.fichas(muni)
    codigos = [m["codigo_ine"] for m in muni]
    muni_base, f_mb = completar(leg / "municipios-base.json", codigos, fetch_m, compacto=True)
    muni_hoy, f_mh = completar(hoy / "municipios.json", codigos, lambda k: M.sin_nombres(fetch_m(k)), compacto=True)
    pol_xv, f_px = completar(leg / "xv-politica.json", POLITICA_XV, lambda k: POLITICA_XV[k]())
    pol_hoy, f_ph = completar(hoy / "politica.json", POLITICA_HOY, lambda k: POLITICA_HOY[k]())
    cis_b = fijar(leg / "cis-base.json", cis_base, f_ctx)

    copias = cargar_copias(root)
    ediciones = sorted({b["edicion"] for b in base.values()})
    hist = historico(sorted([(e, {i: b for i, b in base.items() if b["edicion"] == e}) for e in ediciones] + copias, key=lambda t: t[0]))
    anterior = copias[-2][1] if len(copias) > 1 else None  # la primera copia no tiene con qué compararse
    fs = filas(catalogo, base, actual, xv, hist, estac)
    xv_area = {a: leer(p) for a, p in ((p.stem, p) for p in (leg / "xv").glob("*.json"))}
    primero = next(iter(xv_area.values()), {})
    aviso, consulta = primero.get("aviso_de_contexto", ""), primero.get("consulta", "")
    out = root / "site" / "legislatura"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(render_index(fs, principales, base, aviso, consulta, render_xvi(pol_hoy, day, base, actual) + render_politica(pol_xv, pol_hoy, cis_b),
                                                 terr_base, terr_hoy, render_novedades(novedades(anterior, actual) if anterior else None, fs, day), f_base, n_sin_base))
    guardar(leg / "sin-linea-base.json", f_base)  # no es un fichero fijado: se reescribe cada vez
    areas = {}
    for f in fs:
        areas.setdefault(f["c"]["seccion"], []).append(f)
    for area, v in areas.items():
        (out / f"{slug(area)}.html").write_text(render_area(area, v, aviso, consulta))
    n_terr = generar_territorios(out, ids_t, base, fs, bal_base, bal_hoy, aviso, estac, quien_gobierna(pol_hoy.get("comunidades")), elecciones.cargar(root))
    por_id = {f["c"]["id"]: f for f in fs}
    (out / "europa.html").write_text(render_europa(ids_ue, por_id, base, actual, ue_base, ue_hoy, aviso))
    (out / "desgloses.html").write_text(render_desgloses(d_base, d_hoy, aviso))
    n_muni = M.generar(out, muni, muni_base, muni_hoy, base, aviso, estac, elecciones.cargar(root))
    (out / "datos.csv").write_text(render_csv(fs))
    (out / "historico.csv").write_text(render_historico_csv(hist))
    fallos = {"linea_base": f_base, "actual": f_act, "territorios_base": f_tb, "territorios_hoy": f_th,
              "estacionales": f_es, "ids_territoriales": f_it, "ue_base": f_ub, "ue_hoy": f_uh, "desgloses_base": f_db, "desgloses_hoy": f_dh, "municipios_lista": f_ml, "municipios_base": f_mb, "municipios_hoy": f_mh, "balance_base": f_bb, "balance_hoy": f_bh, "politica_xv": f_px, "politica_hoy": f_ph, "contexto": f_ctx}
    print(f"ok {day}: {len(base)} con línea base, {len(actual)} con dato actual, {len(fs)} indicadores, {n_terr} páginas de territorio, {n_muni} de municipio, {out}")
    print("recuento:", texto_recuento(f["val"] for f in fs))
    anotar(root, "legislatura", fallos)
    print("fallos:", {k: len(v) for k, v in fallos.items() if v} or "ninguno", f"({datetime.datetime.now() - t0})")
    return fallos


CRITICOS = ("actual", "politica_xv", "politica_hoy", "contexto")  # linea_base, territorios y balance (comunidades y provincias) fallan de forma esperada


def codigo_salida(fallos):
    graves = {k: fallos[k] for k in CRITICOS if fallos.get(k)}
    for k, v in graves.items():
        print(f"error en {k}: {v}", file=sys.stderr)
    return 1 if graves else 0


if __name__ == "__main__":
    sys.exit(codigo_salida(main()))
