#!/usr/bin/env python3
"""Prueba de contrato semanal del MCP de comovaespana.es. No guarda nada ni publica nada.

Llama al menos una vez a cada herramienta y recurso que usan los scripts (una entrada de CONTRATO por forma de uso distinta) y
comprueba las claves y los tipos que el código lee de verdad. Antes de llamar, compara con `tools/list`: una herramienta que
ya no existe, un argumento nuestro que ya no está o un argumento obligatorio nuevo que no enviamos es un fallo de contrato.

Resultado por entrada: «bien», «roto» (dice la clave o el tipo y qué script la usa), «sin respuesta» (red, timeout o 5xx tras
2 reintentos) o «no comprobable» (datos vacíos o sin observaciones: no es un fallo). Salida: 1 si hay algún «roto» o si no
responde nada; 0 si solo hay «sin respuesta» (con aviso).

Rutas de comprobación: "a.b[].c:tipo" con tipo str, num, int, bool, list, dict o any; un «?» al final del tipo admite ausente o null;
"[]" recorre los 50 primeros elementos de una lista (vacía: esa ruta no es comprobable).
"""
import json
import os
import re
import sys
import time
import urllib.error
from contextlib import contextmanager

import afondo
import bolsillo
import cunadeitor
import legislatura
import desgloses
import elecciones
import oficial
import contratos
import europeo
import luz
import presidentes
import presupuestos

REINTENTOS = 2
REINTENTABLES = (408, 429)  # como un 5xx: el servidor no ha podido atender, no es que el contrato esté roto
ESPERA = 3  # segundos entre reintentos
MAX_ELEMENTOS = 50
NO_COMPROBABLE = re.compile(r"Sin observaciones|no tiene datos|No hay BOE del|empieza el \d{4}")
BASE_DIA = "2026-11-29"  # como legislatura.BASE_DIA, sin importarla
XV_DESDE, XV_HASTA = "2023-11-17", "2026-11-28"
DIA_CON_BOE = "2026-12-01"  # un día pasado con BOE, para que la lista no salga vacía
BALANCE = {"presidente": "Sánchez", "desde_gobierno": "2023"}
CIFRA = {"cita": "la tasa de paro baja del 10 %", "dato": "tasa de paro", "valor": 10, "unidad": "%", "tipo": "nivel", "matiz": "menos_de"}


class Roto(Exception):
    pass


class SinRespuesta(Exception):
    pass


class NoComprobable(Exception):
    pass


# --- rutas ------------------------------------------------------------------------------------------------------------

TIPOS = {"str": lambda x: isinstance(x, str), "num": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
         "int": lambda x: isinstance(x, int) and not isinstance(x, bool), "bool": lambda x: isinstance(x, bool),
         "list": lambda x: isinstance(x, list), "dict": lambda x: isinstance(x, dict), "any": lambda x: True}
NOMBRE_TIPO = {"str": "texto", "num": "número", "int": "entero", "bool": "booleano", "list": "lista", "dict": "objeto", "any": "cualquiera"}


def tipo_de(x):
    return {"NoneType": "null", "str": "texto", "int": "número", "float": "número", "bool": "booleano", "list": "lista", "dict": "objeto"}.get(type(x).__name__, type(x).__name__)


def comprobar_ruta(r, spec):
    """'ok' o 'vacia' (una lista vacía en la ruta: no hay nada que comprobar); lanza Roto con la clave o el tipo."""
    ruta, _, tipo = spec.partition(":")
    tipo = tipo or "any"
    if ruta.endswith(("?", "!")):  # «a.b?» = opcional y «a.b!» = obligatoria aunque sea null, de cualquier tipo
        ruta, tipo = ruta[:-1], tipo + ruta[-1]
    presente = tipo.endswith("!")  # «a:any!»: la clave debe estar, aunque valga null
    opcional = tipo.endswith("?")
    tipo = tipo.rstrip("?!")
    nodos, vacia, camino = [r], False, ""
    partes = ruta.split(".")
    for i, parte in enumerate(partes):
        itera = parte.endswith("[]")
        nombre = parte[:-2] if itera else parte
        camino = f"{camino}.{nombre}".lstrip(".")
        ultimo = i == len(partes) - 1
        siguientes = []
        for n in nodos:
            if not isinstance(n, dict):
                raise Roto(f"«{camino}»: se esperaba un objeto y llegó {tipo_de(n)}")
            if nombre not in n or (n[nombre] is None and not (ultimo and presente)):
                if opcional and (not ultimo or not itera):  # «a[].b.c?»: si falta la lista o el objeto intermedio, no hay nada que exigir
                    continue
                raise Roto(f"falta la clave «{camino}»" if nombre not in n else f"«{camino}» es null")
            v = n[nombre]
            if itera:
                if not isinstance(v, list):
                    raise Roto(f"«{camino}» ya no es una lista (es {tipo_de(v)})")
                siguientes.extend(v[:MAX_ELEMENTOS])
            else:
                siguientes.append(v)
        if itera:
            camino += "[]"
        if itera and not siguientes and not vacia:
            vacia = True
        nodos = siguientes
        if not nodos:
            break
    for v in nodos:
        if not presente and not TIPOS[tipo](v):
            raise Roto(f"«{camino}» debería ser {NOMBRE_TIPO[tipo]} y es {tipo_de(v)}")
    return "vacia" if vacia and not nodos else "ok"


