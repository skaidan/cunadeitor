# Graph Report - cunadeitor  (2026-12-22)

## Corpus Check
- 58 files · ~86,521 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1791 nodes · 4344 edges · 77 communities (57 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 152 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `50a4bcfa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- leer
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
- informes.py
- num
- cunadeitor.py
- main
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- metodologia.py
- Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- memoria.py
- test_erratas.py
- Revision
- buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- items_novedades
- bolsillo.py
- Recogida
- estado.py
- calendario.py
- Validacion
- test_calendario.py
- afondo.py
- leer
- steps
- io
- pagina.py
- diario.yml
- main
- Estado
- guardar
- Rpc
- oficial.py
- test_buscador.py
- copia
- Pies
- test_erratas.py
- json
- Plan de Cuñadeitor
- Xvi
- Desgloses
- Previsiones
- on
- call_tool
- Metodologia
- Salida
- Paginas

## God Nodes (most connected - your core abstractions)
1. `leer()` - 70 edges
2. `call_tool()` - 66 edges
3. `main()` - 35 edges
4. `guardar()` - 34 edges
5. `Recogida` - 32 edges
6. `exigir()` - 32 edges
7. `T` - 30 edges
8. `falso()` - 30 edges
9. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
10. `Revision` - 28 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (77 total, 20 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (25): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), fusionar(), generar() (+17 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.11
Nodes (28): fecha_corta(), balance(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir() (+20 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.09
Nodes (23): con_atom(), render_index(), render_sin_base(), render_sin_base_definitiva(), render_territorio(), subperiodo(), texto_recuento(), valorar() (+15 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.23
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.07
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "correlacion_anual"
Cohesion: 0.12
Nodes (9): validar(), cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos() (+1 more)

### Community 10 - "feed.py"
Cohesion: 0.09
Nodes (22): novedades(), cargar(), cuando(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_erratas() (+14 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "alimenta"
Cohesion: 0.25
Nodes (3): alimenta(), smi_en(), AtadoAlCodigo

### Community 13 - "test_feed.py"
Cohesion: 0.19
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.30
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.21
Nodes (7): Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida, respuesta()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "test_presupuestos.py"
Cohesion: 0.10
Nodes (11): Base, Diferencia, Mcp, Pagina, partida(), Recogida, raro(), respuesta() (+3 more)

### Community 20 - "informes.py"
Cohesion: 0.14
Nodes (12): acumular(), exigir(), fecha_madrid(), filtrar(), id_indicador(), main(), organismo_ok(), RespuestaInvalida (+4 more)

### Community 21 - "num"
Cohesion: 0.14
Nodes (31): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+23 more)

### Community 22 - "cunadeitor.py"
Cohesion: 0.16
Nodes (10): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+2 more)

### Community 23 - "main"
Cohesion: 0.10
Nodes (18): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), historico() (+10 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.25
Nodes (7): cambio(), filas(), interanual(), redondear(), tipo_interanual(), valoracion(), Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)

### Community 25 - "re"
Cohesion: 0.16
Nodes (12): clave_semana(), contenido_semana(), contexto(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main() (+4 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "metodologia.py"
Cohesion: 0.06
Nodes (41): ingredientes(), ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render() (+33 more)

### Community 29 - "Cuñadeitor"
Cohesion: 0.15
Nodes (8): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Plantilla, Menu

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "memoria.py"
Cohesion: 0.17
Nodes (14): cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones(), render_encuestas(), render_index() (+6 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "buscador.py"
Cohesion: 0.16
Nodes (19): construir(), indice_areas(), indice_erratas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presupuestos(), indice_territorios() (+11 more)

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.06
Nodes (6): auditar(), Auditor, Contraste, Metodologia, Paginas, Preparar

### Community 42 - "items_novedades"
Cohesion: 0.22
Nodes (5): entradas_novedades(), etiqueta(), items_novedades(), novedades_por_copia(), novedades()

### Community 43 - "bolsillo.py"
Cohesion: 0.07
Nodes (33): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+25 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.20
Nodes (11): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+3 more)

### Community 46 - "calendario.py"
Cohesion: 0.12
Nodes (17): dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fecha_es(), fila(), nota_habitual(), paginas_de() (+9 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "test_calendario.py"
Cohesion: 0.08
Nodes (11): bloque_semana(), semana_de(), Base, HoyMadrid, Informes, Pagina, PaginasDe, Portada (+3 more)

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (25): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+17 more)

### Community 50 - "leer"
Cohesion: 0.17
Nodes (7): nombres_indicadores(), cargar_publicados(), cargar_copias(), leer(), _mismo(), cambios_de_ejercicio(), copias()

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "io"
Cohesion: 0.36
Nodes (6): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), render_csv()

### Community 53 - "pagina.py"
Cohesion: 0.14
Nodes (10): abrir(), cerrar(), contraste(), hoy_madrid(), luminancia(), menu(), plantilla(), preparar() (+2 more)

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (13): main(), render(), render_errata(), concurrency, cancel-in-progress, group, env, TZ (+5 more)

### Community 55 - "main"
Cohesion: 0.29
Nodes (4): cargar_informes(), contexto(), main(), ultima_copia()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.13
Nodes (14): pedir(), completar(), fijar(), guardar(), motivo(), cargar(), estado(), estado_indicador() (+6 more)

### Community 59 - "oficial.py"
Cohesion: 0.11
Nodes (20): entradas_boe(), entradas_parametros(), cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace() (+12 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 69 - "Plan de Cuñadeitor"
Cohesion: 0.05
Nodes (33): Declaraciones, concurrency, cancel-in-progress, group, runs-on, steps, timeout-minutes, jobs (+25 more)

### Community 76 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 77 - "call_tool"
Cohesion: 0.08
Nodes (30): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+22 more)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `call_tool()` connect `call_tool` to `verificar.py`, `memoria.py`, `leer`, `recoger_xvi`, `json`, `municipios.py`, `bolsillo.py`, `estado.py`, `afondo.py`, `informes.py`, `cunadeitor.py`, `main`, `guardar`, `oficial.py`, `metodologia.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `leer`, `recoger_xvi`, `feed_territorios.py`, `feed.py`, `informes.py`, `main`, `re`, `metodologia.py`, `memoria.py`, `buscador.py`, `bolsillo.py`, `estado.py`, `calendario.py`, `afondo.py`, `main`, `guardar`, `oficial.py`, `json`, `call_tool`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11201079622132254 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._