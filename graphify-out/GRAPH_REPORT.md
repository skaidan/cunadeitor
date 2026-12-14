# Graph Report - cunadeitor  (2026-12-13)

## Corpus Check
- 39 files · ~46,049 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 828 nodes · 1874 edges · 43 communities (30 shown, 13 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.81)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `867deb5b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
- municipios.py
- valoracion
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
- estado.py
- main
- buscador.py
- Estado
- promesas.py
- correlacion_anual
- desgloses.py
- test_legislatura.py
- test_buscador.py
- Municipios
- anotar
- generar_territorios
- Plan de Cuñadeitor
- metodologia.py
- guardar
- steps
- render_europa
- Desgloses
- Xvi
- json
- test_metodologia.py
- copia
- Previsiones
- Metodologia
- Salida
- Paginas

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 49 edges
2. `leer()` - 43 edges
3. `main()` - 35 edges
4. `T` - 27 edges
5. `guardar()` - 21 edges
6. `Semanal` - 21 edges
7. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 20 edges
8. `Feed` - 19 edges
9. `main()` - 18 edges
10. `slug()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `redondear()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `interanual()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (43 total, 13 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.13
Nodes (12): aplanar(), candidatos_nuevos(), id_titular(), pedir_medios(), pedir_tema(), puntuacion_cifras(), recoger(), recuento_por_medio() (+4 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.15
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+1 more)

### Community 3 - "municipios.py"
Cohesion: 0.06
Nodes (30): clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios(), feeds_territorios() (+22 more)

### Community 4 - "valoracion"
Cohesion: 0.18
Nodes (7): cambio(), filas(), interanual(), redondear(), tipo_interanual(), un_ano_antes(), valoracion()

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.23
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.09
Nodes (9): cand(), cifra(), Datos, falso(), falso(), Filtro, Pagina, respuesta() (+1 more)

### Community 9 - "legislatura.py"
Cohesion: 0.10
Nodes (24): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+16 more)

### Community 10 - "feed.py"
Cohesion: 0.05
Nodes (50): clave_semana(), contenido_semana(), contexto(), entrada(), entradas(), entradas_boe(), entradas_gobierno(), entradas_novedades() (+42 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.18
Nodes (15): cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones(), render_encuestas(), render_index() (+7 more)

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.28
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "estado.py"
Cohesion: 0.16
Nodes (17): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+9 more)

### Community 18 - "main"
Cohesion: 0.18
Nodes (11): dato_actual(), historico(), ids_territoriales(), recoger(), main(), periodo_anterior(), render_novedades(), render_politica() (+3 more)

### Community 19 - "buscador.py"
Cohesion: 0.09
Nodes (28): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+20 more)

### Community 20 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 21 - "promesas.py"
Cohesion: 0.18
Nodes (7): cargar(), estado(), estado_indicador(), pct(), render_index(), render_promesa(), validar()

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.29
Nodes (7): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), sparkline()

### Community 24 - "test_legislatura.py"
Cohesion: 0.36
Nodes (6): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), render_csv()

### Community 25 - "test_buscador.py"
Cohesion: 0.17
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 27 - "anotar"
Cohesion: 0.18
Nodes (6): anotar(), extraer(), fusionar(), ids_repetidos(), main(), texto_pendientes()

### Community 28 - "generar_territorios"
Cohesion: 0.19
Nodes (12): con_atom(), filas_csv_territorio(), generar_territorios(), pagina_territorio(), render_area(), render_index(), render_indicador(), render_sin_base() (+4 more)

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.07
Nodes (23): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, gobierno() (+15 more)

### Community 30 - "metodologia.py"
Cohesion: 0.23
Nodes (13): frase_base(), main(), miles(), num(), pct(), render(), seccion_base(), seccion_datos() (+5 more)

### Community 31 - "guardar"
Cohesion: 0.23
Nodes (8): completar(), fijar(), guardar(), motivo(), recoger_boe(), main(), resumen_cifra(), verificar()

### Community 32 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `T` connect `T` to `json`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `titulares.py`, `cunadeitor.py`, `municipios.py`, `json`, `feed.py`, `memoria.py`, `estado.py`, `main`, `promesas.py`, `desgloses.py`, `Plan de Cuñadeitor`, `guardar`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1341991341991342 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `estado.py` to `titulares.py`, `municipios.py`, `json`, `legislatura.py`, `feed.py`, `memoria.py`, `main`, `buscador.py`, `promesas.py`, `anotar`, `metodologia.py`, `guardar`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `municipios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05844155844155844 - nodes in this community are weakly interconnected._