def comprobar_rutas(r, specs):
    """Todas las rutas; si todas salen vacías, no es comprobable."""
    estados = [comprobar_ruta(r, s) for s in specs]
    if estados and all(e == "vacia" for e in estados):
        raise NoComprobable("lista vacía: no hay nada que comprobar")


@contextmanager
def respuesta_simulada(modulo, r):
    """Hace que modulo.call_tool devuelva r, para pasar la respuesta real por la función del script que la valida."""
    original = modulo.call_tool
    modulo.call_tool = lambda *a, **k: r
    try:
        yield
    finally:
        modulo.call_tool = original


def con_funcion(modulo, f, *args):
    """Comprobación que pasa la respuesta por una función pura o que pide con call_tool (el contrato real)."""
    def comprobar(r):
        with respuesta_simulada(modulo, r):
            f(*args)
    return comprobar


def afondo_tema(tema, llamada):
    def comprobar(r):
        t = afondo.POR_TEMA[tema]
        (t.get("partes", {}).get(llamada) or (lambda x: t["validar"]({llamada: x})))(r)
    return comprobar


def en_cualquier_sitio(clave):
    """consultar_territorio: legislatura recorre la respuesta buscando «indicador» o «id» de texto."""
    def comprobar(r):
        def hay(x):
            if isinstance(x, dict):
                return any(k in ("indicador", "id") and isinstance(v, str) for k, v in x.items()) or any(hay(v) for v in x.values())
            return isinstance(x, list) and any(hay(v) for v in x)
        if not hay(r):
            raise Roto(f"no queda ninguna clave «{clave}» de texto en la respuesta")
    return comprobar


def es_objeto(r):
    if not isinstance(r, dict):
        raise Roto(f"la respuesta debería ser un objeto y es {tipo_de(r)}")


def formas(*specs):
    return lambda r: comprobar_rutas(r, specs)


def ambas(*comprobaciones):
    def comprobar(r):
        for c in comprobaciones:
            c(r)
    return comprobar


def con_dato(r):
    """comprobar_cifras: cada cifra trae el dato con su texto en «nuestro_dato» o en «dato_actual» (titulares.resumen_cifra, verificar.fila)."""
    for i, c in enumerate(r.get("cifras") or []):
        d = c.get("nuestro_dato") or c.get("dato_actual")
        if not isinstance(d, dict) or not isinstance(d.get("texto"), str):
            raise Roto(f"falta «cifras[{i}].nuestro_dato.texto» (ni «dato_actual.texto»)")


# --- tabla ------------------------------------------------------------------------------------------------------------

def E(script, herramienta, args, comprobar, id=None, recurso=None):
    return {"script": script, "herramienta": herramienta, "recurso": recurso, "args": args, "comprobar": comprobar, "id": id}


def _areas(ctx):
    areas = ctx["balance"].get("areas")
    if not isinstance(areas, list) or not areas:
        raise NoComprobable("sin áreas de balance")
    a = areas[0]
    return {**BALANCE, "area": a.get("area") or a.get("id") or a.get("nombre") if isinstance(a, dict) else a, "todos": True}


def _estudio(ctx):
    lista = [b for b in ctx["cis"].get("barometros") or [] if b.get("estudio")]
    if not lista:
        raise NoComprobable("sin barómetros")
    return {"estudio": lista[0]["estudio"]}


def _comunidad(ctx):
    return {"indicador": "poblacion", "nivel": "municipios", "dentro_de": "Madrid", "limite": 5}


