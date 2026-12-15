# Graph Report - cunadeitor  (2026-12-15)

## Corpus Check
- 50 files · ~72,591 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1438 nodes · 3443 edges · 72 communities (51 shown, 21 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3146e0b6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- leer
- json
- feed_territorios.py
- municipios.py
- T
- Semanal
- README.md
- Datos
- legislatura.py
- feed.py
- obj
- memoria.py
- test_feed.py
- Territorios
- test_oficial.py
- FeedTerritorios
- Estado
- entrada
- oficial.py
- buscador.py
- afondo.py
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- json
- Plan de Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- test_metodologia.py
- errata
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- bolsillo.py
- Paginas
- CargarCopias
- test_pagina.py
- metodologia.py
- pagina.py
- Recogida
- estado.py
- Cuñadeitor
- Validacion
- Salida
- cargar
- re
- steps
- diario.yml
- promesas.py
- on
- diario.yml
- zonas
- abrir
- render_index
- csv
- Pies
- Xvi
- Desgloses
- Previsiones
- Metodologia
- Paginas
- copia
- cargar_copias
- unir_poblacion
- edades_contiguas

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 58 edges
2. `leer()` - 54 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `falso()` - 30 edges
7. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
8. `Revision` - 28 edges
9. `T` - 27 edges
10. `guardar()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `anotar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (72 total, 21 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (27): estado_titulares(), leer(), aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros() (+19 more)

### Community 2 - "json"
Cohesion: 0.22
Nodes (6): generar_informes(), link(), main(), parse_sse(), render(), T

### Community 3 - "feed_territorios.py"
Cohesion: 0.15
Nodes (13): clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios(), feeds_territorios() (+5 more)

### Community 4 - "municipios.py"
Cohesion: 0.10
Nodes (19): con_atom(), render_territorio(), subperiodo(), texto_recuento(), abreviar(), dato(), expandir(), ficha() (+11 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.23
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.07
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "legislatura.py"
Cohesion: 0.08
Nodes (33): call_tool(), read_resource(), rpc(), balance_territorial(), balance_territorios(), base_indicador(), cis(), cis_base() (+25 more)

### Community 10 - "feed.py"
Cohesion: 0.10
Nodes (22): novedades(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_gobierno(), entradas_novedades() (+14 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.13
Nodes (19): intentar(), completar(), fijar(), motivo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia() (+11 more)

### Community 13 - "test_feed.py"
Cohesion: 0.20
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.30
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (14): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, entrada(), entrada_de(), herramienta() (+6 more)

### Community 19 - "oficial.py"
Cohesion: 0.11
Nodes (20): entradas_boe(), entradas_parametros(), cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace() (+12 more)

### Community 20 - "buscador.py"
Cohesion: 0.20
Nodes (15): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+7 more)

### Community 21 - "afondo.py"
Cohesion: 0.12
Nodes (39): aviso_fallo(), comparacion(), detalle_zonas(), entero_lista(), euros_m(), fila_periodo(), lista_es(), n_zonas() (+31 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.15
Nodes (10): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+2 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.12
Nodes (17): balance_territorio(), cambio(), filas(), gobierno(), interanual(), redondear(), tipo_interanual(), un_ano_antes() (+9 more)

### Community 25 - "re"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "json"
Cohesion: 0.18
Nodes (4): destino(), Enlaces, Salida, destino()

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.06
Nodes (28): Declaraciones, concurrency, cancel-in-progress, group, runs-on, steps, timeout-minutes, jobs (+20 more)

### Community 30 - "exigir"
Cohesion: 0.29
Nodes (30): aviso(), cerca(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista(), numero() (+22 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.21
Nodes (5): consumo(), falso(), FeedInversion, inversion(), par()

### Community 34 - "errata"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.14
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "bolsillo.py"
Cohesion: 0.20
Nodes (16): aviso_fallo(), euros(), fecha_o(), nota_cotejo(), periodo_es(), por_clave(), render(), render_comunidades() (+8 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.06
Nodes (6): auditar(), Auditor, Contraste, Metodologia, Paginas, Preparar

### Community 42 - "metodologia.py"
Cohesion: 0.17
Nodes (17): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+9 more)

### Community 43 - "pagina.py"
Cohesion: 0.27
Nodes (5): contraste(), luminancia(), preparar(), _scope_fila(), _tablas()

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.19
Nodes (10): actualizar_mcp(), al_dia(), copias_diarias(), main(), render(), render_bloques(), render_copias(), render_mcp() (+2 more)

### Community 46 - "Cuñadeitor"
Cohesion: 0.15
Nodes (8): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Plantilla, Menu

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 49 - "cargar"
Cohesion: 0.14
Nodes (11): cargar(), completar(), guardar_dato(), main(), pedir(), recoger(), render_indice(), ruta_base() (+3 more)

### Community 50 - "re"
Cohesion: 0.08
Nodes (25): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), desde_cuando() (+17 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 53 - "promesas.py"
Cohesion: 0.19
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 54 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 55 - "diario.yml"
Cohesion: 0.23
Nodes (9): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar() (+1 more)

### Community 57 - "abrir"
Cohesion: 0.29
Nodes (5): render_indice(), abrir(), cerrar(), menu(), plantilla()

### Community 58 - "render_index"
Cohesion: 0.25
Nodes (8): bloque_territorios(), decimales_interanual(), rango_comunidades(), render_area(), render_index(), render_indicador(), render_sin_base(), texto_interanual()

### Community 59 - "csv"
Cohesion: 0.53
Nodes (4): render_csv(), render_csv_filas(), render_historico_csv(), render_csv()

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Datos` connect `Datos` to `json`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `leer`, `json`, `municipios.py`, `memoria.py`, `estado.py`, `cargar`, `re`, `oficial.py`, `afondo.py`, `promesas.py`, `desgloses.py`, `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)`, `json`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.08773784355179703 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `feed_territorios.py`, `cargar_copias`, `legislatura.py`, `metodologia.py`, `feed.py`, `memoria.py`, `estado.py`, `cargar`, `re`, `oficial.py`, `buscador.py`, `afondo.py`, `promesas.py`, `json`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `municipios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10080645161290322 - nodes in this community are weakly interconnected._
- **Should `T` be split into smaller, more focused modules?**
  _Cohesion score 0.06236786469344609 - nodes in this community are weakly interconnected._