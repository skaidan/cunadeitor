#!/usr/bin/env python3
"""Comparar dos territorios (o dos municipios) en una página estática, con JS mínimo, sin dependencias y sin `innerHTML`.

No es un script: lo usan `legislatura.generar_territorios` y `municipios.generar`, que le pasan las MISMAS filas que escriben en su `datos.csv`, para que la página y el CSV no puedan diferir.
Escribe, junto al índice de cada carpeta, `comparar.html` y `comparar.json`. La URL admite `?a=` y `?b=`: en territorios el nombre (o «nombre (nivel)» si sale en comunidad y provincia; un nombre ambiguo no se adivina) y en municipios el código INE.

comparar.json (compacto):
  {"indicadores": {id: {nombre, seccion, unidad, orden}}, "territorios": [{"t": nombre, "g": grupo, "k": clave de la URL (en territorios solo si el nombre está en dos niveles), "v": {id: [...]}}]}
  - Los indicadores van agrupados por sección, en el orden de la primera aparición de cada sección y, dentro de ella, en el de la página del territorio.
  - Los valores son TEXTO ya formateado (el de las páginas del territorio o del municipio, con su unidad y decimales): el JS no formatea números.
  - territorios: g = «Comunidad autónoma» o «Provincia»; v[id] = [periodo_base, texto_base, periodo_ahora, texto_ahora, puesto_ahora, de]. `orden` es el del puesto.
  - municipios: g = su provincia, c = su comunidad (la página agrupa por comunidad) y k = código INE; v[id] = [periodo_base, texto_base, periodo_ahora, texto_ahora, en_espana].
    No hay puesto: va `en_espana`, el texto de la fuente (cómo está el municipio frente a los de España). Si la base es igual que ahora, periodo_base es «=» y texto_base None.
Neutral: se muestran los dos valores, sin colores ni «mejor» o «peor».
"""
import json
from html import escape
from urllib.parse import quote

PAGINA = "comparar.html"
JSON = "comparar.json"
GRUPO_NIVEL = {"comunidades": "Comunidad autónoma", "provincias": "Provincia"}
NOMBRE_NIVEL = {"comunidades": "Comunidades autónomas", "provincias": "Provincias"}
IGUAL = "="  # en el periodo base de un municipio: la base es igual que ahora
INDICE_DE_PUESTO = 4  # posición de `puesto_ahora` en v de territorios


def clave(t, g, duplicados):
    """Lo que va en `?a=`: el nombre, y «nombre (grupo)» si el nombre sale en dos niveles (Madrid es comunidad y provincia)."""
    return f"{t} ({g})" if t in duplicados else t


def duplicados_de(territorios):
    vistos, dup = {}, set()
    for t, g in territorios:
        if t in vistos and vistos[t] != g:
            dup.add(t)
        vistos.setdefault(t, g)
    return dup


def enlace(t, k=None):
    """href de «Comparar con otro» desde la página de un territorio o municipio: comparar.html?a=<clave>, con la clave codificada y escapada."""
    return f"{PAGINA}?a={escape(quote(k or t, safe=''))}"


def agrupar(indicadores):
    """Los indicadores agrupados por sección, en el orden de su primera aparición, y en su orden dentro de cada sección."""
    secciones = {}
    for i, ind in indicadores.items():
        secciones.setdefault(ind["seccion"], []).append(i)
    return {i: indicadores[i] for ids in secciones.values() for i in ids}


def datos_territorios(todo, textos):
    """`todo`: las filas de territorios/datos.csv, [nivel, territorio, id, nombre, seccion, unidad, periodo_base, valor_base, periodo_ahora, valor_ahora,
    puesto_base, puesto_ahora, de, orden, valoracion], en el orden en que se escriben; `textos`: para cada fila, (texto_base, texto_ahora) tal como los
    muestran las páginas del territorio (con su unidad y sus decimales; None si no hay dato). `k` solo va si el nombre sale en dos niveles."""
    indicadores, territorios = {}, {}
    duplicados = duplicados_de((r[1], GRUPO_NIVEL[r[0]]) for r in todo)
    for (nivel, nombre, i, nom, seccion, unidad, pb, _vb, pa, _va, _pub, pua, de, orden, _val), (tb, ta) in zip(todo, textos, strict=True):
        indicadores.setdefault(i, {"nombre": nom, "seccion": seccion, "unidad": unidad, "orden": orden})
        g = GRUPO_NIVEL[nivel]
        t = territorios.setdefault((nivel, nombre), {"t": nombre, "g": g, "v": {}})
        if nombre in duplicados:
            t["k"] = clave(nombre, g, duplicados)
        t["v"][i] = [pb, tb, pa, ta, pua, de]
    return {"indicadores": agrupar(indicadores), "territorios": list(territorios.values())}


