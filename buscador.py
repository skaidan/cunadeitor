#!/usr/bin/env python3
"""Buscador (site/buscar.html y site/buscar.json) con lo que ya hay en data/: no pide nada a la red ni guarda nada.

El índice es una lista compacta de {t: título, g: tipo, u: URL relativa a site/, d: contexto}: indicadores (los que tienen línea base, que son los que
tienen ancla en site/legislatura/<área>.html), comunidades, provincias, municipios (los que tienen página), parámetros oficiales y las páginas
principales. Si falta un fichero de data/, esa parte se omite. Las URL salen de las funciones que generan las páginas (`slug`, `pagina_territorio`,
`municipios.pagina`). La búsqueda la hace un JS mínimo en la propia página.
Uso: python3 buscador.py   (después de semanal.py)
"""
import json
import pathlib

import municipios as M
import erratas
from afondo import TEMAS
import comparar
import europeo
import presidentes
import presupuestos
import votaciones
from legislatura import leer, nombres_territorios, pagina_territorio, slug
from oficial import copias_parametros
import pagina

MAX_RESULTADOS = 50
LEG = "legislatura/"
PAGINAS = [  # (título, URL, contexto)
    ("Informe de la legislatura", LEG, "Último dato frente a la línea base del 29-N"),
    ("España frente a la UE", LEG + "europa.html", "Legislatura"),
    ("Desgloses por sexo y edad", LEG + "desgloses.html", "Legislatura"),
    ("Balance por territorio", LEG + "territorios/", "Comunidades autónomas y provincias"),
    ("Diferencias entre territorios", LEG + "territorios/diferencias.html", "Cuánto se separan entre sí"),
    ("Municipios grandes y capitales", LEG + "municipios/", "Legislatura"),
    ("Comparar dos territorios", LEG + "territorios/" + comparar.PAGINA, "Comunidades y provincias, lado a lado"),
    ("Comparar dos municipios", LEG + "municipios/" + comparar.PAGINA, "Municipio contra municipio"),
    ("Verificaciones", "verificaciones/", "Declaraciones cotejadas con los datos"),
    ("Promesas", "promesas/", "Programas y promesas frente a los datos"),
    ("Memoria", "memoria/", "Revisiones, previsiones y encuestas"),
    ("Titulares", "titulares/", "Cifras de titulares verificadas"),
    ("Resumen semanal", "semanal/", "Qué cambió cada semana"),
    ("Calendario de publicaciones", "calendario.html", "Qué publican los organismos oficiales esta semana y qué páginas cambiarán"),
    ("BOE diario", "boe.html", "Disposiciones generales publicadas"),
    ("Parámetros oficiales", "parametros.html", "Salario mínimo, IPREM, pensiones, impuestos y más"),
    ("Presupuestos del Estado", "presupuestos.html", "Situación, gasto por políticas y por ministerios"),
    ("Parlamento Europeo", "europeo.html", "Qué votó cada partido español en las votaciones finales del Pleno"),
    ("Precio de la luz", "luz.html", "Precio diario de la luz (PVPC y mayorista) desde el 29-N, con gráfica"),
    ("Presidentes", "presidentes.html", "Cómo se movió cada indicador principal en cada mandato, sin valorar"),
    ("Contratos y subvenciones", "contratos.html", "Contratación pública de los últimos 12 meses, mayores contratos y subvenciones"),
    ("Votaciones del Pleno", "votaciones.html", "Balance por grupo: derrotas, votaciones ajustadas y coincidencia"),
    ("El bolsillo", "bolsillo.html", "Inflación por tipo de hogar y comunidad, lo que ha subido la vida, salario mínimo y vivienda"),
    ("A fondo", "fondo/", "Inversión del Estado, embalses, electricidad, alimentos, zonas tensionadas, viviendas sin residentes y población"),
    *(("A fondo: " + t["titulo"], f"fondo/{t['slug']}.html", t["mide"]) for t in TEMAS),
    ("Estado de los datos", "estado.html", "Recogida y fallos"),
    ("Erratas", erratas.PAGINA, "Errores que se llegaron a publicar y ya están corregidos"),
    ("Metodología", "metodologia.html", "Cómo se calcula y qué hace una IA y qué no"),
    ("Informes anteriores", "informes/", "Un informe por día"),
]
NOMBRE_NIVEL = {"comunidades": "Comunidad", "provincias": "Provincia"}

