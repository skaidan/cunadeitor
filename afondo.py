#!/usr/bin/env python3
"""A fondo (site/fondo/): una página por tema de `datos_a_fondo` y un índice. Sin valorar y sin causas.

Ocho temas (el de población junta dos llamadas, `piramide_de_poblacion` y `nacidos_en_el_extranjero`): inversión del Estado, embalses, generación
eléctrica, precios y consumo de alimentos, zonas tensionadas, viviendas sin residentes y población. Cada uno es una fila de TEMAS: {tema, slug, título,
llamadas, validar, resumir, render} con el código común de recogida, guardado y página.
- Recogida SEMANAL: un tema se pide si han pasado 7 días o más desde su última recogida correcta (data/estado.json, script «afondo»), si la última falló
  o si no hay datos. Un push normal no llama a nada; un tema caído no afecta a los demás.
- Validación ESTRICTA antes de guardar (tipos, números finitos, listas completas, claves únicas, sumas): un dato raro es un fallo anotado del tema, se
  conserva la copia anterior y no se fija la base. Se guarda solo lo que se muestra o se compara, en JSON compacto.
- La base es el primer dato recogido: data/legislatura/fondo-base/<tema>.json ({recogido, datos}). Las copias, data/fondo/<tema>/AAAA-MM-DD.json,
  solo si el contenido cambia; los textos (avisos, fuentes) se omiten en la copia si son los de la base.
Uso: python3 afondo.py   (después de bolsillo.py, antes de feed.py)
"""
import datetime
import math
import os
import pathlib
import re
from html import escape

from bolsillo import MESES, RespuestaInvalida, es_num, es_txt, exigir, fecha_es, num, pct, periodo_es, puntos, sin_instrucciones
from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

DIAS = 7
ESPERA_AVISO = 8  # estado.py avisa si pasan más de estos días sin una ejecución
LICENCIA = "Datos de ¿Cómo va España? (CC BY 4.0), de las fuentes oficiales citadas."
AZUL, NARANJA = "#1a73b8", "#c0562b"  # validados con la skill dataviz (CVD ΔE ≥ 20, contraste ≥ 3:1)

PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.3rem;text-align:left;vertical-align:top}}
td.n,th.n{{text-align:right}}.tabla{{overflow-x:auto}}svg{{max-width:100%;height:auto}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body>
<nav><a href="../">Inicio</a> · <a href="../legislatura/">Legislatura</a> · <a href="../verificaciones/">Verificaciones</a> · <a href="../promesas/">Promesas</a> · <a href="../memoria/">Memoria</a> · <a href="../titulares/">Titulares</a> · <a href="../semanal/">Semanal</a> · <a href="../bolsillo.html">Bolsillo</a> · <a href="./">A fondo</a> · <a href="../buscar.html">Buscar</a> · <a href="../estado.html">Estado</a> · <a href="../metodologia.html">Metodología</a> · <a href="../informes/">Informes anteriores</a></nav>
{body}
<footer><p>{pie} <a href="../metodologia.html#afondo">Metodología</a> · <a href="../erratas.html">Erratas</a></p></footer></body></html>
"""


# --- validación -------------------------------------------------------------------------------------------------------

def numero(x, nombre, minimo=0.0):
    exigir(es_num(x) and x >= minimo, f"«{nombre}» no es un número válido")
    return x


def entero(x, nombre):
    exigir(es_num(x) and float(x).is_integer() and x >= 0, f"«{nombre}» no es un entero válido")
    return int(x)


def texto(x, nombre):
    exigir(es_txt(x), f"«{nombre}» no es texto")
    return x


def fecha_iso(x, nombre):
    texto(x, nombre)
    try:
        datetime.date.fromisoformat(x)
    except ValueError:
        raise RespuestaInvalida(f"«{nombre}» no es una fecha")
    return x


def objeto(x, nombre):
    exigir(isinstance(x, dict), f"«{nombre}» no es un objeto")
    return x


def lista(x, nombre, n=None, minimo=None):
    exigir(isinstance(x, list), f"«{nombre}» no es una lista")
    if n is not None:
        exigir(len(x) == n, f"«{nombre}» trae {len(x)} elementos, no {n}")
    if minimo is not None:
        exigir(len(x) >= minimo, f"«{nombre}» trae {len(x)} elementos, menos de {minimo}")
    return x


def unicos(claves, nombre):
    exigir(len(set(claves)) == len(claves), f"hay «{nombre}» repetidos")


def url_ok(x, nombre):
    texto(x, nombre)
    exigir(re.match(r"https://\S+$", x) is not None, f"«{nombre}» no es una URL")
    return x


def aviso(x, nombre):
    """Texto del MCP para el lector, sin las frases que son instrucciones para quien redacta."""
    t = sin_instrucciones(texto(x, nombre))
    exigir(t != "", f"«{nombre}» queda vacío")
    return t


def fuentes_de(*fs):
    out = []
    for f in fs:
        if isinstance(f, dict):
            par = [texto(f.get("nombre"), "fuente"), url_ok(f.get("url"), "url de la fuente")]
        else:
            par = list(f)
        if par not in out:
            out.append(par)
    exigir(out, "faltan las fuentes")
    return out


def textos_de(r, avisos, fuentes, licencia=None):
    t = {"avisos": avisos, "fuentes": fuentes, "enlace": url_ok(r.get("enlace"), "enlace")}
    if licencia:
        t["licencia"] = aviso(licencia, "licencia")
    return t


def cerca(a, b, tol, nombre):
    exigir(abs(a - b) <= tol, f"{nombre}: {a} no cuadra con {b}")


def entero_lista(filas, i, nombre):
    return [entero(f[i], nombre) for f in filas]


def validar_inversion(rs):
    r = objeto(rs["ejecucion_de_la_inversion"], "respuesta")
    en = objeto(r.get("ano_en_curso"), "ano_en_curso")

    def par(x, nombre):
        x = objeto(x, nombre)
        p, e, pc = numero(x.get("presupuestado"), nombre), numero(x.get("ejecutado"), nombre), numero(x.get("ejecutado_pct"), nombre)
        exigir(p > 0, f"«{nombre}» presupuestado cero")
        cerca(round(e / p * 100, 1), pc, 0.11, f"{nombre}: porcentaje ejecutado")
        return [int(round(p)), int(round(e))]

    def ambitos(x, nombre):
        x = objeto(x, nombre)
        return {"t": par(x.get("ministerio_de_transportes"), nombre + " (Transportes)"), "e": par(x.get("todo_el_estado"), nombre + " (Estado)")}
    ano, mes = entero(en.get("ano"), "ano"), entero(en.get("hasta_el_mes"), "hasta_el_mes")
    exigir(2000 < ano < 2100 and 1 <= mes <= 12, "año o mes fuera de rango")
    cerrados = []
    for c in lista(r.get("anos_cerrados"), "anos_cerrados", minimo=3):
        c = objeto(c, "año cerrado")
        a = ambitos(c, "año cerrado")
        exigir(isinstance(c.get("provisional"), bool), "«provisional» no es booleano")
        cerrados.append([entero(c.get("ano"), "ano"), int(c["provisional"]), *a["t"], *a["e"]])
    unicos([c[0] for c in cerrados], "años cerrados")
    cerrados = [c for c in cerrados if c[0] != ano]  # el año en curso puede salir ya entre los cerrados: no se duplica
    anos = [c[0] for c in cerrados]
    exigir(len(anos) >= 3 and max(anos) <= ano and anos == sorted(anos, reverse=True), "los años cerrados no van del más reciente al más antiguo")
    return {"ano": ano, "mes": mes, "ahora": ambitos(en, "año en curso"), "antes": ambitos(en.get("a_la_misma_fecha_del_ano_anterior"), "año anterior"),
            "cerrados": cerrados,
            "textos": textos_de(r, [aviso(r.get("como_leer"), "como_leer")], fuentes_de(r.get("fuente")))}


def validar_embalses(rs):
    r = objeto(rs["embalses"], "respuesta")
    e = objeto(r.get("espana"), "espana")
    n, agua, cap = (entero(e.get(k), k) for k in ("embalses", "agua_hm3", "capacidad_hm3"))
    pc = numero(e.get("porcentaje"), "porcentaje")
    exigir(cap > 0 and n > 0, "capacidad o embalses a cero")
    cerca(round(agua / cap * 100, 1), pc, 0.11, "porcentaje de España")
    cuencas = []
    for c in lista(r.get("por_cuenca"), "por_cuenca", minimo=10):
        c = objeto(c, "cuenca")
        cn, ca, cc, cp = texto(c.get("cuenca"), "cuenca"), entero(c.get("embalses"), "embalses"), entero(c.get("agua_hm3"), "agua"), entero(c.get("capacidad_hm3"), "capacidad")
        pcc = numero(c.get("porcentaje"), "porcentaje de la cuenca")
        exigir(cp > 0, "cuenca sin capacidad")
        cerca(round(cc / cp * 100, 1), pcc, 0.11, f"porcentaje de {cn}")
        cuencas.append([cn, ca, cc, cp, pcc])
    unicos([c[0] for c in cuencas], "cuencas")
    cerca(sum(c[1] for c in cuencas), n, 0, "embalses por cuenca")
    cerca(sum(c[2] for c in cuencas), agua, len(cuencas), "agua por cuenca")
    cerca(sum(c[3] for c in cuencas), cap, len(cuencas), "capacidad por cuenca")
    s = objeto(r.get("sequia_y_escasez"), "sequia_y_escasez")
    return {"fecha": fecha_iso(e.get("fecha") or r.get("fecha"), "fecha"), "espana": [n, agua, cap, pc], "cuencas": cuencas,
            "sequia": {"a": fecha_iso(s.get("situacion_a"), "situacion_a"), "informe": texto(s.get("informe"), "informe"),
                       "emergencia": numero(s.get("superficie_en_emergencia_pct"), "emergencia"), "alerta": numero(s.get("superficie_en_alerta_pct"), "alerta"),
                       "pdf": url_ok(s.get("informe_pdf"), "informe_pdf")},
            "textos": textos_de(r, [aviso(s.get("que_es"), "que_es de la sequía")],
                                fuentes_de(r.get("fuente"), [texto(s.get("fuente"), "fuente de la sequía"), url_ok(s.get("url_fuente"), "url_fuente")]))}


def tecnologias(x, nombre, n=None, minimo=None):
    out = []
    for t in lista(x, nombre, n=n, minimo=minimo):
        t = objeto(t, nombre)
        exigir(isinstance(t.get("renovable"), bool), "«renovable» no es booleano")
        out.append([texto(t.get("tecnologia"), "tecnologia"), int(t["renovable"]), numero(t.get("gwh"), "gwh"), numero(t.get("porcentaje"), "porcentaje")])
    unicos([t[0] for t in out], nombre)
    return out


def validar_electricidad(rs):
    r = objeto(rs["generacion_electrica"], "respuesta")
    d12, dm, dc = objeto(r.get("espana_ultimos_12_meses"), "12 meses"), objeto(r.get("espana_ultimo_mes"), "último mes"), objeto(r.get("espana_en_el_periodo_de_las_comunidades"), "España en el periodo de las comunidades")
    t12 = tecnologias(d12.get("por_tecnologia"), "tecnologías de 12 meses", minimo=10)
    cerca(sum(t[2] for t in t12), numero(d12.get("gwh"), "gwh"), 0.005 * d12["gwh"], "suma de tecnologías")
    tm = tecnologias(dm.get("por_tecnologia"), "tecnologías del último mes", minimo=1)  # solo las mayores
    exigir(len(tm) <= len(t12), "el último mes trae más tecnologías que los 12 meses")
    cols = ["ano", "gwh", "renovable_pct", "primera_tecnologia", "su_porcentaje"]
    pa = objeto(r.get("por_ano"), "por_ano")
    exigir(pa.get("columnas") == cols, "las columnas de por_ano no son las esperadas")
    anos = []
    for f in lista(pa.get("filas"), "filas de por_ano", minimo=10):
        f = lista(f, "fila de por_ano", n=5)
        anos.append([entero(f[0], "año"), numero(f[1], "gwh"), numero(f[2], "renovable_pct"), texto(f[3], "tecnología"), numero(f[4], "porcentaje")])
    unicos([a[0] for a in anos], "años")
    comunidades = []
    for c in lista(r.get("por_comunidad"), "por_comunidad", minimo=17):
        c = objeto(c, "comunidad")
        comunidades.append([texto(c.get("comunidad"), "comunidad"), numero(c.get("gwh"), "gwh"), numero(c.get("renovable_pct"), "renovable_pct"),
                            texto(c.get("primera_tecnologia"), "primera_tecnologia"), numero(c.get("su_porcentaje"), "su_porcentaje")])
    unicos([c[0] for c in comunidades], "comunidades")
    exigir(len(comunidades) <= 19, "hay más de 19 comunidades")
    cerca(sum(c[1] for c in comunidades), numero(dc.get("gwh"), "gwh"), 0.01 * dc["gwh"], "suma de comunidades")
    return {"periodo": texto(r.get("periodo"), "periodo"), "doce": [d12["gwh"], numero(d12.get("renovable_pct"), "renovable_pct"), t12],
            "mes": [texto(dm.get("mes"), "mes"), numero(dm.get("gwh"), "gwh"), numero(dm.get("renovable_pct"), "renovable_pct"), tm],
            "anos": anos, "periodo_comunidades": texto(r.get("periodo_de_las_comunidades"), "periodo_de_las_comunidades"),
            "espana_comunidades": [dc["gwh"], numero(dc.get("renovable_pct"), "renovable_pct")], "comunidades": comunidades,
            "textos": textos_de(r, [aviso(r.get("como_leer"), "como_leer")], fuentes_de(r.get("fuente")), licencia=r.get("licencia"))}


def opcional(x, nombre):
    """Un número, o None si la clave falta; una clave presente que no es número es un fallo (un nulo no se da por cero)."""
    return None if x is ... else numero(x, nombre)


def validar_precios(rs):
    r = objeto(rs["precios_de_los_alimentos"], "respuesta")
    om, po = objeto(r.get("origen_y_mercas"), "origen_y_mercas"), objeto(r.get("precios_en_origen"), "precios_en_origen")
    productos = []
    for p in lista(om.get("productos"), "productos de Mercas", minimo=20):
        p = objeto(p, "producto")
        v = [opcional(p.get(k, ...), k) for k in ("origen", "mercas", "origen_hace_un_ano", "mercas_hace_un_ano")]
        exigir(v[0] is not None or v[1] is not None, f"«{p.get('producto')}» no trae ni origen ni Mercas")
        productos.append([texto(p.get("producto"), "producto"), texto(p.get("unidad"), "unidad"), *v])
    unicos([p[0] for p in productos], "productos de Mercas")
    lugares = []

    def movimientos(x, nombre):
        out = []
        items = lista(x, nombre, minimo=1)
        exigir(len(items) <= 10, f"«{nombre}» trae más de 10")
        for p in items:
            p = objeto(p, nombre)
            d = texto(p.get("donde_se_mide"), "donde_se_mide")
            if d not in lugares:
                lugares.append(d)
            out.append([texto(p.get("producto"), "producto"), texto(p.get("unidad"), "unidad"), lugares.index(d), numero(p.get("precio"), "precio"),
                        numero(p.get("hace_un_ano"), "hace_un_ano"), numero(p.get("variacion_anual_pct"), "variacion_anual_pct", minimo=-1000)])
        unicos([p[0] for p in out], nombre)
        return out
    suben, bajan = movimientos(po.get("mas_suben_en_un_ano"), "los que más suben"), movimientos(po.get("mas_bajan_en_un_ano"), "los que más bajan")
    exigir(all(p[5] > 0 for p in suben) and all(p[5] < 0 for p in bajan), "los que suben o bajan no tienen el signo esperado")
    return {"semana_mercas": fecha_iso(om.get("semana_que_acaba"), "semana de Mercas"), "mercas": productos,
            "semana_origen": fecha_iso(po.get("semana_que_acaba"), "semana en origen"), "n_origen": entero(po.get("productos_con_precio"), "productos_con_precio"),
            "lugares": lugares, "suben": suben, "bajan": bajan,
            "textos": textos_de(r, [], fuentes_de(*lista(r.get("fuentes"), "fuentes", minimo=1)))}


def validar_consumo(rs):
    r = objeto(rs["consumo_de_alimentos"], "respuesta")
    t = objeto(r.get("total"), "total")

    def fila(x, nombre):
        x = objeto(x, nombre)
        return [numero(x.get("gasto_por_persona_euros"), "gasto"), numero(x.get("compra_por_persona"), "compra"), numero(x.get("precio_medio_euros"), "precio medio")]
    cats = [[texto(c.get("producto"), "producto"), texto(c.get("unidad"), "unidad"), *fila(c, "categoría")] for c in lista(r.get("categorias"), "categorias", minimo=10)]
    unicos([c[0] for c in cats], "categorías")
    coms = [[texto(c.get("comunidad"), "comunidad"), *fila(c, "comunidad")] for c in lista(r.get("por_comunidad"), "por_comunidad", minimo=17)]
    exigir(len(coms) <= 19, "hay más de 19 comunidades")
    unicos([c[0] for c in coms], "comunidades")
    return {"periodo": texto(r.get("periodo"), "periodo"), "mes_hasta": texto(r.get("mes_hasta"), "mes_hasta"),
            "total": [texto(t.get("producto"), "producto"), texto(t.get("unidad"), "unidad"), *fila(t, "total")], "categorias": cats, "comunidades": coms,
            "textos": textos_de(r, [aviso(r.get("como_leer"), "como_leer")], fuentes_de(r.get("fuente")))}


def validar_zonas(rs):
    r = objeto(rs["zonas_tensionadas"], "respuesta")
    n = entero(r.get("municipios_vigentes"), "municipios_vigentes")
    comunidades, codigos = [], []
    for c in lista(r.get("por_comunidad"), "por_comunidad", minimo=1):
        c = objeto(c, "comunidad")
        ms = []
        for m in lista(c.get("municipios"), "municipios"):
            m = objeto(m, "municipio")
            exigir(isinstance(m.get("vigente"), bool), "«vigente» no es booleano")
            exigir(re.fullmatch(r"\d{5}", str(m.get("codigo"))) is not None, "código de municipio no válido")
            fila = [m["codigo"], texto(m.get("nombre"), "nombre"), fecha_iso(m.get("desde"), "desde"), fecha_iso(m["hasta"], "hasta") if m.get("hasta") is not None else None]  # sin hasta: sin fecha de fin
            if m.get("parte") is not None:
                fila.append(texto(m["parte"], "parte"))
            if m["vigente"]:
                ms.append(fila)
        exigir(len(ms) == entero(c.get("municipios_n"), "municipios_n"), f"«{c.get('comunidad')}» trae {len(ms)} municipios vigentes y dice {c.get('municipios_n')}")
        codigos += [m[0] for m in ms]
        comunidades.append([texto(c.get("comunidad"), "comunidad"), ms])
    unicos([c[0] for c in comunidades], "comunidades")
    unicos(codigos, "códigos de municipio")
    exigir(len(codigos) == n, f"hay {len(codigos)} municipios y se dice {n}")
    return {"lista_a": fecha_iso(r.get("lista_a"), "lista_a"), "comunidades": comunidades,
            "textos": textos_de(r, [aviso(r.get("que_es"), "que_es")], fuentes_de(r.get("fuente")))}


def validar_viviendas(rs):
    r = objeto(rs["viviendas_sin_residentes"], "respuesta")
    v = objeto(r.get("vacias"), "vacias")
    total, hab, sin = entero(r.get("viviendas"), "viviendas"), entero(r.get("viviendas_habituales"), "viviendas_habituales"), entero(r.get("sin_residentes"), "sin_residentes")
    exigir(total > 0, "sin viviendas")
    cerca(total - hab, sin, 0, "viviendas sin residentes")
    cerca(round(sin / total * 100, 1), numero(r.get("sin_residentes_pct"), "sin_residentes_pct"), 0.11, "porcentaje sin residentes")
    vac, esp = entero(v.get("viviendas"), "vacías"), entero(v.get("uso_esporadico"), "uso esporádico")
    cerca(round(vac / total * 100, 1), numero(v.get("pct"), "pct de vacías"), 0.11, "porcentaje de vacías")
    exigir(vac + esp <= sin, "las vacías y las de uso esporádico suman más que las sin residentes")
    def provincias(x, nombre, clave, total_esperado):
        out = []
        for p in lista(x, nombre, n=52):
            p = objeto(p, "provincia")
            n, s = entero(p.get("viviendas"), "viviendas"), entero(p.get(clave), clave)
            exigir(0 < n and s <= n, f"viviendas de «{p.get('provincia')}» no cuadran")
            cerca(round(s / n * 100, 1), numero(p.get("pct"), "pct"), 0.11, f"porcentaje de {p.get('provincia')}")
            out.append([texto(p.get("provincia"), "provincia"), n, s])
        unicos([p[0] for p in out], nombre)
        cerca(sum(p[2] for p in out), total_esperado, 20, f"suma de {nombre}")  # el INE redondea cada tabla por separado
        return out
    sin_prov, vac_prov = provincias(r.get("por_provincias"), "provincias sin residentes", "sin_residentes", sin), provincias(v.get("por_provincias"), "provincias de vacías", "vacias", vac)
    h = objeto(r.get("las_habituales_son"), "las_habituales_son")
    return {"fecha": fecha_iso(r.get("fecha"), "fecha"), "total": total, "habituales": hab, "sin_residentes": sin, "vacias": vac, "esporadico": esp,
            "habituales_son": [entero(h.get(k), k) for k in ("en_propiedad", "en_alquiler", "otras_formas")], "provincias_sin": sin_prov, "provincias_vacias": vac_prov,
            "textos": textos_de(r, [], fuentes_de(r.get("fuente"), v.get("fuente")))}


def edades_contiguas(grupos):
    """Los grupos van de menor a mayor edad sin huecos ni solapes y el último queda abierto («90+»)."""
    siguiente = 0
    for i, g in enumerate(grupos):
        m = re.fullmatch(r"(\d+)-(\d+)", g[0])
        if m:
            exigir(int(m[1]) == siguiente and int(m[2]) >= siguiente, f"el grupo de edad «{g[0]}» no sigue al anterior")
            siguiente = int(m[2]) + 1
            continue
        m = re.fullmatch(r"(\d+)\+", g[0])
        exigir(m is not None and int(m[1]) == siguiente and i == len(grupos) - 1, f"el grupo de edad «{g[0]}» no es válido")


def validar_piramide(p):
    p = objeto(p, "pirámide")
    pi = objeto(p.get("piramide"), "piramide")
    exigir(pi.get("columnas") == ["edad", "hombres", "mujeres"], "las columnas de la pirámide no son las esperadas")
    grupos = []
    for g in lista(pi.get("grupos"), "grupos de edad", minimo=10):
        g = lista(g, "grupo de edad", n=3)
        grupos.append([texto(g[0], "edad"), entero(g[1], "hombres"), entero(g[2], "mujeres")])
    unicos([g[0] for g in grupos], "grupos de edad")
    edades_contiguas(grupos)
    cambios = []
    for c in lista(p.get("como_ha_cambiado"), "como_ha_cambiado", minimo=2):
        c = objeto(c, "periodo")
        f = [fecha_trimestre(c.get("fecha")), entero(c.get("poblacion"), "poblacion")] + [numero(c.get(k), k) for k in ("menores_de_15_pct", "de_15_a_64_pct", "de_65_o_mas_pct", "de_80_o_mas_pct")]
        cerca(f[2] + f[3] + f[4], 100, 0.3, "los tres grupos de edad no suman 100")
        cambios.append(f)
    unicos([c[0] for c in cambios], "periodos de como_ha_cambiado")
    fecha = fecha_trimestre(pi.get("fecha"))
    suma = sum(g[1] + g[2] for g in grupos)
    for c in cambios:
        if c[0] == fecha:
            cerca(suma, c[1], 0.005 * c[1], "suma de la pirámide")
    return {"fecha": fecha, "grupos": grupos, "cambios": cambios, "_textos": [fuentes_de(p.get("fuente")), url_ok(p.get("enlace"), "enlace")]}


def validar_nacidos(n):
    n = objeto(n, "nacidos")
    total, fuera = entero(n.get("poblacion_total"), "poblacion_total"), entero(n.get("nacidos_en_el_extranjero"), "nacidos_en_el_extranjero")
    exigir(total > 0 and fuera <= total, "los nacidos fuera no caben en la población")
    cerca(round(fuera / total * 100, 1), float(texto(n.get("parte_de_la_poblacion"), "parte_de_la_poblacion").replace("%", "").replace(",", ".")), 0.11, "parte de la población")
    regiones = [[texto(x.get("region"), "region"), entero(x.get("personas"), "personas")] for x in lista(n.get("por_regiones_del_mundo"), "regiones", minimo=5)]
    paises = [[texto(x.get("pais"), "pais"), entero(x.get("personas"), "personas")] for x in lista(n.get("por_pais_de_nacimiento"), "paises", minimo=10)]
    exigir(len(paises) <= 25, "hay más de 25 países")
    unicos([x[0] for x in regiones], "regiones")
    unicos([x[0] for x in paises], "países")
    cerca(sum(x[1] for x in regiones), fuera, 0, "suma de regiones")
    exigir(sum(x[1] for x in paises) <= fuera, "los países suman más que los nacidos fuera")
    return {"fecha": fecha_trimestre(n.get("fecha")), "total": total, "fuera": fuera, "regiones": regiones, "paises": paises, "_textos": [fuentes_de(n.get("fuente"))]}


def unir_poblacion(partes):
    """Une las dos partes (cada una puede ser de un trimestre distinto)."""
    p, n = dict(partes["piramide_de_poblacion"]), dict(partes["nacidos_en_el_extranjero"])
    pt, nt = p.pop("_textos"), n.pop("_textos")
    return {**p, "nacidos": n, "textos": {"avisos": [], "fuentes": fuentes_de(*(pt[0] + nt[0])), "enlace": pt[1]}}


def validar_poblacion(rs):
    return unir_poblacion({"piramide_de_poblacion": validar_piramide(rs["piramide_de_poblacion"]), "nacidos_en_el_extranjero": validar_nacidos(rs["nacidos_en_el_extranjero"])})


def fecha_trimestre(x):
    texto(x, "fecha")
    exigir(re.fullmatch(r"\d{4}-Q[1-4]", x) is not None, "«fecha» no es un trimestre")
    return x


# --- qué se resume de cada tema (cifra principal primero): (etiqueta, texto, periodo) ---------------------------------------

def _p(e, p):
    return e / p * 100


def resumir_inversion(d):
    per = f"{d['ano']}, hasta {MESES[d['mes'] - 1]}"
    return [("Ministerio de Transportes: ejecutado sobre presupuestado", pct(_p(*reversed(d["ahora"]["t"]))), per),
            ("Todo el Estado: ejecutado sobre presupuestado", pct(_p(*reversed(d["ahora"]["e"]))), per)]


def resumir_embalses(d):
    f, s = fecha_es(d["fecha"]), d["sequia"]
    return [("Agua embalsada en España (% de la capacidad)", pct(d["espana"][3]), f), ("Agua embalsada en España (hm³)", num(d["espana"][1], 0), f),
            ("Territorio en escasez de agua en emergencia", pct(s["emergencia"]), f"a {fecha_es(s['a'])}"), ("Territorio en escasez de agua en alerta", pct(s["alerta"]), f"a {fecha_es(s['a'])}")]


def resumir_electricidad(d):
    return [("Generación renovable (% del total)", pct(d["doce"][1]), d["periodo"]), ("Generación total (GWh)", num(d["doce"][0], 0), d["periodo"]),
            ("Generación renovable en el último mes", pct(d["mes"][2]), d["mes"][0]),
            ("Generación renovable de España en el periodo de las comunidades", pct(d["espana_comunidades"][1]), d["periodo_comunidades"])]


def texto_mov(p):
    return f"{p[0]}, {puntos(p[5])} %"


def resumir_precios(d):
    per = f"semana que acaba el {fecha_es(d['semana_origen'])}"
    return [("Lo que más sube en origen en un año", texto_mov(d["suben"][0]), per), ("Lo que más baja en origen en un año", texto_mov(d["bajan"][0]), per),
            ("Productos con precio en origen", num(d["n_origen"], 0), per)]


def resumir_consumo(d):
    t = d["total"]
    return [("Gasto en alimentación por persona", f"{num(t[2], 2)} €", d["periodo"]), ("Compra por persona (kg o litros)", num(t[3], 2), d["periodo"])]


def lista_es(d):
    return f"lista hasta la resolución del {fecha_es(d['lista_a'])}"


def n_zonas(d):
    return sum(len(c[1]) for c in d["comunidades"])


def resumir_zonas(d):
    per = lista_es(d)
    return [("Municipios en zonas tensionadas", num(n_zonas(d), 0), per)] + [(f"{c[0]}", num(len(c[1]), 0), per) for c in d["comunidades"]]


def resumir_viviendas(d):
    per = f"Censo de {d['fecha'][:4]}"
    return [("Viviendas sin residentes", f"{pct(_p(d['sin_residentes'], d['total']))} ({num(d['sin_residentes'], 0)})", per),
            ("Viviendas vacías", f"{pct(_p(d['vacias'], d['total']))} ({num(d['vacias'], 0)})", per)]


def fila_periodo(d):
    """La fila de «cómo ha cambiado» del periodo de la pirámide (la última si no está)."""
    return next((c for c in d["cambios"] if c[0] == d["fecha"]), d["cambios"][-1])


def resumir_poblacion(d):
    c, n = fila_periodo(d), d["nacidos"]
    per = periodo_es(c[0])
    return [("Población", num(c[1], 0), per), ("Nacidos en el extranjero", f"{pct(_p(n['fuera'], n['total']))} ({num(n['fuera'], 0)})", periodo_es(n["fecha"])),
            ("De 65 años o más", pct(c[4]), per)]


def detalle_zonas(antes, ahora):
    """Frases con los municipios que entran y salen (por código) entre dos datos."""
    a = {m[0]: (m[1], c[0]) for c in antes["comunidades"] for m in c[1]}
    b = {m[0]: (m[1], c[0]) for c in ahora["comunidades"] for m in c[1]}
    entran, salen = sorted(k for k in b if k not in a), sorted(k for k in a if k not in b)

    def nombres(claves, d):
        return ", ".join(f"{d[k][0]} ({d[k][1]})" for k in claves)
    out = []
    if entran:
        out.append(f"Entran {len(entran)}: {nombres(entran, b)}")
    if salen:
        out.append(f"Salen {len(salen)}: {nombres(salen, a)}")
    return out


# --- página -----------------------------------------------------------------------------------------------------------

def tabla(cabeceras, filas, numericas=()):
    """Tabla con <th scope>; numericas: índices de columna alineados a la derecha. Cada celda es texto plano."""
    cl = lambda i: ' class="n"' if i in numericas else ""
    cab = "".join(f'<th scope="col"{cl(i)}>{escape(c)}</th>' for i, c in enumerate(cabeceras))
    cuerpo = "".join("<tr>" + f'<th scope="row">{escape(str(f[0]))}</th>' + "".join(f"<td{cl(i + 1)}>{escape(str(c))}</td>" for i, c in enumerate(f[1:])) + "</tr>" for f in filas)
    return f'<div class="tabla"><table><tr>{cab}</tr>{cuerpo}</table></div>'


def seccion(id_, titulo, html):
    return f'<h2 id="{id_}">{escape(titulo)}</h2>{html}'


def euros_m(x):
    return num(x / 1e6, 0)


def render_inversion(c):
    d = c["ahora"]
    ano, mes = d["ano"], MESES[d["mes"] - 1]

    def pc(par):
        return pct(_p(par[1], par[0]))
    filas = [[n, euros_m(d["ahora"][k][0]), euros_m(d["ahora"][k][1]), pc(d["ahora"][k]), euros_m(d["antes"][k][0]), euros_m(d["antes"][k][1]), pc(d["antes"][k])]
             for k, n in (("t", "Ministerio de Transportes"), ("e", "Todo el Estado"))]
    cab = ["Ámbito", f"Presupuestado {ano}", f"Ejecutado {ano}", f"% ejecutado {ano}", f"Presupuestado {ano - 1}", f"Ejecutado {ano - 1}", f"% ejecutado {ano - 1}"]
    html = seccion("curso", f"{ano}, hasta {mes}, frente a la misma fecha de {ano - 1}",
                   "<p>Millones de euros. El presupuestado es el crédito definitivo y el ejecutado, las obligaciones reconocidas, hasta el mismo mes de cada año.</p>"
                   + tabla(cab, filas, range(1, 7)))
    cer = [[f"{x[0]}{' (provisional)' if x[1] else ''}", euros_m(x[2]), euros_m(x[3]), pct(_p(x[3], x[2])), euros_m(x[4]), euros_m(x[5]), pct(_p(x[5], x[4]))] for x in d["cerrados"]]
    mt = "Ministerio de Transportes (o su equivalente de ese año)"
    html += seccion("cerrados", "Años cerrados", "<p>Millones de euros, año completo. «Provisional» lo marca la fuente. "
                    f"No se compara un año cerrado con {ano}, que va a medias: la ejecución se acumula a lo largo del año.</p>"
                    + tabla(["Año", f"{mt}: presupuestado", f"{mt}: ejecutado", f"{mt}: %", "Todo el Estado: presupuestado", "Todo el Estado: ejecutado", "Todo el Estado: %"], cer, range(1, 7)))
    return html


def render_embalses(c):
    d, b = c["ahora"], c["base"]
    bc = {x[0]: x for x in b["cuencas"]}
    filas = [[x[0], num(x[1], 0), num(x[2], 0), num(x[3], 0), pct(x[4]), pct(bc[x[0]][4]) if x[0] in bc else "no estaba"] for x in d["cuencas"]]
    filas += [[x[0], "ya no está", "", "", "", pct(x[4])] for x in b["cuencas"] if x[0] not in {y[0] for y in d["cuencas"]}]
    s = d["sequia"]
    html = ("<p class=\"aviso\">El agua embalsada es estacional: sube con las lluvias del invierno y baja en verano. La comparación con la base mezcla la estación del año y la tendencia, "
            "así que por sí sola no dice si hay una o la otra.</p>")
    html += seccion("cuencas", f"Por cuenca, a {fecha_es(d['fecha'])}", tabla(["Cuenca", "Embalses", "Agua (hm³)", "Capacidad (hm³)", "Ahora (% de la capacidad)", f"Base (% el {fecha_es(b['fecha'])})"], filas, range(1, 6)))
    html += seccion("sequia", "Sequía y escasez", f"<p>Situación a {escape(fecha_es(s['a']))}, informe de {escape(periodo_es(s['informe']))}: el {escape(pct(s['emergencia']))} del territorio, en unidades con escasez "
                    f"en emergencia, y el {escape(pct(s['alerta']))} en alerta. Es otra fecha que la del agua embalsada. <a href=\"{escape(s['pdf'])}\">Informe del ministerio (PDF)</a>.</p>")
    return html


def render_electricidad(c):
    d = c["ahora"]
    t12 = [[t[0], "sí" if t[1] else "no", num(t[2], 0), pct(t[3])] for t in d["doce"][2]]
    tm = [[t[0], "sí" if t[1] else "no", num(t[2], 0), pct(t[3])] for t in d["mes"][3]]
    cab = ["Tecnología", "Renovable", "GWh", "% del total"]
    html = (seccion("doce", f"Últimos 12 meses ({d['periodo']})", f"<p>Total: {escape(num(d['doce'][0], 0))} GWh, el {escape(pct(d['doce'][1]))} renovable.</p>" + tabla(cab, t12, (2, 3)))
            + seccion("mes", f"Último mes ({d['mes'][0]})", f"<p>Total: {escape(num(d['mes'][1], 0))} GWh, el {escape(pct(d['mes'][2]))} renovable. Solo las {len(tm)} tecnologías con más generación: no suman el total.</p>" + tabla(cab, tm, (2, 3)))
            + seccion("anos", "Por año", tabla(["Año", "GWh", "% renovable", "Primera tecnología", "% de la primera"], [[a[0], num(a[1], 0), pct(a[2]), a[3], pct(a[4])] for a in d["anos"]], (1, 2, 4)))
            + seccion("comunidades", f"Por comunidad ({d['periodo_comunidades']})", "<p>Este reparto lleva otro periodo que los 12 meses de España de arriba. "
                      f"España en este periodo: {escape(num(d['espana_comunidades'][0], 0))} GWh, el {escape(pct(d['espana_comunidades'][1]))} renovable.</p>"
                      + tabla(["Comunidad", "GWh", "% renovable", "Primera tecnología", "% de la primera"], [[x[0], num(x[1], 0), pct(x[2]), x[3], pct(x[4])] for x in d["comunidades"]], (1, 2, 4))))
    return html


def render_precios(c):
    d = c["ahora"]
    falta = "sin dato"

    def v(x):
        return num(x, 2) if x is not None else falta
    filas = [[p[0], p[1], v(p[2]), v(p[3]), v(p[4]), v(p[5])] for p in d["mercas"]]
    html = ("<p class=\"aviso\">El precio en origen es lo que cobra quien produce, sin impuestos, en el punto que indica la columna «Dónde se mide»; el de Mercas es el de los mercados mayoristas, no el de la tienda. "
            "Entre uno y otro hay transporte, manipulación, mermas y márgenes, y estos datos no dicen cuánto es cada cosa.</p>"
            "<p class=\"aviso\">El precio en origen y el de Mercas son de la semana que acaba el "
            f"{escape(fecha_es(d['semana_mercas']))}; la lista de lo que más sube y baja es de la semana que acaba el {escape(fecha_es(d['semana_origen']))}. "
            "Son semanas distintas: no se calculan márgenes. La carne y los huevos solo tienen precio en origen.</p>")
    html += seccion("mercas", f"En origen y en Mercas, semana que acaba el {fecha_es(d['semana_mercas'])}", tabla(["Producto", "Unidad", "En origen", "En Mercas", "En origen hace un año", "En Mercas hace un año"], filas, range(2, 6)))

    def mov(lista_):
        return tabla(["Producto", "Unidad", "Dónde se mide", "Precio", "Hace un año", "Variación anual"],
                     [[p[0], p[1], d["lugares"][p[2]], num(p[3], 2), num(p[4], 2), f"{puntos(p[5])} %"] for p in lista_], (3, 4, 5))
    sem = f"semana que acaba el {fecha_es(d['semana_origen'])}"
    html += seccion("suben", f"Lo que más sube en origen en un año ({sem})", f"<p>De {num(d['n_origen'], 0)} productos con precio.</p>" + mov(d["suben"]))
    html += seccion("bajan", f"Lo que más baja en origen en un año ({sem})", mov(d["bajan"]))
    return html


def render_consumo(c):
    d, b = c["ahora"], c["base"]
    bcat, bcom = {x[0]: x for x in b["categorias"]}, {x[0]: x for x in b["comunidades"]}
    t = d["total"]
    html = (f"<p>Doce meses, de {escape(d['periodo'])}. Total de {escape(t[0].lower())}: {escape(num(t[2], 2))} € por persona y {escape(num(t[3], 2))} {escape(t[1])} por persona, a {escape(num(t[4], 2))} € de media por kilo o litro.</p>")
    cats = [[x[0], num(x[2], 2), num(bcat[x[0]][2], 2) if x[0] in bcat else "no estaba", num(x[3], 2), x[1], num(x[4], 2)] for x in d["categorias"]]
    cats += [[x[0], "ya no está", num(x[2], 2), "", "", ""] for x in b["categorias"] if x[0] not in {y[0] for y in d["categorias"]}]
    coms = [[x[0], num(x[1], 2), num(bcom[x[0]][1], 2) if x[0] in bcom else "no estaba", num(x[2], 2), num(x[3], 2)] for x in d["comunidades"]]
    coms += [[x[0], "ya no está", num(x[1], 2), "", ""] for x in b["comunidades"] if x[0] not in {y[0] for y in d["comunidades"]}]
    html += seccion("categorias", "Por categoría", tabla(["Categoría", "Gasto por persona (€)", f"Gasto en la base ({b['periodo']})", "Compra por persona", "Unidad", "Precio medio (€)"], cats, (1, 2, 3, 5)))
    html += seccion("comunidades", "Por comunidad", tabla(["Comunidad", "Gasto por persona (€)", f"Gasto en la base ({b['periodo']})", "Compra por persona (kg o litros)", "Precio medio (€)"], coms, (1, 2, 3, 4)))
    return html


def render_zonas(c):
    d, b = c["ahora"], c["base"]
    html = f"<p>Municipios de la lista del Ministerio de Vivienda hasta la resolución del {escape(fecha_es(d['lista_a']))}.</p>"
    bn = {x[0]: len(x[1]) for x in b["comunidades"]}
    rec = [[x[0], num(len(x[1]), 0), num(bn[x[0]], 0) if x[0] in bn else "no estaba"] for x in d["comunidades"]]
    rec += [[x[0], "ya no está", num(len(x[1]), 0)] for x in b["comunidades"] if x[0] not in {y[0] for y in d["comunidades"]}]
    html += seccion("recuento", "Recuento por comunidad", tabla(["Comunidad", "Municipios ahora", f"Municipios en la base ({lista_es(b)})"], rec + [["Total", num(n_zonas(d), 0), num(n_zonas(b), 0)]], (1, 2)))
    cambios = f"<p>Frente a la base ({escape(lista_es(b))}): " + escape("; ".join(detalle_zonas(b, d)) or "sin cambios") + ".</p>"
    if c.get("anterior") is not None and c["anterior"] is not b:
        cambios += f"<p>Frente a la copia anterior ({escape(lista_es(c['anterior']))}): " + escape("; ".join(detalle_zonas(c["anterior"], d)) or "sin cambios") + ".</p>"
    html += seccion("cambios", "Entran y salen", cambios)
    det = "".join(f"<h3>{escape(x[0])}</h3>" + tabla(["Municipio", "Código", "Desde", "Hasta", "Parte"],
                  [[m[1], m[0], fecha_es(m[2]), fecha_es(m[3]) if m[3] else "sin fecha de fin", m[4] if len(m) > 4 else ""] for m in x[1]]) for x in d["comunidades"])
    html += seccion("lista", "Lista completa de municipios", f"<details><summary>Ver los {num(n_zonas(d), 0)} municipios</summary>{det}</details>")
    return html


def render_viviendas(c):
    d = c["ahora"]
    t, sin, vac, esp = d["total"], d["sin_residentes"], d["vacias"], d["esporadico"]
    cab = ["Cifra", "Viviendas", f"% sobre el total de viviendas ({num(t, 0)})"]
    html = (f"<p>Censo de Población y Viviendas de {escape(d['fecha'][:4])}, a 1 de enero. De {escape(num(t, 0))} viviendas, {escape(num(d['habituales'], 0))} son la residencia habitual de alguien "
            f"({escape(num(d['habituales_son'][0], 0))} en propiedad, {escape(num(d['habituales_son'][1], 0))} en alquiler y {escape(num(d['habituales_son'][2], 0))} en otras formas).</p>"
            "<p class=\"aviso\"><strong>«Sin residentes» no es «vacía».</strong> Sin residentes es la vivienda que no es la habitual de nadie. Vacía es, para el INE, la que no tiene contrato de luz o tiene un consumo tan bajo "
            "que se considera que no vive nadie en ella; de uso esporádico es la que se usa solo unos días al año.</p>"
            + tabla(cab, [["Sin residentes", num(sin, 0), pct(_p(sin, t))], ["Vacías", num(vac, 0), pct(_p(vac, t))], ["De uso esporádico", num(esp, 0), pct(_p(esp, t))]], (1, 2))
            + f"<p>Las sin residentes ({escape(num(sin, 0))}) y las vacías más las de uso esporádico ({escape(num(vac + esp, 0))}) salen de dos tablas distintas del INE. "
              f"La diferencia ({escape(num(sin - vac - esp, 0))}) no se explica con los datos que recibimos.</p>")
    for id_, titulo, k in (("sin", "Sin residentes por provincia", "provincias_sin"), ("vacias", "Vacías por provincia", "provincias_vacias")):
        html += seccion(id_, titulo, "<p>El INE publica las provincias en otra tabla que el total de España: sus cifras pueden diferir en unas pocas viviendas.</p>"
                        + tabla(["Provincia", "Viviendas", "Viviendas " + ("sin residentes" if k == "provincias_sin" else "vacías"), "% sobre las viviendas de la provincia"],
                                [[p[0], num(p[1], 0), num(p[2], 0), pct(_p(p[2], p[1]))] for p in d[k]], (1, 2, 3)))
    return html


def svg_piramide(d):
    grupos = d["grupos"]
    tope = max(max(g[1], g[2]) for g in grupos)
    paso = 1_000_000
    maximo = math.ceil(tope / 500_000) * 500_000
    cx, medio, escala, alto, y0 = 340, 22, 270 / maximo, 15, 36
    h = y0 + len(grupos) * (alto + 3) + 34
    mayor = max(grupos, key=lambda g: g[1] + g[2])
    titulo = f"Pirámide de población de España, {periodo_es(d['fecha'])}"
    desc = (f"Hombres a la izquierda y mujeres a la derecha, por grupos de edad de cinco años. El grupo más numeroso es el de {mayor[0]} años, "
            f"con {num(mayor[1], 0)} hombres y {num(mayor[2], 0)} mujeres. Los datos exactos están en la tabla de debajo.")
    s = [f'<svg viewBox="0 0 680 {h}" role="img" aria-labelledby="piramide-t piramide-d" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif" font-size="12">',
         f'<title id="piramide-t">{escape(titulo)}</title><desc id="piramide-d">{escape(desc)}</desc>',
         f'<text x="{cx - medio - 4}" y="16" text-anchor="end" fill="#222" font-weight="bold">Hombres</text><rect x="{cx - medio - 90}" y="6" width="10" height="10" fill="{AZUL}"/>',
         f'<text x="{cx + medio + 4}" y="16" fill="#222" font-weight="bold">Mujeres</text><rect x="{cx + medio + 80}" y="6" width="10" height="10" fill="{NARANJA}"/>']
    fin = y0 + len(grupos) * (alto + 3)
    for v in range(0, maximo + 1, paso):  # recesivo: rejilla cada millón
        for lado in (-1, 1):
            x = cx + lado * (medio + v * escala)
            s.append(f'<line x1="{x:.1f}" y1="{y0 - 4}" x2="{x:.1f}" y2="{fin}" stroke="#ddd" stroke-width="1"/>'
                     f'<text x="{x:.1f}" y="{fin + 14}" text-anchor="middle" fill="#555">{v // 1_000_000 if v else 0} M</text>')
    for i, (edad, hom, muj) in enumerate(grupos):  # de abajo (0-4) a arriba (90+)
        y = fin - (i + 1) * (alto + 3) + 3
        s.append(f'<text x="{cx}" y="{y + alto - 3}" text-anchor="middle" fill="#222">{escape(edad)}</text>'
                 f'<rect x="{cx - medio - hom * escala:.1f}" y="{y}" width="{hom * escala:.1f}" height="{alto}" rx="2" fill="{AZUL}"/>'
                 f'<rect x="{cx + medio}" y="{y}" width="{muj * escala:.1f}" height="{alto}" rx="2" fill="{NARANJA}"/>')
    s.append("</svg>")
    return "".join(s)


def render_poblacion(c):
    d = c["ahora"]
    n = d["nacidos"]
    per, pn = periodo_es(d["fecha"]), periodo_es(n["fecha"])
    html = seccion("piramide", f"Pirámide de población, {per}", svg_piramide(d)
                   + tabla(["Edad", "Hombres", "Mujeres"], [[g[0], num(g[1], 0), num(g[2], 0)] for g in d["grupos"]], (1, 2)))
    html += seccion("cambio", "Cómo ha cambiado", tabla(["Periodo", "Población", "Menores de 15 años (%)", "De 15 a 64 (%)", "De 65 o más (%)", "De 80 o más (%)"],
                    [[periodo_es(x[0]), num(x[1], 0), pct(x[2]), pct(x[3]), pct(x[4]), pct(x[5])] for x in d["cambios"]], range(1, 6)))
    html += seccion("nacidos", f"Nacidos en el extranjero, {pn}", f"<p>{escape(num(n['fuera'], 0))} personas, el {escape(pct(_p(n['fuera'], n['total'])))} de los {escape(num(n['total'], 0))} habitantes ({escape(pn)}). "
                    "Cuenta el país de nacimiento, no la nacionalidad: quien nació fuera y hoy es español también cuenta.</p>"
                    + "<h3>Por región del mundo</h3>" + tabla(["Región de nacimiento", "Personas"], [[r[0], num(r[1], 0)] for r in n["regiones"]], (1,))
                    + f"<h3>Por país de nacimiento</h3><p>Los {len(n['paises'])} países con más personas.</p>" + tabla(["País de nacimiento", "Personas"], [[r[0], num(r[1], 0)] for r in n["paises"]], (1,)))
    return html


TEMAS = [
    {"tema": "inversion", "slug": "inversion", "titulo": "Ejecución de la inversión del Estado", "llamadas": ["ejecucion_de_la_inversion"], "validar": validar_inversion,
     "mide": "Inversiones reales del Estado (capítulo 6 del presupuesto): cuánto se presupuestó y cuánto se llegó a ejecutar, en el Ministerio de Transportes y en todo el Estado.",
     "resumir": resumir_inversion, "render": render_inversion, "cifras_feed": 2},
    {"tema": "embalses", "slug": "embalses", "titulo": "Embalses", "llamadas": ["embalses"], "validar": validar_embalses,
     "mide": "Agua embalsada en España y por cuenca, y la situación de sequía y escasez del ministerio.", "resumir": resumir_embalses, "render": render_embalses},
    {"tema": "electricidad", "slug": "electricidad", "titulo": "Generación eléctrica", "llamadas": ["generacion_electrica"], "validar": validar_electricidad,
     "mide": "Electricidad generada en España por tecnología, por año y por comunidad.", "resumir": resumir_electricidad, "render": render_electricidad,
     "cita": lambda d, recogido: f" Último mes del dato: {d['mes'][0]}. Recogido el {fecha_es(recogido)} a través de ¿Cómo va España?"},
    {"tema": "alimentos-precios", "slug": "precios-alimentos", "titulo": "Precios de los alimentos", "llamadas": ["precios_de_los_alimentos"], "validar": validar_precios,
     "mide": "Precio de los alimentos en origen y en los mercados mayoristas de Mercas, y lo que más sube y baja en un año.", "resumir": resumir_precios, "render": render_precios},
    {"tema": "alimentos-consumo", "slug": "consumo-alimentos", "titulo": "Consumo de alimentos", "llamadas": ["consumo_de_alimentos"], "validar": validar_consumo,
     "mide": "Gasto y compra de alimentos en los hogares, por persona, por categoría y por comunidad.", "resumir": resumir_consumo, "render": render_consumo},
    {"tema": "zonas", "slug": "zonas-tensionadas", "titulo": "Zonas tensionadas", "llamadas": ["zonas_tensionadas"], "validar": validar_zonas,
     "mide": "Municipios declarados zona de mercado residencial tensionado, por comunidad.", "resumir": resumir_zonas, "render": render_zonas, "detalle": detalle_zonas},
    {"tema": "viviendas", "slug": "viviendas-sin-residentes", "titulo": "Viviendas sin residentes", "llamadas": ["viviendas_sin_residentes"], "validar": validar_viviendas,
     "mide": "Viviendas que no son la residencia habitual de nadie (Censo de 2021), por provincia.", "resumir": resumir_viviendas, "render": render_viviendas},
    {"tema": "poblacion", "slug": "poblacion", "titulo": "Población", "llamadas": ["piramide_de_poblacion", "nacidos_en_el_extranjero"], "validar": validar_poblacion,
     "partes": {"piramide_de_poblacion": validar_piramide, "nacidos_en_el_extranjero": validar_nacidos}, "unir": unir_poblacion,
     "mide": "Población por edad y sexo, cómo ha cambiado y cuántos nacieron en el extranjero.", "resumir": resumir_poblacion, "render": render_poblacion},
]
POR_TEMA = {t["tema"]: t for t in TEMAS}


# --- datos guardados --------------------------------------------------------------------------------------------------

def ruta_base(root, tema):
    return root / "data" / "legislatura" / "fondo-base" / f"{tema}.json"


def completar(datos, base):
    """Una copia sin «textos» usa los de la base."""
    if "textos" not in datos and base:
        return {**datos, "textos": base["textos"]}
    return datos


def cargar(root, tema):
    """(base, copias): base = {recogido, datos} o {}; copias = [(fecha, datos completos)] por orden."""
    base = leer(ruta_base(root, tema))
    bd = base.get("datos")
    copias = [(p.stem, completar(leer(p), bd)) for p in sorted((root / "data" / "fondo" / tema).glob("????-??-??.json"))]
    return base, copias


def guardar_dato(root, tema, datos, hoy):
    """Fija la base si no hay; si no, copia solo si el contenido cambia. Devuelve 'base', 'copia' o None."""
    base, copias = cargar(root, tema)
    if not base:
        guardar(ruta_base(root, tema), {"recogido": hoy.isoformat(), "datos": datos}, compacto=True)
        return "base"
    if datos == (copias[-1][1] if copias else base["datos"]):
        return None
    sin = {k: v for k, v in datos.items() if k != "textos"} if datos["textos"] == base["datos"]["textos"] else datos
    guardar(root / "data" / "fondo" / tema / f"{hoy.isoformat()}.json", sin, compacto=True)
    return "copia"


def toca(estado_tema, hoy, hay_datos):
    """Se pide si no hay datos, si la última recogida falló (un reintento al día como mucho) o no consta, o si han pasado 7 días o más desde la última correcta."""
    e = estado_tema or {}
    if e.get("n_fallos") and e.get("ultima_ejecucion") == hoy.isoformat():
        return False  # si falla siempre, como mucho un reintento al día
    if not hay_datos or e.get("n_fallos") or not e.get("ultima_sin_fallos"):
        return True
    return (hoy - datetime.date.fromisoformat(e["ultima_sin_fallos"])).days >= DIAS


def pedir(root, t, hoy):
    """Datos validados de un tema. Si tiene partes (varias llamadas), la que ya salió bien se guarda en pendiente.json hasta que salgan todas,
    para no repetirla en el reintento."""
    if not t.get("partes"):
        return t["validar"]({c: call_tool("datos_a_fondo", {"tema": c}) for c in t["llamadas"]})
    ruta = root / "data" / "fondo" / t["tema"] / "pendiente.json"
    try:
        previo = leer(ruta).get("partes", {})
        limite = (hoy - datetime.timedelta(days=DIAS)).isoformat()
        hechas = {c: p for c, p in previo.items() if c in t["partes"] and isinstance(p, dict) and str(p.get("dia", "")) >= limite and "datos" in p}
    except (ValueError, AttributeError, OSError):  # ilegible o con otro formato: como vacío
        hechas = {}
    try:
        for c, validar in t["partes"].items():
            if c not in hechas:
                hechas[c] = {"dia": hoy.isoformat(), "datos": validar(call_tool("datos_a_fondo", {"tema": c}))}  # cada parte conserva el día en que se validó
    except Exception:
        if hechas:
            guardar(ruta, {"partes": hechas}, compacto=True)
        elif ruta.exists():
            ruta.unlink()
        raise
    if ruta.exists():
        ruta.unlink()
    return t["unir"]({c: p["datos"] for c, p in hechas.items()})


def recoger(root, hoy, fallos):
    """Pide los temas que tocan. fallos = {tema: {clave: motivo}} solo de los intentados. Devuelve {tema: 'base'|'copia'|None}."""
    estado = leer(root / "data" / "estado.json").get("scripts", {}).get("afondo", {})
    out = {}
    for t in TEMAS:
        if not toca(estado.get(t["tema"]), hoy, bool(leer(ruta_base(root, t["tema"])))):
            continue
        fallos[t["tema"]] = {}
        try:
            datos = pedir(root, t, hoy)
            out[t["tema"]] = guardar_dato(root, t["tema"], datos, hoy)
        except Exception as e:  # un tema caído no afecta a los demás ni pone el job en rojo
            fallos[t["tema"]]["datos_a_fondo"] = motivo(e)
            print("fallo afondo", t["tema"], fallos[t["tema"]]["datos_a_fondo"])
    return out


def novedades(root, tema):
    """[(fecha, antes, ahora, frases)] de las copias con dato nuevo: la cifra principal o los municipios cambian. antes: copia anterior o base."""
    t = POR_TEMA[tema]
    base, copias = cargar(root, tema)
    if not base:
        return []
    previo, out = base["datos"], []
    for fecha, d in copias:
        ra, rb = t["resumir"](previo), t["resumir"](d)
        frases = [f"{b[0]}: {a[1]} ({a[2]}) → {b[1]} ({b[2]})" for a, b in zip(ra[:t.get("cifras_feed", 1)], rb) if a != b]
        frases += t["detalle"](previo, d) if t.get("detalle") else []
        if frases:
            out.append((fecha, previo, d, frases))
        previo = d
    return out


# --- páginas ----------------------------------------------------------------------------------------------------------

def aviso_fallo(e):
    if not (e or {}).get("n_fallos"):
        return ""
    detalle = "; ".join(f"{k}: {v}" for k, v in (e.get("fallos") or {}).items())
    return (f"<p class=\"aviso\">El último intento de recoger este tema ({escape(fecha_es(e['ultima_ejecucion']))}) falló ({escape(detalle)}). "
            "Se muestra la última copia buena y se reintenta en la siguiente ejecución.</p>")


def sin_textos(d):
    return {k: v for k, v in d.items() if k != "textos"}


def comparacion(t, base, ahora, base_fecha):
    """Base frente a ahora con periodo y valor de cada cifra. «Todavía no hay un dato nuevo» solo si no cambia nada de lo guardado."""
    rb = {x[0]: x for x in t["resumir"](base)}
    ra = t["resumir"](ahora)
    filas, nuevo, revisado = [], False, False
    for y in ra:
        x = rb.get(y[0])
        if x is None:
            filas.append([y[0], "no estaba", f"{y[1]} ({y[2]})"])
            nuevo = True
            continue
        extra = ""
        if x[2] != y[2]:
            nuevo = True
        elif x[1] != y[1]:
            revisado, extra = True, " (cifra revisada del mismo periodo)"
        filas.append([y[0], f"{x[1]} ({x[2]})", f"{y[1]} ({y[2]}){extra}"])
    for k, x in rb.items():
        if k not in {y[0] for y in ra}:
            filas.append([k, f"{x[1]} ({x[2]})", "ya no está"])
            nuevo = True
    if sin_textos(base) == sin_textos(ahora):
        aviso = (f"<p>Todavía no hay un dato nuevo: la base, fijada el {escape(fecha_es(base_fecha))} con el primer dato recogido, y el dato actual son iguales.</p>")
    elif nuevo or revisado:
        aviso = (f"<p>La base es el primer dato recogido ({escape(fecha_es(base_fecha))}). No se valora."
                 + (" Donde el periodo es el mismo y la cifra distinta, es una cifra revisada." if revisado else "") + "</p>")
    else:
        aviso = (f"<p>La base es el primer dato recogido ({escape(fecha_es(base_fecha))}). Las cifras de este cuadro son las mismas, pero algo ha cambiado en las tablas de más abajo. No se valora.</p>")
    return seccion("base", "Base frente a ahora", aviso + tabla(["Cifra", "Base", "Ahora"], filas))


def nombre_fuentes(fuentes):
    """Enlaces a las fuentes; si una empieza como la anterior («Ministerio X, …»), se le quita el principio común."""
    out, previo = [], ""
    for n, u in fuentes:
        comun = ""
        if previo:
            k = len(os.path.commonprefix([previo, n]))
            comun = n[:k][:n[:k].rfind(", ") + 2] if ", " in n[:k] else ""
        out.append(f'<a href="{escape(u)}">{escape(n[len(comun):] if len(comun) >= 10 and n[len(comun):] else n)}</a>')
        previo = n
    return ", ".join(out)


def render_tema(t, root, estado):
    base, copias = cargar(root, t["tema"])
    e = estado.get(t["tema"])
    if not base:
        cuerpo = f"<h1>{escape(t['titulo'])}</h1><p>Todavía no hay datos.</p>" + aviso_fallo(e)
        return PAGE.format(titulo=escape(t["titulo"]), body=cuerpo, pie=escape(LICENCIA))
    ahora = copias[-1][1] if copias else base["datos"]
    ahora_fecha = copias[-1][0] if copias else base["recogido"]
    anterior = (copias[-2][1] if len(copias) > 1 else base["datos"]) if copias else None
    c = {"base": base["datos"], "ahora": ahora, "anterior": anterior}
    recogido = (e or {}).get("ultima_sin_fallos") or ahora_fecha
    tx = ahora["textos"]
    avisos = "".join(f"<p class=\"aviso\">{escape(a)}</p>" for a in tx["avisos"])
    lic = tx.get("licencia")
    pie = (f"Fuente: {nombre_fuentes(tx['fuentes'])}. <a href=\"{escape(tx['enlace'])}\">Más en ¿Cómo va España?</a>. " + (escape(lic) if lic else escape(LICENCIA))
           + (escape(t["cita"](ahora, recogido)) if t.get("cita") else ""))
    cifra = t["resumir"](ahora)[0]
    cuerpo = (f"<h1>{escape(t['titulo'])}</h1><p>{escape(t['mide'])}</p>"
              f"<p>Dato más reciente: {escape(cifra[0])}, {escape(cifra[1])} ({escape(cifra[2])}). "
              f"Recogido por última vez el {escape(fecha_es(recogido))}; se pide cada semana.</p>"
              + aviso_fallo(e) + avisos + comparacion(t, base["datos"], ahora, base["recogido"]) + t["render"](c))
    return PAGE.format(titulo=escape(t["titulo"]), body=cuerpo, pie=pie)


def render_indice(root, estado):
    filas = ""
    for t in TEMAS:
        base, copias = cargar(root, t["tema"])
        if base:
            x = t["resumir"](copias[-1][1] if copias else base["datos"])[0]
            cifra = f"{x[0]}: {x[1]} ({x[2]})"
        else:
            cifra = "todavía no hay datos"
        filas += (f"<tr><th scope=\"row\"><a href=\"{escape(t['slug'])}.html\">{escape(t['titulo'])}</a></th><td>{escape(t['mide'])}</td><td>{escape(cifra)}</td></tr>")
    cuerpo = ("<h1>A fondo</h1><p>Ocho temas del MCP de ¿Cómo va España? con más detalle que el informe de la legislatura. Se piden cada semana; cada página dice de cuándo es "
              "el dato, lo compara con el primero recogido y no valora ni explica causas. Los datos de generación eléctrica son de Red Eléctrica y no llevan la licencia CC BY 4.0, sino sus condiciones, que se citan en su página.</p>"
              f'<div class="tabla"><table><tr><th scope="col">Tema</th><th scope="col">Qué mide</th><th scope="col">Cifra principal</th></tr>{filas}</table></div>')
    return PAGE.format(titulo="A fondo", body=cuerpo, pie=escape(LICENCIA))


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    fallos = {}
    hechos = recoger(root, hoy, fallos)
    if fallos:  # solo los temas intentados: anotar los demás como correctos hoy sería falso
        anotar(root, "afondo", fallos, hoy)
    estado = leer(root / "data" / "estado.json").get("scripts", {}).get("afondo", {})
    site = root / "site" / "fondo"
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(render_indice(root, estado), encoding="utf-8")
    for t in TEMAS:
        (site / f"{t['slug']}.html").write_text(render_tema(t, root, estado), encoding="utf-8")
    n = sum(len(f) for f in fallos.values())
    print(f"ok {hoy}: {len(fallos)} temas pedidos ({', '.join(f'{k}: {v}' for k, v in hechos.items() if v) or 'sin cambios'}), fallos: {n or 'ninguno'}")
    return {k: m for f in fallos.values() for k, m in f.items()}


if __name__ == "__main__":
    main()
