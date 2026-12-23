"""Municipios de 50.000 habitantes o más y capitales de provincia: ficha de cada uno frente a su primer dato recogido.

Lo usa legislatura.main: fija la lista en data/legislatura/municipios.json, el primer dato de cada ficha en
data/legislatura/municipios-base.json, guarda cada día data/AAAA-MM-DD/municipios.json y genera site/legislatura/municipios/.
El MCP solo da el último dato de cada municipio (`comparar_territorios` no admite periodo para municipios): no hay archivo.
"""
import csv
import datetime
import io
import re
from html import escape

import comparar
import elecciones
from cunadeitor import call_tool

UMBRAL = 50000
LIMITE = 60  # máximo de `comparar_territorios` por llamada
CAPITALES = {  # codigo_ine: capital de provincia (comprobadas contra el MCP: todas salen en su comunidad)
    "01059": "Vitoria-Gasteiz", "02003": "Albacete", "03014": "Alicante", "04013": "Almería", "05019": "Ávila", "06015": "Badajoz",
    "07040": "Palma", "08019": "Barcelona", "09059": "Burgos", "10037": "Cáceres", "11012": "Cádiz", "12040": "Castellón de la Plana",
    "13034": "Ciudad Real", "14021": "Córdoba", "15030": "A Coruña", "16078": "Cuenca", "17079": "Girona", "18087": "Granada",
    "19130": "Guadalajara", "20069": "Donostia/San Sebastián", "21041": "Huelva", "22125": "Huesca", "23050": "Jaén", "24089": "León",
    "25120": "Lleida", "26089": "Logroño", "27028": "Lugo", "28079": "Madrid", "29067": "Málaga", "30030": "Murcia",
    "31201": "Pamplona/Iruña", "32054": "Ourense", "33044": "Oviedo", "34120": "Palencia", "35016": "Las Palmas de Gran Canaria",
    "36038": "Pontevedra", "37274": "Salamanca", "38038": "Santa Cruz de Tenerife", "39075": "Santander", "40194": "Segovia",
    "41091": "Sevilla", "42173": "Soria", "43148": "Tarragona", "44216": "Teruel", "45168": "Toledo", "46250": "València",
    "47186": "Valladolid", "48020": "Bilbao", "49275": "Zamora", "50297": "Zaragoza", "51001": "Ceuta", "52001": "Melilla"}
NOTA = ("Línea base: primer dato recogido el {recogido}; el MCP solo da el último dato de cada municipio, sin archivo. "
        "Municipios de 50.000 habitantes o más y capitales de provincia.")
CSV_MUNI = ["id", "nombre", "periodo_base", "valor_base", "texto_base", "periodo_ahora", "valor_ahora", "texto_ahora", "valoracion", "en_espana"]
RE_PERIODO = re.compile(r"\(([^()]+)\)\s*$")


def lista_municipios(comunidades, fallos):
    """[{nombre, provincia, comunidad, codigo_ine, poblacion}] con los de >= UMBRAL y las capitales, sin duplicados."""
    out = {}
    for c in comunidades:
        r = call_tool("comparar_territorios", {"indicador": "poblacion", "nivel": "municipios", "dentro_de": c, "limite": LIMITE})
        grandes = [x for x in r["clasificacion"] if x["valor"] >= UMBRAL]
        if len(grandes) >= LIMITE:
            fallos[f"limite {c}"] = f"{len(grandes)} municipios por encima del umbral: puede faltar alguno"
        for x in r["clasificacion"]:
            if x["valor"] >= UMBRAL or x["codigo_ine"] in CAPITALES:
                out.setdefault(x["codigo_ine"], {"nombre": x["nombre"], "provincia": x.get("provincia") or c, "comunidad": c,
                                                 "codigo_ine": x["codigo_ine"], "poblacion": x["valor"]})
    for k, n in CAPITALES.items():
        if k not in out:
            fallos[f"capital {k}"] = f"{n} no sale en la lista del MCP"
    return sorted(out.values(), key=lambda m: (m["comunidad"], m["nombre"]))


RE_EN_ESPANA = re.compile(r"Por (encima|debajo) del (\d+) % de los ([\d.]+) municipios de España con dato(, .+)?")


def abreviar(frase):
    """La frase de en_espana, si es exactamente el patrón habitual, como lista [encima|debajo, %, municipios, sufijo|None];
    cualquier otro texto se guarda tal cual. Así no hay ambigüedad al recomponer."""
    m = RE_EN_ESPANA.fullmatch(frase or "")
    if not m:
        return frase
    lista = [m[1], int(m[2]), int(m[3].replace(".", "")), m[4]]
    return lista if expandir(lista) == frase else frase  # solo si la vuelta es exacta


def expandir(frase):
    if not isinstance(frase, list):
        return frase
    lado, pct, n, sufijo = frase
    return f"Por {lado} del {pct} % de los {miles(n)} municipios de España con dato{sufijo or ''}"