PAGE = (pagina.abrir("", "Buscar", "Buscar", css="input[type=search]{width:min(30rem,100%)}button{padding:.3rem .8rem}li{margin:.4rem 0}.tipo{background:#eee;border-radius:3px;padding:0 .4rem;font-size:.85em}.aviso{border-left-color:#a00}")
        + """<h1>Buscar</h1>
<form id="formulario" action="buscar.html" method="get" role="search">
<label for="q">Indicadores, territorios, municipios y páginas</label><br>
<input id="q" name="q" type="search" autocomplete="off"> <button type="submit">Buscar</button>
</form>
<p id="aviso" class="aviso" role="alert" hidden></p>
<p id="estado" aria-live="polite"></p>
<ul id="resultados"></ul>
<noscript><p>La búsqueda necesita JavaScript. Mientras tanto: <a href="legislatura/">informe de la legislatura</a> ·
<a href="legislatura/territorios/">territorios</a> · <a href="legislatura/municipios/">municipios</a> · <a href="parametros.html">parámetros oficiales</a> ·
<a href="verificaciones/">verificaciones</a> · <a href="promesas/">promesas</a> · <a href="memoria/">memoria</a> · <a href="titulares/">titulares</a>.</p></noscript>
<script>
%%SCRIPT%%
</script>
""" + pagina.cerrar('<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). <a href="metodologia.html">Metodología</a> · <a href="erratas.html">Erratas</a></p>'))

SCRIPT = """var MAX = %%MAX%%;
function normalizar(s) { return String(s).normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase(); }
function buscar(indice, consulta, max) {
  var palabras = normalizar(consulta).split(/\\s+/).filter(Boolean);
  if (!palabras.length) return { total: 0, items: [] };
  var q = palabras.join(" "), hallados = [];
  indice.forEach(function (e) {
    var nt = normalizar(e.t);
    if (!palabras.every(function (p) { return normalizar(e.t + " " + (e.d || "")).indexOf(p) !== -1; })) return;
    var rango = 2;
    if (nt.indexOf(q) === 0) rango = 0;
    else {
      var ws = nt.split(/[^a-z0-9]+/).filter(Boolean);
      if (palabras.every(function (p) { return ws.some(function (w) { return w.indexOf(p) === 0; }); })) rango = 1;
    }
    hallados.push({ e: e, r: rango, n: nt });
  });
  hallados.sort(function (a, b) {
    return a.r - b.r || (a.n < b.n ? -1 : a.n > b.n ? 1 : 0) || (a.e.g < b.e.g ? -1 : a.e.g > b.e.g ? 1 : 0) || (a.e.u < b.e.u ? -1 : a.e.u > b.e.u ? 1 : 0);
  });
  return { total: hallados.length, items: hallados.slice(0, max).map(function (h) { return h.e; }) };
}
if (typeof document !== "undefined") {
  var campo = document.getElementById("q"), estado = document.getElementById("estado");
  var lista = document.getElementById("resultados"), aviso = document.getElementById("aviso"), indice = null;
  var pintar = function () {
    var q = campo.value;
    history.replaceState(null, "", location.pathname + (q ? "?q=" + encodeURIComponent(q) : ""));
    while (lista.firstChild) lista.removeChild(lista.firstChild);
    if (!indice) return;
    if (!q.trim()) { estado.textContent = "Escribe una o más palabras para buscar."; return; }
    var r = buscar(indice, q, MAX);
    estado.textContent = r.total === 0 ? "Sin resultados" : r.total > r.items.length
      ? "Mostrando " + r.items.length + " de " + r.total + " resultados; afina la búsqueda para ver el resto."
      : r.total + (r.total === 1 ? " resultado" : " resultados");
    r.items.forEach(function (e) {
      var li = document.createElement("li"), a = document.createElement("a"), tipo = document.createElement("span");
      a.textContent = e.t;
      if (!/^[a-z][a-z0-9+.-]*:/i.test(e.u)) a.setAttribute("href", e.u);
      tipo.className = "tipo";
      tipo.textContent = e.g;
      li.appendChild(a);
      li.appendChild(document.createTextNode(" "));
      li.appendChild(tipo);
      if (e.d) li.appendChild(document.createTextNode(" " + e.d));
      lista.appendChild(li);
    });
  };
  campo.value = new URLSearchParams(location.search).get("q") || "";
  campo.addEventListener("input", pintar);
  document.getElementById("formulario").addEventListener("submit", function (ev) { ev.preventDefault(); pintar(); });
  fetch("buscar.json").then(function (r) {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then(function (d) { indice = d; pintar(); }).catch(function () {
    aviso.hidden = false;
    aviso.textContent = "No se ha podido cargar el índice de búsqueda. Usa el menú de arriba o inténtalo de nuevo más tarde.";
  });
}"""


def render_pagina():
    return PAGE.replace("%%SCRIPT%%", SCRIPT.replace("%%MAX%%", str(MAX_RESULTADOS)))


def ultima_copia(root, nombre):
    copias = sorted((root / "data").glob(f"????-??-??/{nombre}"))
    return leer(copias[-1]) if copias else {}