def datos_municipios(todo, meta):
    """`todo`: las filas de municipios/datos.csv, [codigo_ine, municipio, provincia, comunidad, id, nombre, periodo_base, valor_base, texto_base, periodo_ahora, valor_ahora,
    texto_ahora, valoracion, en_espana]; `meta`: {id: seccion} de los indicadores (la sección no está en el CSV). `k` es el código INE. Si la base es igual que
    ahora (mismo periodo y texto), va «=» en el periodo base y None en el texto, para no repetirlo."""
    indicadores, territorios = {}, {}
    for codigo, nombre, provincia, comunidad, i, nom, pb, _vb, tb, pa, _va, ta, _val, esp in todo:
        indicadores.setdefault(i, {"nombre": nom, "seccion": meta.get(i) or "Indicadores", "unidad": None, "orden": None})
        t = territorios.setdefault(codigo, {"t": nombre, "g": provincia, "c": comunidad, "k": codigo, "v": {}})
        if ta is not None and (pb, tb) == (pa, ta):
            pb, tb = IGUAL, None
        t["v"][i] = [pb, tb, pa, ta, esp]
    return {"indicadores": agrupar(indicadores), "territorios": list(territorios.values())}


def escribir_json(carpeta, datos):
    (carpeta / JSON).write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


SCRIPT = """var CONFIG = %%CONFIG%%;
function el(tag, texto, atributos) {
  var e = document.createElement(tag);
  if (texto !== undefined && texto !== null) e.textContent = texto;
  Object.keys(atributos || {}).forEach(function (k) { e.setAttribute(k, atributos[k]); });
  return e;
}
function periodo(p) { return p === null || p === undefined || p === "" ? "" : " (" + p + ")"; }
// el texto ya viene formateado desde Python, con su unidad; el periodo solo se añade si el texto no lo lleva
function valor(d, i, ip) {
  if (!d || d[i] === null || d[i] === undefined || d[i] === "") return "sin dato";
  var t = String(d[i]), p = d[ip];
  return p && t.indexOf("(" + p + ")") < 0 ? t + periodo(p) : t;
}
function base(d, i, ip) { return d && d[0] === "=" ? "igual que ahora" : valor(d, i, ip); }
function periodoBase(d) { return d[0] === "=" ? d[2] : d[0]; }
function puesto(d) {
  if (CONFIG.modo === "municipios") return d && d[4] ? String(d[4]) : "sin dato";
  return d && d[4] !== null && d[4] !== undefined ? d[4] + " de " + d[5] : "sin dato";
}
function comparar(datos, a, b, salida) {
  var filas = [], soloA = 0, soloB = 0;
  Object.keys(datos.indicadores).forEach(function (id) {
    var va = a.v[id], vb = b.v[id];
    if (va && vb) filas.push(id);
    else if (va) soloA++;
    else if (vb) soloB++;
  });
  var envoltorio = el("div", null, { "class": "tabla" }), tabla = el("table"), cab = el("tr");
  var puestoCab = CONFIG.modo === "municipios" ? ["En España según A", "En España según B"] : ["Puesto A", "Puesto B", "Orden del puesto"];
  ["Indicador", a.t + " ahora", b.t + " ahora", a.t + " en la línea base", b.t + " en la línea base"].concat(puestoCab).forEach(function (t) {
    cab.appendChild(el("th", t, { scope: "col" }));
  });
  tabla.appendChild(cab);
  var seccion = null, columnas = 5 + puestoCab.length;
  filas.forEach(function (id) {
    var ind = datos.indicadores[id], va = a.v[id], vb = b.v[id];
    if (ind.seccion !== seccion) {
      seccion = ind.seccion;
      var fs = el("tr"), th = el("th", seccion, { scope: "colgroup", colspan: String(columnas) });
      fs.appendChild(th);
      tabla.appendChild(fs);
    }
    var tr = el("tr"), nom = el("th", ind.nombre, { scope: "row" });
    if (va[2] && vb[2] && va[2] !== vb[2]) nom.appendChild(el("small", " (periodos distintos)"));
    var pba = periodoBase(va), pbb = periodoBase(vb);
    if (pba && pbb && pba !== pbb) nom.appendChild(el("small", " (periodos distintos en la línea base)"));
    tr.appendChild(nom);
    [valor(va, 3, 2), valor(vb, 3, 2), base(va, 1, 0), base(vb, 1, 0)].forEach(function (t) { tr.appendChild(el("td", t)); });
    tr.appendChild(el("td", puesto(va)));
    tr.appendChild(el("td", puesto(vb)));
    if (CONFIG.modo !== "municipios") tr.appendChild(el("td", ind.orden || ""));
    tabla.appendChild(tr);
  });
  envoltorio.appendChild(tabla);
  salida.appendChild(envoltorio);
  salida.appendChild(el("p", filas.length + " indicadores en común. Solo " + a.t + ": " + soloA + ". Solo " + b.t + ": " + soloB + "."));
}
if (typeof document !== "undefined") {
  var selA = document.getElementById("a"), selB = document.getElementById("b");
  var aviso = document.getElementById("aviso"), salida = document.getElementById("resultado"), datos = null;
  var avisar = function (t) { aviso.hidden = !t; aviso.textContent = t || ""; };
  var rellenar = function (sel) {
    sel.appendChild(el("option", "Elige uno", { value: "" }));
    var grupos = {}, orden = [];
    datos.territorios.forEach(function (t) {
      var g = CONFIG.modo === "municipios" ? t.c : (t.g === "Provincia" ? "Provincias" : "Comunidades autónomas");
      if (!grupos[g]) { grupos[g] = el("optgroup", null, { label: g }); orden.push(g); }
      grupos[g].appendChild(el("option", t.t, { value: t.k || t.t }));
    });
    orden.forEach(function (g) { sel.appendChild(grupos[g]); });
  };
  var buscar = function (k) { return datos.territorios.filter(function (t) { return (t.k || t.t) === k; })[0] || null; };
  // un nombre que no es clave: vale si es de uno solo; si es de varios, no se elige
  var porNombre = function (n) { return datos.territorios.filter(function (t) { return t.t === n; }); };
  var ambiguos = [], invalidos = false;
  var resolver = function (q) {
    if (!q || buscar(q)) return q;
    var c = porNombre(q);
    if (c.length === 1) return c[0].k || c[0].t;
    if (c.length > 1) ambiguos.push(q + " es " + c.map(function (t) { return t.g.toLowerCase(); }).join(" y ") + ": elige una en la lista");
    return q;
  };
  var pintar = function (desdeUrl) {
    while (salida.firstChild) salida.removeChild(salida.firstChild);
    var ka = selA.value, kb = selB.value;
    history.replaceState(null, "", location.pathname + (ka || kb ? "?a=" + encodeURIComponent(ka) + "&b=" + encodeURIComponent(kb) : ""));
    var a = ka ? buscar(ka) : null, b = kb ? buscar(kb) : null;
    if (!a || !b) { avisar(ambiguos.length ? ambiguos.join(". ") + "." : invalidos ? "Alguno de los elegidos en el enlace no existe. Elige otros dos." : (desdeUrl && !ka && !kb ? "" : "Elige dos para compararlos.")); return; }
    if (a === b) { avisar("Elige dos distintos."); return; }
    avisar("");
    comparar(datos, a, b, salida);
  };
  fetch("comparar.json").then(function (r) {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then(function (d) {
    datos = d;
    rellenar(selA);
    rellenar(selB);
    var q = new URLSearchParams(location.search), qa = q.get("a") || "", qb = q.get("b") || "";
    qa = resolver(qa);
    qb = resolver(qb);
    selA.value = buscar(qa) ? qa : "";
    selB.value = buscar(qb) ? qb : "";
    invalidos = Boolean((qa && !buscar(qa) && !ambiguos.length) || (qb && !buscar(qb) && !ambiguos.length));
    selA.addEventListener("change", function () { invalidos = false; ambiguos = []; pintar(false); });
    selB.addEventListener("change", function () { invalidos = false; ambiguos = []; pintar(false); });
    pintar(true);
  }).catch(function () {
    avisar("No se ha podido cargar los datos de la comparación. Descarga el CSV o inténtalo de nuevo más tarde.");
  });
}"""


def render(plantilla, modo, titulo, etiqueta, indice, csv_texto):
    """La página: `plantilla` es la TERR_PAGE de la legislatura (con {title} y {body}); modo «territorios» o «municipios»."""
    cuerpo = (f"<h1>{escape(titulo)}</h1><p><a href=\"index.html\">{escape(indice)}</a></p>"
              "<p>Se muestran los dos valores; esta página no dice cuál es mejor. Solo salen los indicadores que tienen los dos "
              + ("territorios" if modo == "territorios" else "municipios") + ".</p>"
              f'<p><label for="a">{escape(etiqueta)} A</label> <select id="a"></select></p>'
              f'<p><label for="b">{escape(etiqueta)} B</label> <select id="b"></select></p>'
              '<p id="aviso" class="aviso" role="alert" hidden></p><div id="resultado" aria-live="polite"></div>'
              f'<noscript><p>La comparación necesita JavaScript. Mientras tanto: <a href="datos.csv">{escape(csv_texto)}</a>.</p></noscript>'
              "<script>\n" + SCRIPT.replace("%%CONFIG%%", json.dumps({"modo": modo})) + "\n</script>")
    return plantilla.format(title=escape(f"{titulo} · Legislatura"), body=cuerpo)