def _municipio(ctx):
    cs = ctx["municipios"].get("clasificacion") or []
    if not cs:
        raise NoComprobable("sin municipios")
    return {"lugar": cs[0]["codigo_ine"], "tipo": "municipio", "detalle": "todo"}


def _vida(ctx):
    return {"calculo": "lo_que_ha_subido_la_vida", "desde_ano": 2019, "importe": bolsillo.IMPORTE}


CIFRA_IPC = {"cita": "los precios suben un 3 % en un año", "dato": "IPC", "valor": 3, "unidad": "%", "tipo": "variacion", "sentido": "sube", "desde": "hace un año"}
DISPOSICION = ("disposiciones[].seccion:str", "disposiciones[].departamento:str", "disposiciones[].epigrafe:str", "disposiciones[].titulo:str",
               "disposiciones[].identificador:str", "disposiciones[].enlace:str")
BOE = ("fecha:str", "total_disposiciones:int", "disposiciones:list", "por_seccion[].seccion:str", "por_seccion[].disposiciones:int", *DISPOSICION)
RECOGIDA = tuple(f"control_de_calidad.recogida.{k}.{c}" for k, c in (("ultima_descarga_completa", "el:str"), ("ultima_descarga_completa", "al_dia:bool"),
                                                                     ("titulares_recogidos", "el:str"), ("titulares_recogidos", "al_dia:bool")))
LEYES = ("encontradas:int", "leyes:list", "leyes[].titulo:str", "leyes[].fecha:str", "leyes[].enlace:str")