def indice_indicadores(base):
    return [{"t": b["nombre"], "g": "Indicador", "u": f"{LEG}{slug(b['seccion'])}.html#{i}", "d": b["seccion"]}
            for i, b in base.items() if isinstance(b, dict) and b.get("nombre") and b.get("seccion")]


def indice_areas(base):
    return [(s, f"{LEG}{slug(s)}.html", "Área del informe de la legislatura") for s in sorted({b["seccion"] for b in base.values() if b.get("seccion")})]


def indice_territorios(bal_base, bal_hoy):
    return [{"t": n, "g": NOMBRE_NIVEL[nivel], "u": f"{LEG}territorios/{pagina_territorio(nivel, n)}", "d": "Balance de la legislatura"}
            for nivel in NOMBRE_NIVEL for n in nombres_territorios(nivel, bal_base, bal_hoy)]


def indice_municipios(lista, base):
    return [{"t": m["nombre"], "g": "Municipio", "u": f"{LEG}municipios/{M.pagina(m)}", "d": f"{m['provincia']}, {m['comunidad']}"}
            for m in lista if m["codigo_ine"] in base]


def indice_parametros(root):
    copias = copias_parametros(root)
    datos = copias[-1][1] if copias else leer(root / "data" / "legislatura" / "parametros-base.json")
    return [{"t": p["nombre"], "g": "Parámetro", "u": f"parametros.html#{g['id']}-{p['id']}", "d": g["grupo"]}
            for g in (datos or {}).get("grupos", []) for p in g["parametros"]]


def indice_erratas(root):
    return [{"t": e["titulo"], "g": "Errata", "u": f"{erratas.PAGINA}#{e['id']}", "d": f"Corregida el {erratas.fecha_es(e['corregido'])}"} for e in erratas.cargar(root)]


def indice_votaciones(root):
    cierre = leer(root.joinpath(*votaciones.RUTA_XV))
    return [{"t": f"Votaciones del Pleno: {g['nombre']}", "g": "Votaciones", "u": f"{votaciones.PAGINA}#xv-{g['grupo'].lower()}", "d": "Cierre de la XV legislatura"}
            for g in (cierre.get("votaciones_del_pleno") or {}).get("grupos", [])]


def indice_presupuestos(root):
    ps = presupuestos.ultima_copia(root)
    if not ps:
        return []
    out = []
    for a in ps[1].get("por_politicas_de_gasto") or []:
        out.append({"t": f"Presupuestos: {a['nombre']}", "g": "Presupuestos", "u": f"{presupuestos.PAGINA}#area-{a['codigo']}", "d": f"Área de gasto, ejercicio {ps[1]['ano']}"})
        out += [{"t": f"Presupuestos: {p['nombre']}", "g": "Presupuestos", "u": f"{presupuestos.PAGINA}#politica-{p['codigo']}", "d": f"Política de gasto, ejercicio {ps[1]['ano']}"}
                for p in a.get("politicas") or []]
    return out


def indice_presidentes(root):
    c = presidentes.ultima_copia(root)
    if not c:
        return []
    return [{"t": f"Presidentes: {f['dato']}", "g": "Presidentes", "u": f"{presidentes.PAGINA}#{f['indicador']}", "d": "Indicador por mandato"} for f in c[1].get("tabla") or []]


def indice_europeo(root):
    r = europeo.ultimo_resumen(root)
    if not r:
        return []
    return [{"t": f"Parlamento Europeo: {p['partido']}", "g": "Parlamento Europeo", "u": f"{europeo.PAGINA}#{europeo.ancla(p['partido'])}", "d": f"{p['nombre']}, {p['escanos']} escaños"}
            for p in r[1].get("partidos") or []]


def construir(root):
    leg = root / "data" / "legislatura"
    base = leer(leg / "linea-base.json")
    lista = leer(leg / "municipios.json")
    paginas = [*PAGINAS, *indice_areas(base)]
    out = [*indice_indicadores(base),
           *indice_territorios(leer(leg / "territorios-balance-base.json"), ultima_copia(root, "territorios-balance.json")),
           *indice_municipios(lista if isinstance(lista, list) else [], leer(leg / "municipios-base.json")),
           *indice_parametros(root),
           *indice_erratas(root),
           *indice_votaciones(root),
           *indice_presupuestos(root),
           *indice_presidentes(root),
           *indice_europeo(root),
           *({"t": t, "g": "Página", "u": u, "d": d} for t, u, d in paginas)]
    return sorted(out, key=lambda e: (e["g"], e["t"], e["u"]))


def main(root=pathlib.Path(".")):
    site = root / "site"
    site.mkdir(parents=True, exist_ok=True)
    indice = construir(root)
    (site / "buscar.json").write_text(json.dumps(indice, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (site / "buscar.html").write_text(render_pagina(), encoding="utf-8")
    print(f"ok: {len(indice)} entradas en {site / 'buscar.json'}")
    return indice


if __name__ == "__main__":
    main()