def dato(item):
    """Lista guardada [periodo, valor, texto, en_espana abreviada, nombre?] -> dict."""
    return {"periodo": item[0], "valor": item[1], "texto": item[2], "en_espana": expandir(item[3]),
            "nombre": item[4] if len(item) > 4 else None}


def ficha(m):
    """Última ficha del municipio, por código INE (los nombres con barra o repetidos no se resuelven bien)."""
    r = call_tool("consultar_territorio", {"lugar": m["codigo_ine"], "tipo": "municipio", "detalle": "todo"})
    if r["lugar"].get("codigo_ine") != m["codigo_ine"]:
        raise RuntimeError(f"código INE distinto: {r['lugar'].get('codigo_ine')}")
    datos = {}
    for d in r["datos"]:
        periodo = d.get("periodo") or (RE_PERIODO.search(d["texto"]) or [None, None])[1]
        valor = d.get("valor") if isinstance(d.get("valor"), (int, float)) else None
        datos[d["indicador"]] = [periodo, valor, d["texto"], abreviar(d.get("en_espana")), d["nombre"]]  # lista: ahorra las claves
    return {"recogido_el": datetime.date.today().isoformat(), "enlace": r["lugar"]["enlace"], "datos": datos}


def fichas(lista):
    """fetch para `completar`: una sola petición por municipio y ejecución, aunque sirva a la base y a la copia diaria."""
    por_codigo, cache = {m["codigo_ine"]: m for m in lista}, {}

    def fetch(k):
        if k not in cache:
            cache[k] = ficha(por_codigo[k])
        return cache[k]
    return fetch


def sin_nombres(f):
    """La copia diaria no repite los nombres de los indicadores: salen de la base."""
    return {**f, "datos": {i: d[:4] for i, d in f["datos"].items()}}


def filas_municipio(codigo, base_m, hoy_m, catalogo, estac=frozenset()):
    """Una fila por indicador con dato en la base: {id, nombre, b, a, val, cambio}."""
    from legislatura import diferencia, subperiodo, valorar
    out = []
    hd = (hoy_m or {}).get(codigo, {}).get("datos", {})
    for i, b in ((i, dato(x)) for i, x in base_m.get(codigo, {}).get("datos", {}).items()):
        a = hd.get(i)
        a = dato(a) if a else None
        cat, ritmo = catalogo.get(i), False
        if not a:
            val, cambio = "sin_datos", ""
        elif a["periodo"] == b["periodo"]:
            val, cambio = "sin_dato_nuevo", ""
        elif i in estac and subperiodo(a["periodo"]) != subperiodo(b["periodo"]):  # sin serie: no hay ritmo interanual
            val, cambio, ritmo = "sin_valorar", "", True
        elif cat and b["valor"] is not None and a["valor"] is not None:
            val = valorar(b, a, cat["mejor_si"], cat["decimales"])
            cambio = diferencia(a["valor"], b["valor"], cat["decimales"])
        else:
            val, cambio = "sin_valorar", ""
        out.append({"id": i, "nombre": (cat or {}).get("nombre") or b.get("nombre") or i, "b": b, "a": a, "val": val, "cambio": cambio, "ritmo": ritmo})
    return out


def pagina(m):
    from legislatura import slug
    return f"muni-{slug(m['nombre'])}-{m['codigo_ine']}.html"


def filas_csv(filas_):
    return [[f["id"], f["nombre"], f["b"]["periodo"], f["b"]["valor"], f["b"]["texto"], f["a"]["periodo"] if f["a"] else None,
             f["a"]["valor"] if f["a"] else None, f["a"]["texto"] if f["a"] else None, f["val"], (f["a"] or f["b"]).get("en_espana")]
            for f in filas_]


def render_csv(filas_, cabecera_extra=(), extra=()):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([*cabecera_extra, *CSV_MUNI])
    w.writerows([[*extra, *r] for r in filas_])
    return buf.getvalue()


