# Graph Report - cunadeitor  (2026-12-13)

## Corpus Check
- 37 files · ~43,733 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 780 nodes · 1729 edges · 36 communities (30 shown, 6 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 52 edges (avg confidence: 0.81)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3285b61f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
- municipios.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- T
- Semanal
- README.md
- Datos
- legislatura.py
- oficial.py
- obj
- memoria.py
- test_feed.py
- Territorios
- test_oficial.py
- datetime
- estado.py
- main
- metodologia.py
- Estado
- promesas.py
- correlacion_anual
- desgloses.py
- test_legislatura.py
- buscador.py
- Municipios
- leer
- generar_territorios
- Plan de Cuñadeitor
- feed.py
- guardar
- render_index
- render_europa
- Desgloses
- Xvi

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 49 edges
2. `leer()` - 39 edges
3. `main()` - 35 edges
4. `T` - 27 edges
5. `Semanal` - 21 edges
6. `guardar()` - 21 edges
7. `Feed` - 19 edges
8. `main()` - 18 edges
9. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 17 edges
10. `Territorios` - 16 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `clasificar()`  [INFERRED]
  PLAN.md → oficial.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `ids_territoriales()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `sparkline()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (36 total, 6 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.13
Nodes (13): aplanar(), candidatos_nuevos(), fusionar(), id_titular(), pedir_medios(), pedir_tema(), puntuacion_cifras(), recoger() (+5 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.06
Nodes (20): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+12 more)

### Community 3 - "municipios.py"
Cohesion: 0.05
Nodes (26): subperiodo(), texto_recuento(), abreviar(), dato(), expandir(), ficha(), fichas(), fetch() (+18 more)

### Community 4 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.11
Nodes (19): balance_territorio(), cambio(), dato_actual(), filas(), gobierno(), interanual(), redondear(), tipo_interanual() (+11 more)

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
Cohesion: 0.15
Nodes (17): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), cis(), cis_base(), consultar_base(), contexto_xv() (+9 more)

### Community 10 - "oficial.py"
Cohesion: 0.11
Nodes (19): entradas_boe(), anotar(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), fecha_es() (+11 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.17
Nodes (15): cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones(), render_encuestas(), render_index() (+7 more)

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.13
Nodes (8): Boe, a_medias(), dia(), disp(), falso(), Main, Parametros, parametros()

### Community 16 - "datetime"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 17 - "estado.py"
Cohesion: 0.18
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 18 - "main"
Cohesion: 0.15
Nodes (11): historico(), ids_territoriales(), recoger(), main(), periodo_anterior(), recorte(), render_novedades(), render_politica() (+3 more)

### Community 19 - "metodologia.py"
Cohesion: 0.05
Nodes (44): concurrency, cancel-in-progress, group, environment, runs-on, steps, env, TZ (+36 more)

### Community 20 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 21 - "promesas.py"
Cohesion: 0.16
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.20
Nodes (5): correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.26
Nodes (7): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), sparkline()

### Community 24 - "test_legislatura.py"
Cohesion: 0.53
Nodes (4): render_csv(), render_csv_filas(), render_historico_csv(), render_csv()

### Community 25 - "buscador.py"
Cohesion: 0.25
Nodes (13): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+5 more)

### Community 27 - "leer"
Cohesion: 0.24
Nodes (10): contexto(), entradas_titulares(), nombres_indicadores(), cargar_copias(), leer(), cargar_candidatos(), cargar_mapa(), extraer() (+2 more)

### Community 28 - "generar_territorios"
Cohesion: 0.18
Nodes (8): cambio_dispersion(), filas_csv_territorio(), generar_territorios(), puesto(), render_diferencias(), render_fila_territorio(), render_territorio(), render_territorios_index()

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.09
Nodes (16): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026) (+8 more)

### Community 30 - "feed.py"
Cohesion: 0.13
Nodes (17): entrada(), entradas(), entradas_gobierno(), entradas_novedades(), entradas_parametros(), entradas_records(), entradas_revisiones(), etiqueta() (+9 more)

### Community 31 - "guardar"
Cohesion: 0.24
Nodes (6): completar(), fijar(), guardar(), motivo(), resumen_cifra(), verificar()

### Community 32 - "render_index"
Cohesion: 0.25
Nodes (8): bloque_territorios(), decimales_interanual(), rango_comunidades(), render_area(), render_index(), render_indicador(), render_sin_base(), texto_interanual()

## Knowledge Gaps
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `T` connect `T` to `cunadeitor.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `titulares.py`, `cunadeitor.py`, `municipios.py`, `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)`, `oficial.py`, `memoria.py`, `estado.py`, `main`, `promesas.py`, `desgloses.py`, `guardar`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12648221343873517 - nodes in this community are weakly interconnected._
- **Why does `Territorios` connect `Territorios` to `cunadeitor.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `cunadeitor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.059322033898305086 - nodes in this community are weakly interconnected._