CONTRATO = [
    # cunadeitor.py: render de la portada
    E("cunadeitor", "resumen_de_espana", {}, formas("cifras_principales[].nombre:str", "cifras_principales[].ultimo_dato:str", "cifras_principales[].fuente:str",
                                                    "cifras_principales[].enlace:str", "cifras_principales[].en_un_anio:str?")),
    E("cunadeitor", "ultimos_datos", {}, formas("publicaciones[].fecha:str", "publicaciones[].que_se_publico:str", "publicaciones[].periodo:str",
                                                 "publicaciones[].organismo:str", "publicaciones[].indicadores[].nombre:str", "publicaciones[].indicadores[].ultimo_dato:str")),
    E("cunadeitor", "proximas_publicaciones", {}, formas("publicaciones[].fecha:str", "publicaciones[].que_se_publica:str", "publicaciones[].periodo:str",
                                                          "publicaciones[].organismo:str", "publicaciones[].hora:str?")),
    # desgloses.py
    E("desgloses", "consultar_eurostat", {"conjunto": desgloses.DESGLOSES[0]["conjunto"], "filtros": desgloses.DESGLOSES[0]["filtros"], "paises": ["ES", "EU27_2020"], "ultimos": 24},
      formas("series[].dimensiones:dict", "series[].dimensiones.geo:str", "series[].datos[].periodo:str", "series[].datos[].valor:num?", "ultimo_periodo:str",
             "fuente.organismo:str", "fuente.conjunto:str", "fuente.titulo:str", "fuente.enlace:str")),
    # legislatura.py
    E("legislatura", None, {}, formas("indicadores[].id:str", "indicadores[].nombre:str", "indicadores[].seccion:str", "indicadores[].unidad:str"),
      recurso="comovaespana://indicadores"),
    E("legislatura", "consultar_indicador", {"indicador": "tasa-paro", "publicado_el": DIA_CON_BOE},
      formas("ultimo_dato.periodo:str", "ultimo_dato.valor:num", "ultimo_dato.texto:str", "indicador.decimales:int?")),
    E("legislatura", "consultar_indicador", {"indicador": "tasa-paro", "max_puntos": 2}, formas("mejor_si:str")),
    E("legislatura", "consultar_indicador", {"indicador": "tasa-paro", "desde": "2023", "max_puntos": 60},
      formas("ultimo_dato:dict", "serie.puntos:list", "indicador.nombre:str", "contexto_historico?", "variacion_anual?"), id="indicador"),
    E("legislatura", "balance_presidente", dict(BALANCE), formas("areas:list"), id="balance"),
    E("legislatura", "balance_presidente", _areas, formas("periodo_analizado:dict", "aviso_de_contexto:str", "indicadores[].indicador:str")),
    *[E("legislatura", "comparar_territorios", {"indicador": "tasa-paro", "nivel": nivel, "periodo": "2026-Q3"},
        formas("clasificacion[].nombre:str", "clasificacion[].valor:num", "clasificacion[].puesto:int?", "clasificacion[].texto:str", "orden:str",
               "territorios_con_dato:int"))
      for nivel in ("paises_ue", "comunidades", "provincias")],
    E("legislatura", "consultar_territorio", {"lugar": "Madrid", "tipo": "comunidad"}, en_cualquier_sitio("indicador")),
    E("legislatura", "consultar_territorio", {"lugar": "Madrid", "tipo": "provincia"}, en_cualquier_sitio("indicador")),
    E("legislatura", "buscar_leyes", {"desde": XV_DESDE, "hasta": XV_HASTA, "tipo": "ley", "limite": 3}, formas(*LEYES)),
    E("legislatura", "buscar_leyes", {"desde": BASE_DIA, "limite": 50}, formas(*LEYES)),
    E("legislatura", "iniciativas_legislativas", {"desde": XV_DESDE, "hasta": XV_HASTA, "estado": "aprobada", "limite": 50},
      formas("encontradas:int", "iniciativas[].autor:str")),
    E("legislatura", "buscar_votaciones", {"desde": XV_DESDE, "hasta": XV_HASTA, "tipo": "decretos-leyes", "resultado": "aprobada", "limite": 50},
      formas("encontradas:int", "votaciones[].asunto:str", "votaciones[].fecha:str", "votaciones[].resultado:str", "votaciones[].votos")),
    E("legislatura", "buscar_votaciones", {"desde": BASE_DIA, "limite": 50},
      formas("encontradas:int", "votaciones:list", "votaciones[].asunto:str", "votaciones[].fecha:str", "votaciones[].resultado:str", "votaciones[].votos")),
    E("legislatura", "presupuestos_del_estado", {"ano": 2026, "limite": 1}, formas("situacion:str", "total_texto:str")),
    E("legislatura", "seguimiento_del_gobierno", {}, formas(*legislatura.CLAVES_SEGUIMIENTO)),  # las claves que exige legislatura.seguimiento
    E("legislatura", "barometro_cis", {"ver": "lista"}, formas("barometros[].fecha:str", "barometros[].titulo:str", "barometros[].estudio"), id="cis"),
    E("legislatura", "barometro_cis", _estudio, formas("barometro", "principales_problemas_de_espana")),
    E("legislatura", "congreso_de_los_diputados", {}, formas("reparto[].partido:str", "reparto[].escanos:num", "reparto[].voto_pct:num", "reparto[].cambio_de_escanos:num?",
                                                              "legislatura", "escanos", "mayoria_absoluta", "participacion", "fuente", "estado!", "nota!")),
    E("legislatura", "gobierno", {}, formas("situacion:str", "legislatura:dict", "legislatura.presidente_nombrado!", "presidente!", "vicepresidentes_y_ministros[].nombre:str",
                                            "vicepresidentes_y_ministros[].cargo:str", "vicepresidentes_y_ministros[].partido:str")),
    E("legislatura", "gobierno", {"ver": "comunidades"}, formas(*legislatura.CLAVES_COMUNIDADES), id="comunidades"),  # las claves que exige legislatura.comunidades
    # votaciones.py
    E("votaciones", "congreso_de_los_diputados", {},
      formas("votaciones_del_pleno.legislatura:str", "votaciones_del_pleno.periodo:str", "votaciones_del_pleno.total:int", "votaciones_del_pleno.aprobadas:int",
             "votaciones_del_pleno.rechazadas:int", "votaciones_del_pleno.grupos[].grupo:str", "votaciones_del_pleno.grupos[].nombre:str", "votaciones_del_pleno.grupos[].escanos:num",
             "votaciones_del_pleno.grupos[].votaciones:int", "votaciones_del_pleno.grupos[].si:int", "votaciones_del_pleno.grupos[].no:int",
             "votaciones_del_pleno.grupos[].abstencion:int", "votaciones_del_pleno.grupos[].voto_dividido:int", "votaciones_del_pleno.grupos[].asistencia_pct:num",
             "votaciones_del_pleno.grupos[].del_lado_del_resultado_pct:num?", "votaciones_del_pleno.coincidencia_entre_grupos_pct:dict",
             "votaciones_del_pleno.como_leer_la_coincidencia:str", "votaciones_del_pleno.como_leer_el_voto:str")),
    E("votaciones", "buscar_votaciones", {"desde": XV_DESDE, "hasta": XV_HASTA, "grupo": "PSOE", "voto": "si", "resultado": "rechazada", "limite": 1},
      formas("legislatura:str", "encontradas:int", "votaciones:list", "fuente", "licencia", "datos_oficiales", "como_citar"), id="filtros"),
    E("votaciones", "buscar_votaciones", {"desde": XV_DESDE, "hasta": XV_HASTA, "ajustadas": True, "limite": 1}, formas("legislatura:str", "encontradas:int"), id="ajustadas"),
    E("votaciones", "buscar_votaciones", {"desde": BASE_DIA, "limite": 50},
      formas("legislatura:str", "encontradas:int", "votaciones:list", "votaciones[].id:str", "votaciones[].fecha:str", "votaciones[].resultado:str",
             "votaciones[].diferencia_entre_si_y_no:int", "votaciones[].voto_de_cada_grupo:dict", "votaciones[].votos"), id="xvi"),
    # presupuestos.py (las claves salen de presupuestos.claves, las mismas que exige presupuestos.validar)
    E("presupuestos", "presupuestos_del_estado", {}, formas(*presupuestos.claves(presupuestos.LISTA_POLITICAS))),
    # contratos.py (las claves salen de contratos.CLAVES, las mismas que exige contratos.validar)
    *[E("contratos", "contratos_y_subvenciones", contratos.LLAMADAS[v], formas(*contratos.CLAVES[v]), id=v) for v in contratos.LLAMADAS],
    # presidentes.py (las claves salen de presidentes.CLAVES y CLAVES_DETALLE, las mismas que exigen sus funciones de validación)
    E("presidentes", "comparar_presidentes", {}, formas(*presidentes.CLAVES)),
    E("presidentes", "comparar_presidentes", {"indicador": "tasa-paro"}, formas(*presidentes.CLAVES_DETALLE), id="detalle"),
    # europeo.py (las claves salen de europeo.CLAVES_*, las mismas que exigen sus funciones de validación)
    E("europeo", "parlamento_europeo", europeo.LLAMADA_RESUMEN, formas(*europeo.CLAVES_RESUMEN)),
    E("europeo", "parlamento_europeo", {**europeo.LLAMADA_VOTACIONES, "desde": "2026-11", "hasta": "2026-12"}, formas(*europeo.CLAVES_VOTACIONES), id="votaciones"),
    # elecciones.py (las claves salen de elecciones.CLAVES, las mismas que exige elecciones.validar)
    E("elecciones", "resultados_elecciones", {}, formas(*elecciones.CLAVES_NACIONAL)),
    E("elecciones", "resultados_elecciones", {"lugar": "Madrid", "tipo": "comunidad"}, formas(*elecciones.CLAVES), id="comunidad"),
    E("elecciones", "resultados_elecciones", {"lugar": "Sevilla", "tipo": "provincia"}, formas(*elecciones.CLAVES), id="provincia"),
    E("elecciones", "resultados_elecciones", {"lugar": "41004", "tipo": "municipio"}, formas(*elecciones.CLAVES), id="municipio"),
    # luz.py (las claves salen de luz.claves, las mismas que exige luz.validar)
    *[E("luz", "en_directo", {"tipo": luz.TIPOS[t], "fecha": BASE_DIA}, formas(*luz.claves(t)), id=t) for t in luz.TIPOS],
    E("presupuestos", "presupuestos_del_estado", {"ver": "ministerios"}, formas(*presupuestos.claves(presupuestos.LISTA_MINISTERIOS)), id="ministerios"),
    # informes.py
    E("informes", "informes_de_organismos", {"dias": 120},
      formas("proximos:list", "proximos[].fecha:str", "proximos[].organismo:str", "proximos[].informe:str", "proximos[].fecha_texto:str?", "proximos[].hora:str?",
             "proximos[].fecha_por_confirmar:bool?", "proximos[].enlace_del_organismo:str?", "proximos[].datos_relacionados:list?",
             "ultimos_publicados:list", "ultimos_publicados[].organismo:str", "ultimos_publicados[].informe:str", "ultimos_publicados[].visto:str",
             "ultimos_publicados[].enlace:str", "ultimos_publicados[].datos_relacionados:list?", "como_citar:str")),
    # memoria.py
    E("memoria", "consultar_indicador", {"indicador": "tasa-paro", "publicado_el": DIA_CON_BOE, "desde": "2023", "max_puntos": 60}, formas("serie.puntos:list")),
    E("memoria", "previsiones_economicas", {"anio": 2026},
      formas("aviso:str", "como_citar:str", "por_variable[].variable:str", "por_variable[].que_se_compara:str", "por_variable[].unidad:str",
             "por_variable[].previsiones[].organismo:str", "por_variable[].previsiones[].ediciones[].edicion", "por_variable[].previsiones[].ediciones[].prevision")),
    E("memoria", "encuestas_electorales", {"ver": "acierto", "ciclo": 2023},
      formas("elecciones", "que_se_compara", "empresas[].empresa:str", "empresas[].error_cuatro_grandes_puntos:num", "empresas[].error_medio_puntos:num",
             "empresas[].dias_antes_de_votar:num", "empresas[].acerto_el_ganador:bool", "empresas[].detalle:list", "empresas[].url:str?", "empresas[].medio:str?")),
    # municipios.py
    E("municipios", "comparar_territorios", _comunidad, formas("clasificacion[].valor:num", "clasificacion[].codigo_ine:str", "clasificacion[].nombre:str"), id="municipios"),
    E("municipios", "consultar_territorio", _municipio, formas("lugar.codigo_ine:str", "lugar.enlace:str", "datos[].indicador:str", "datos[].texto:str", "datos[].nombre:str",
                                                                  "datos[].valor:num?", "datos[].periodo:str?", "datos[].en_espana:str?")),
    # oficial.py
    E("oficial", "en_directo", {"tipo": "boe_de_hoy", "fecha": DIA_CON_BOE, "limite": 5}, formas(*BOE)),
    E("oficial", "en_directo", {"tipo": "boe_de_hoy", "fecha": DIA_CON_BOE, "limite": 5, "consulta": "nombramientos"}, formas(*BOE, "encontradas:int")),
    E("oficial", "parametros_oficiales", {}, ambas(con_funcion(oficial, lambda: oficial.normalizar_parametros(oficial.call_tool("parametros_oficiales", {}))),
                                                   formas("grupos[].grupo:str", "grupos[].id:str", "grupos[].parametros[].id:str", "grupos[].parametros[].nombre:str",
                                                          "grupos[].parametros[].valor", "grupos[].parametros[].texto:str", "grupos[].parametros[].unidad:str?",
                                                          "grupos[].parametros[].norma:str?", "grupos[].parametros[].enlace:str?"))),
    # promesas.py
    E("promesas", "buscar_leyes", {"desde": BASE_DIA, "consulta": "vivienda", "limite": 10}, formas("encontradas:int", "leyes:list", "leyes[].titulo:str", "leyes[].fecha:str", "leyes[].enlace:str")),
    # verificar.py
    E("verificar", "consultar_indicador", {"indicador": "tasa-paro", "desde": "2023"}, formas("cambio_en_el_intervalo:dict")),
    E("verificar", "buscar_votaciones", {"desde": XV_DESDE, "hasta": "2023-12-31", "limite": 5},
      formas("votaciones[].id", "votaciones[].fecha:str", "votaciones[].asunto:str", "votaciones[].resultado:str", "votaciones[].voto_de_cada_grupo",
             "votaciones[].documento_oficial", "encontradas:int", "enlace:str")),
    E("verificar", "consultar_ley", {"ley": "Real Decreto-ley 29/2026"}, formas("titulo:str", "estado:str", "modifica!", "materias!", "texto_oficial!", "enlace:str")),
    E("verificar y titulares", "comprobar_cifras", {"fecha_del_texto": "2026-12-09", "cifras": [CIFRA, CIFRA_IPC]},
      ambas(formas("cifras:list", "cifras[].cita:str", "cifras[].veredicto:str", "cifras[].veredicto_texto:str", "cifras[].explicacion:str", "cifras[].enlace:str"), con_dato)),
    # titulares.py
    E("titulares", "medios_de_comunicacion", {}, formas("estudio", "como_citar:str", "fuente")),
    E("titulares", "titulares_de_prensa", {"tema": "actualidad", "limite": 3, "titulares_por_noticia": 2},
      formas("noticias[].noticia:str", "noticias[].tema:str", "noticias[].titulares[].medio:str", "noticias[].titulares[].titular:str",
             "noticias[].titulares[].orientacion:num", "noticias[].titulares[].url:str", "noticias[].titulares[].hora:str?")),
    E("titulares", "titulares_de_prensa", {"consulta": "vivienda", "limite": 1, "titulares_por_noticia": 1},
      formas("noticias[].noticia:str", "noticias[].tema:str", "noticias[].titulares[].medio:str", "noticias[].titulares[].titular:str",
             "noticias[].titulares[].orientacion:num", "noticias[].titulares[].url:str", "noticias[].titulares[].hora:str?")),
    # estado.py
    E("estado", "sobre_los_datos", {}, formas("datos_actualizados:str", *RECOGIDA, "control_de_calidad.recogida.que_es:str", "control_de_calidad.indicadores_que_no_estan_al_dia!",
                                              "control_de_calidad.datos_retenidos_ahora!")),
    # bolsillo.py
    E("bolsillo", "datos_a_fondo", {"tema": "inflacion_por_hogar"}, con_funcion(bolsillo, bolsillo.pedir_hogares)),
    E("bolsillo", "datos_a_fondo", {"tema": "mapa_de_la_inflacion"}, con_funcion(bolsillo, bolsillo.pedir_comunidades)),
    E("bolsillo", "calculadoras", _vida, ambas(con_funcion(bolsillo, bolsillo.pedir_vida, 2019), formas("estado_del_ultimo_ipc:str?", "aviso:str?"))),
    E("bolsillo", "calculadoras", {"calculo": "sueldo_frente_a_precios", "desde_ano": 2019, "sueldo_entonces": 900, "sueldo_ahora": 1184},
      formas("desde:str", "hasta:str", "poder_de_compra:str", "resultado:str", "estado_del_ultimo_ipc:str?", "aviso:str?")),
    E("bolsillo", "calculadoras", {"calculo": "cuota_hipoteca", "importe": bolsillo.HIPOTECA["capital"], "anos": bolsillo.HIPOTECA["anos"], "diferencial": bolsillo.HIPOTECA["diferencial"]},
      formas("cuota_al_mes:str")),
    E("bolsillo", "calculadoras", {"calculo": "anos_de_sueldo_para_un_piso", "metros": bolsillo.PISO_M2}, formas("anos_de_sueldo:num")),
    # afondo.py: una entrada por llamada de cada tema
    *[E("afondo", "datos_a_fondo", {"tema": llamada}, afondo_tema(t["tema"], llamada)) for t in afondo.TEMAS for llamada in t["llamadas"]],
]