def render_municipio(m, filas_, enlace, recogido, aviso, resultado=None):
    from legislatura import CITA_CSV, SUSCRIBETE, TERR_PAGE, con_atom, texto_recuento
    marca = '<p class="aviso">Serie estacional con otro mes o trimestre que la línea base: sin serie por municipio, no se valora.</p>'
    cuerpo = "".join(
        f'<article id="{escape(f["id"])}"><h2>{escape(f["nombre"])}</h2>'
        f"<p>Línea base: {escape(f['b']['texto'])} ({escape(str(f['b']['periodo']))}) → ahora: "
        f"{escape(f['a']['texto']) + ' (' + escape(str(f['a']['periodo'])) + ')' if f['a'] else 'sin dato'}. "
        f"{('Cambio: ' + escape(f['cambio']) + '. ') if f['cambio'] else ''}"
        f"Valoración del indicador: <strong class=\"{f['val']}\">{escape(f['val'].replace('_', ' '))}</strong></p>"
        f"{marca if f.get('ritmo') else ''}"
        f"{('<p>' + escape((f['a'] or f['b']).get('en_espana') or '') + '</p>') if (f['a'] or f['b']).get('en_espana') else ''}</article>"
        for f in filas_)
    body = (f"<h1>{escape(m['nombre'])} ({escape(m['provincia'])})</h1>{elecciones.render_seccion(resultado)}<p><a href=\"index.html\">Todos los municipios</a> · "
            f"<a href=\"{escape(enlace)}\">Ficha en ¿Cómo va España?</a> · <a href=\"{comparar.enlace(m['nombre'], m['codigo_ine'])}\">Comparar con otro</a></p><p class=\"aviso\">{escape(aviso)}</p>"
            f"<p>{escape(NOTA.format(recogido=recogido))}</p><p>{texto_recuento(f['val'] for f in filas_)}</p>"
            f"<p><a href=\"{pagina(m)[:-5]}.csv\">Descargar CSV</a>. {escape(CITA_CSV)} "
            f"<a href=\"{pagina(m)[:-5]}.xml\">{SUSCRIBETE}</a>.</p>{cuerpo}")
    return con_atom(TERR_PAGE.format(title=escape(f"{m['nombre']} · Legislatura"), body=body), f"{pagina(m)[:-5]}.xml",
                    f"{m['nombre']}: indicadores con dato nuevo")


def miles(n):
    return f"{n:,}".replace(",", ".")


def render_indice(tablas, recogido, aviso):
    """tablas: [(comunidad, [(municipio, filas)])]."""
    from legislatura import CITA_CSV, SUSCRIBETE, TERR_PAGE, texto_recuento
    secciones = ""
    for comunidad, lista in tablas:
        filas_ = "".join(f"<tr><td><a href=\"{pagina(m)}\">{escape(m['nombre'])}</a></td><td>{miles(m['poblacion'])}</td>"
                         f"<td>{texto_recuento(f['val'] for f in fs)}</td></tr>" for m, fs in lista)
        secciones += (f"<h2>{escape(comunidad)} ({len(lista)})</h2><table><tr><th>Municipio</th><th>Población</th>"
                      f"<th>Recuento de indicadores</th></tr>{filas_}</table>")
    body = (f"<h1>Municipios grandes y capitales</h1><p><a href=\"../index.html\">Informe de la legislatura</a></p>"
            f"<p class=\"aviso\">{escape(aviso)}</p><p>{escape(NOTA.format(recogido=recogido))}</p>"
            f"<p><a href=\"comparar.html\">Comparar dos municipios</a></p><p><a href=\"datos.csv\">Descargar CSV de todos los municipios</a>. {escape(CITA_CSV)}</p>"
            f"<p>Cada municipio tiene su propio feed Atom ({SUSCRIBETE}) en su página, con los indicadores que cambian.</p>"
            f"{secciones or '<p>Todavía no hay datos.</p>'}")
    return TERR_PAGE.format(title="Municipios · Legislatura", body=body)


def generar(out, lista, base_m, hoy_m, catalogo, aviso, estac=frozenset(), resultados=None):
    """Escribe out/municipios/: índice, una página y un CSV por municipio con base, y datos.csv. Devuelve cuántas páginas."""
    carpeta = out / "municipios"
    carpeta.mkdir(parents=True, exist_ok=True)
    recogido = min((f["recogido_el"] for f in base_m.values()), default="")
    por_com, todo, n = {}, [], 0
    for m in lista:
        if m["codigo_ine"] not in base_m:
            continue
        filas_ = filas_municipio(m["codigo_ine"], base_m, hoy_m, catalogo, estac)
        enlace = base_m[m["codigo_ine"]]["enlace"]
        (carpeta / pagina(m)).write_text(render_municipio(m, filas_, enlace, base_m[m["codigo_ine"]]["recogido_el"], aviso, (resultados or {}).get(f"municipios/{m['codigo_ine']}")))
        (carpeta / pagina(m).replace(".html", ".csv")).write_text(render_csv(filas_csv(filas_)))
        todo += [[m["codigo_ine"], m["nombre"], m["provincia"], m["comunidad"], *r] for r in filas_csv(filas_)]
        por_com.setdefault(m["comunidad"], []).append((m, filas_))
        n += 1
    (carpeta / "datos.csv").write_text(render_csv(todo, ("codigo_ine", "municipio", "provincia", "comunidad")))
    from legislatura import TERR_PAGE
    comparar.escribir_json(carpeta, comparar.datos_municipios(todo, {i: c.get("seccion") for i, c in catalogo.items()}))  # las mismas filas que el CSV
    (carpeta / comparar.PAGINA).write_text(comparar.render(TERR_PAGE, "municipios", "Comparar dos municipios", "Municipio", "Todos los municipios", "datos.csv de todos los municipios"))
    (carpeta / "index.html").write_text(render_indice(sorted(por_com.items()), recogido, aviso))
    return n
