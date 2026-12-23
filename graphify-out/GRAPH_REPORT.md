# Graph Report - cunadeitor  (2026-12-23)

## Corpus Check
- 67 files · ~109,864 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 2216 nodes · 5397 edges · 107 communities (74 shown, 33 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 172 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2690d5d8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- recoger_xvi
- feed_territorios.py
- municipios.py
- T
- Semanal
- README.md
- Datos
- correlacion_anual
- feed.py
- obj
- alimenta
- test_feed.py
- Territorios
- test_oficial.py
- FeedTerritorios
- test_informes.py
- entrada
- test_presupuestos.py
- test_contratos.py
- luz.py
- json
- .correr
- comunidades
- re
- Municipios
- contrato.py
- call_tool
- Recogida
- exigir
- Recogida
- test_afondo.py
- informes.py
- test_erratas.py
- Revision
- leer
- falso
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- presupuestos.py
- num
- Recogida
- estado.py
- calendario.py
- Validacion
- test_calendario.py
- guardar
- contratos.py
- steps
- pagina.py
- .correr
- diario.yml
- erratas.py
- Estado
- guardar
- Rpc
- oficial.py
- test_buscador.py
- html
- europeo.py
- unittest
- test_pagina.py
- presidentes.py
- bolsillo.py
- RevisionBase
- main
- Plan de Cuñadeitor
- Xvi
- contraste_actual
- Desgloses
- desgloses.py
- Cuñadeitor
- comprobar
- Categorias
- legislatura.py
- Roto
- Metodologia
- GobiernoXvi
- Contraste
- bloque_semana
- Salida
- test_metodologia.py
- contrato.yml
- interanual
- render_xvi
- .tramo
- afondo.py
- Informes
- Paginas
- test_titulares.py
- falso
- Filtro
- Pagina
- steps
- Pies
- PaginasDe
- render
- Auditor
- ejecutar
- unir_poblacion

## God Nodes (most connected - your core abstractions)
1. `leer()` - 86 edges
2. `call_tool()` - 76 edges
3. `guardar()` - 44 edges
4. `motivo()` - 37 edges
5. `main()` - 36 edges
6. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 35 edges
7. `Recogida` - 32 edges
8. `exigir()` - 32 edges
9. `anotar()` - 30 edges
10. `T` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `contenido_semana()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (107 total, 33 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.18
Nodes (13): anadir_variacion_actual(), fila(), fila_afirmacion(), main(), norm(), recuento(), render_decl(), render_index() (+5 more)

### Community 1 - "titulares.py"
Cohesion: 0.09
Nodes (22): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), fusionar(), generar(), id_titular() (+14 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.12
Nodes (27): balance(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir(), fecha_es() (+19 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.11
Nodes (17): etiqueta(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+9 more)

### Community 4 - "municipios.py"
Cohesion: 0.09
Nodes (21): con_atom(), diferencia(), redondear(), subperiodo(), texto_recuento(), valoracion(), valorar(), abreviar() (+13 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 9 - "correlacion_anual"
Cohesion: 0.25
Nodes (4): correlacion_anual(), estacionalidad(), fuerza_estacional(), residuos()

### Community 10 - "feed.py"
Cohesion: 0.08
Nodes (32): novedades(), por_clave(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_autonomicos(), entradas_boe() (+24 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "alimenta"
Cohesion: 0.25
Nodes (3): alimenta(), smi_en(), AtadoAlCodigo

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.21
Nodes (7): Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida, respuesta()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "test_presupuestos.py"
Cohesion: 0.11
Nodes (11): Base, Diferencia, Mcp, Pagina, partida(), Recogida, raro(), respuesta() (+3 more)

### Community 20 - "test_contratos.py"
Cohesion: 0.10
Nodes (9): Base, Contrato, Feed, Mcp, Pagina, Periodo, Recogida, reparto() (+1 more)

### Community 21 - "luz.py"
Cohesion: 0.10
Nodes (25): claves(), copias(), dias_hasta(), dm(), escala(), exigir(), generar(), grafica() (+17 more)

### Community 22 - "json"
Cohesion: 0.17
Nodes (11): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+3 more)

### Community 23 - ".correr"
Cohesion: 0.11
Nodes (7): Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "comunidades"
Cohesion: 0.13
Nodes (15): comunidades(), es_entero(), es_numero(), es_texto(), exige(), fuente_de(), gobierno(), seguimiento() (+7 more)

### Community 25 - "re"
Cohesion: 0.15
Nodes (12): pedir(), clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main() (+4 more)

### Community 27 - "contrato.py"
Cohesion: 0.15
Nodes (12): _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), es_objeto(), _estudio(), formas(), main() (+4 more)

### Community 28 - "call_tool"
Cohesion: 0.09
Nodes (17): call_tool(), base_indicador(), cis(), cis_base(), consultar_base(), contexto_xv(), pedir(), escanos() (+9 more)

### Community 29 - "Recogida"
Cohesion: 0.11
Nodes (6): Pagina, dia(), Recogida, resp(), Servidor, Validar

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.10
Nodes (9): consumo(), falso(), Feed, FeedInversion, inversion(), par(), poblacion(), zonas() (+1 more)

### Community 33 - "informes.py"
Cohesion: 0.22
Nodes (9): acumular(), exigir(), filtrar(), main(), organismo_ok(), RespuestaInvalida, texto(), ultima_copia() (+1 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.17
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.13
Nodes (21): copias_bolsillo(), guardar_si_cambia(), main(), construir(), indice_areas(), indice_erratas(), indice_europeo(), indice_indicadores() (+13 more)

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 42 - "presupuestos.py"
Cohesion: 0.05
Nodes (46): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+38 more)

### Community 43 - "num"
Cohesion: 0.13
Nodes (35): comparacion(), detalle_zonas(), entero_lista(), euros_m(), fila_periodo(), lista_es(), n_zonas(), _p() (+27 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.19
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "calendario.py"
Cohesion: 0.08
Nodes (22): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fila(), main() (+14 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (5): Validacion, corta(), repetir(), ponla(), m()

### Community 48 - "test_calendario.py"
Cohesion: 0.22
Nodes (4): Base, Pagina, pub(), Semanas

### Community 49 - "guardar"
Cohesion: 0.15
Nodes (18): intentar(), completar(), motivo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main() (+10 more)

### Community 50 - "contratos.py"
Cohesion: 0.18
Nodes (16): enlace(), fecha_es(), firmado(), fotos(), main(), mes_final(), n(), nota() (+8 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "pagina.py"
Cohesion: 0.12
Nodes (10): abrir(), contraste(), hoy_madrid(), luminancia(), menu(), plantilla(), preparar(), _scope_fila() (+2 more)

### Community 53 - ".correr"
Cohesion: 0.10
Nodes (11): E(), Base, Integracion, Mcp, Pagina, partido(), Recuento, Resumen (+3 more)

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 55 - "erratas.py"
Cohesion: 0.23
Nodes (7): cargar(), cuando(), main(), render(), render_errata(), validar(), entradas_erratas()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.18
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.11
Nodes (17): fecha_corta(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), guardar_si_cambia(), item() (+9 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 61 - "html"
Cohesion: 0.10
Nodes (14): agrupar(), clave(), datos_municipios(), datos_territorios(), duplicados_de(), enlace(), escribir_json(), render() (+6 more)

### Community 62 - "europeo.py"
Cohesion: 0.10
Nodes (25): ancla(), cargar_dias(), dias_guardados(), escribir(), fecha_es(), ficha(), main(), meses() (+17 more)

### Community 63 - "unittest"
Cohesion: 0.18
Nodes (4): copia(), Previsiones, Revisiones, Salida

### Community 65 - "presidentes.py"
Cohesion: 0.11
Nodes (20): comprobar_clave(), exigir(), guardable(), RespuestaInvalida, sin_textos(), validar(), validar_resumen(), cambios_de_lista() (+12 more)

### Community 66 - "bolsillo.py"
Cohesion: 0.07
Nodes (36): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), cotejar_cuota(), cotejar_piso(), cuota(), desde_cuando() (+28 more)

### Community 68 - "main"
Cohesion: 0.10
Nodes (19): comunidad_de_pagina(), dato_actual(), historico(), ids_territoriales(), recoger(), main(), nombres_territorios(), periodo_anterior() (+11 more)

### Community 69 - "Plan de Cuñadeitor"
Cohesion: 0.12
Nodes (10): Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones (+2 more)

### Community 71 - "contraste_actual"
Cohesion: 0.16
Nodes (7): Enlaces, T, contraste_actual(), cumple(), escala(), periodo_desde(), redondeo()

### Community 73 - "desgloses.py"
Cohesion: 0.15
Nodes (9): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+1 more)

### Community 74 - "Cuñadeitor"
Cohesion: 0.15
Nodes (8): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Plantilla, Menu

### Community 75 - "comprobar"
Cohesion: 0.15
Nodes (8): afondo_tema(), ambas(), con_funcion(), comprobar(), en_cualquier_sitio(), comprobar(), hay(), respuesta_simulada()

### Community 77 - "legislatura.py"
Cohesion: 0.08
Nodes (24): balance_territorial(), balance_territorios(), bloque_territorios(), cambio_dispersion(), decimales_interanual(), dispersion(), fecha_o_texto(), _mismo() (+16 more)

### Community 78 - "Roto"
Cohesion: 0.21
Nodes (7): con_dato(), contra_esquema(), pedir(), probar(), Roto, SinRespuesta, texto_de()

### Community 83 - "bloque_semana"
Cohesion: 0.25
Nodes (3): bloque_semana(), semana_de(), Portada

### Community 86 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 88 - "interanual"
Cohesion: 0.20
Nodes (6): cambio(), filas(), interanual(), revision_base(), tipo_interanual(), un_ano_antes()

### Community 89 - "render_xvi"
Cohesion: 0.22
Nodes (5): clave_cronologica(), recorte(), render_dias_gobierno(), render_marcador(), render_xvi()

### Community 90 - ".tramo"
Cohesion: 0.29
Nodes (3): Recogida, validar_votaciones(), votacion()

### Community 91 - "afondo.py"
Cohesion: 0.15
Nodes (11): aviso_fallo(), cargar(), completar(), guardar_dato(), main(), nombre_fuentes(), recoger(), render_indice() (+3 more)

### Community 94 - "test_titulares.py"
Cohesion: 0.33
Nodes (3): cifra(), falso(), respuesta()

### Community 95 - "falso"
Cohesion: 0.25
Nodes (3): falso(), falso(), noticias()

### Community 98 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 101 - "render"
Cohesion: 0.29
Nodes (4): categoria_de(), recuento_por_medio(), render(), seccion_no_comprobable()

## Knowledge Gaps
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `T` connect `T` to `legislatura.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09246088193456614 - nodes in this community are weakly interconnected._
- **Why does `Territorios` connect `Territorios` to `legislatura.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11522048364153627 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `titulares.py`, `recoger_xvi`, `feed_territorios.py`, `feed.py`, `luz.py`, `json`, `re`, `call_tool`, `informes.py`, `presupuestos.py`, `num`, `estado.py`, `calendario.py`, `guardar`, `contratos.py`, `guardar`, `oficial.py`, `europeo.py`, `presidentes.py`, `bolsillo.py`, `main`, `legislatura.py`, `afondo.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11264367816091954 - nodes in this community are weakly interconnected._
- **Should `municipios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09047619047619047 - nodes in this community are weakly interconnected._