# --- ejecución --------------------------------------------------------------------------------------------------------

def pedir(rpc, metodo, params, contador, esperar=time.sleep):
    """Mensaje JSON-RPC. Sin respuesta tras REINTENTOS (red, timeout o 5xx); un 4xx o un JSON inválido es «roto»."""
    fallo = None
    for i in range(REINTENTOS + 1):
        if i:
            esperar(ESPERA)
        contador[0] += 1
        try:
            return rpc(metodo, params)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code not in REINTENTABLES:
                raise Roto(f"HTTP {e.code} en {metodo}")
            fallo = f"HTTP {e.code}"
        except (OSError, TimeoutError) as e:
            fallo = str(e) or type(e).__name__
        except ValueError as e:
            raise Roto(f"respuesta que no es JSON en {metodo}: {e}")
    raise SinRespuesta(fallo)


def texto_de(msg, nombre):
    """El JSON del primer contenido de una respuesta; error del servidor = roto (o no comprobable si es falta de datos)."""
    if "error" in msg:
        raise Roto(f"{nombre}: {msg['error'].get('message') if isinstance(msg['error'], dict) else msg['error']}")
    res = msg.get("result") or {}
    try:
        t = res["content"][0]["text"] if "content" in res else res["contents"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise Roto(f"{nombre}: la respuesta no trae contenido de texto")
    if res.get("isError"):
        if NO_COMPROBABLE.search(t):
            raise NoComprobable(t[:120])
        raise Roto(f"{nombre} rechazó los argumentos: {t[:200]}")
    try:
        return json.loads(t)
    except ValueError:
        raise Roto(f"{nombre}: el contenido no es JSON")


def esquemas(rpc, contador, esperar):
    """{herramienta: inputSchema} de tools/list (con paginación) o None si no se pudo leer."""
    out, cursor = {}, None
    try:
        while True:
            msg = pedir(rpc, "tools/list", {"cursor": cursor} if cursor else {}, contador, esperar)
            res = msg.get("result") or {}
            for t in res.get("tools") or []:
                out[t["name"]] = t.get("inputSchema") or {}
            cursor = res.get("nextCursor")
            if not cursor:
                return out
    except (SinRespuesta, Roto, KeyError, AttributeError):
        return None


def contra_esquema(e, args, tools):
    """Roto si la herramienta ya no existe, un argumento nuestro ya no está o falta uno obligatorio nuevo."""
    esquema = tools.get(e["herramienta"])
    if esquema is None:
        raise Roto(f"la herramienta «{e['herramienta']}» ya no existe en tools/list")
    props = set((esquema.get("properties") or {}))
    for k in args:
        if k not in props:
            raise Roto(f"el argumento «{k}» ya no está en el esquema de «{e['herramienta']}»")
    for k in esquema.get("required") or []:
        if k not in args:
            raise Roto(f"«{e['herramienta']}» exige ahora el argumento «{k}», que no enviamos")


def probar(e, rpc, tools, ctx, contador, esperar):
    """(estado, detalle) de una entrada; guarda su respuesta en ctx si tiene id y sale bien."""
    nombre = e["recurso"] or e["herramienta"]
    try:
        args = e["args"]
        if callable(args):
            try:
                args = args(ctx)
            except KeyError:
                raise NoComprobable("depende de una llamada anterior que no se pudo comprobar")
        if e["recurso"]:
            msg = pedir(rpc, "resources/read", {"uri": e["recurso"]}, contador, esperar)
        else:
            if tools is not None:
                contra_esquema(e, args, tools)
            msg = pedir(rpc, "tools/call", {"name": e["herramienta"], "arguments": args}, contador, esperar)
        r = texto_de(msg, nombre)
        try:
            e["comprobar"](r)
        except (Roto, NoComprobable):
            raise
        except Exception as x:
            raise Roto(f"{type(x).__name__}: {str(x)[:200]}")
        if e["id"]:
            ctx[e["id"]] = r
        return "bien", ""
    except Roto as x:
        return "roto", f"{x} (la usa {e['script']})"
    except NoComprobable as x:
        return "no comprobable", str(x)
    except SinRespuesta as x:
        return "sin respuesta", str(x)


def ejecutar(rpc=None, tabla=None, esperar=time.sleep):
    """([(entrada, estado, detalle)], llamadas, avisos)."""
    rpc = rpc or (lambda m, p: cunadeitor.rpc(m, p, reintentar=False))  # los reintentos son los de `pedir`: no se multiplican
    tabla = CONTRATO if tabla is None else tabla
    contador, avisos, ctx = [0], [], {}
    tools = esquemas(rpc, contador, esperar)
    if tools is None:
        avisos.append("No se pudo leer tools/list: no se comprobó que las herramientas y los argumentos sigan existiendo.")
    filas = [(e, *probar(e, rpc, tools, ctx, contador, esperar)) for e in tabla]
    return filas, contador[0], avisos


def codigo_salida(filas):
    estados = [f[1] for f in filas]
    if "roto" in estados:
        return 1
    return 1 if not any(s in ("bien", "no comprobable") for s in estados) else 0


def resumen(filas, llamadas, segundos, avisos):
    cuenta = {s: sum(1 for f in filas if f[1] == s) for s in ("bien", "roto", "sin respuesta", "no comprobable")}
    out = ["## Prueba de contrato del MCP", "",
           f"{len(filas)} entradas, {llamadas} llamadas, {segundos:.0f} s: " + ", ".join(f"{n} {s}" for s, n in cuenta.items()), ""]
    out += [f"- Aviso: {a}" for a in avisos]
    problemas = [f for f in filas if f[1] != "bien"]
    if problemas:
        out += ["", "| Estado | Script | Herramienta | Detalle |", "|---|---|---|---|"]
        out += [f"| {s} | {e['script']} | `{e['recurso'] or e['herramienta']}` | {d.replace('|', '/')} |" for e, s, d in problemas]
    return "\n".join(out) + "\n"


def main(rpc=None, tabla=None, esperar=time.sleep):
    t0 = time.time()
    filas, llamadas, avisos = ejecutar(rpc, tabla, esperar)
    segundos = time.time() - t0
    for e, s, d in filas:
        if s != "bien":
            print(f"{s}: {e['recurso'] or e['herramienta']} ({e['script']}) {d}")
    codigo = codigo_salida(filas)
    if any(f[1] == "sin respuesta" for f in filas) and codigo == 0:
        avisos.append("Algunas entradas no respondieron (red, timeout o 5xx): no se pudieron comprobar.")
    if codigo and not any(f[1] in ("bien", "no comprobable", "roto") for f in filas):
        avisos.append("El MCP no respondió a nada.")
    for a in avisos:
        print(f"aviso: {a}", file=sys.stderr)
    texto = resumen(filas, llamadas, segundos, avisos)
    print(texto.split("\n\n")[1] if "\n\n" in texto else texto)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
