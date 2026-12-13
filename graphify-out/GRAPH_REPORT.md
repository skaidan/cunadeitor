# Graph Report - cunadeitor  (2026-12-13)

## Corpus Check
- 33 files · ~38,863 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 693 nodes · 1485 edges · 28 communities (23 shown, 5 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 44 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c20d65d1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
- municipios.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- T
- README.md
- Datos
- legislatura.py
- feed.py
- obj
- memoria.py
- test_feed.py
- Territorios
- test_oficial.py
- re
- promesas.py
- main
- metodologia.py
- Estado
- Estacionalidad
- correlacion_anual
- test_legislatura.py
- Xvi
- Municipios
- steps
- generar_territorios
- Plan de Cuñadeitor

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 49 edges
2. `main()` - 35 edges
3. `leer()` - 33 edges
4. `T` - 27 edges
5. `guardar()` - 21 edges
6. `Feed` - 19 edges
7. `main()` - 18 edges
8. `motivo()` - 16 edges
9. `Territorios` - 16 edges
10. `Estacionalidad` - 15 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 5: Territorio y difusión` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `fuerza_estacional()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `dato_actual()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (28 total, 5 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.07
Nodes (39): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+31 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.06
Nodes (18): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+10 more)

### Community 3 - "municipios.py"
Cohesion: 0.11
Nodes (17): subperiodo(), texto_recuento(), abreviar(), dato(), expandir(), ficha(), fichas(), fetch() (+9 more)

### Community 4 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.17
Nodes (11): balance_territorio(), cambio(), filas(), gobierno(), interanual(), redondear(), tipo_interanual(), valoracion() (+3 more)

### Community 8 - "Datos"
Cohesion: 0.09
Nodes (9): cand(), cifra(), Datos, falso(), falso(), Filtro, Pagina, respuesta() (+1 more)

### Community 9 - "legislatura.py"
Cohesion: 0.13
Nodes (20): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+12 more)

### Community 10 - "feed.py"
Cohesion: 0.08
Nodes (34): entrada(), entradas(), entradas_boe(), entradas_gobierno(), entradas_novedades(), entradas_parametros(), entradas_records(), entradas_revisiones() (+26 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.15
Nodes (17): cargar_copias(), completar(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones() (+9 more)

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "re"
Cohesion: 0.29
Nodes (4): periodo_anterior(), territorio(), territorios(), un_ano_antes()

### Community 17 - "promesas.py"
Cohesion: 0.08
Nodes (18): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+10 more)

### Community 18 - "main"
Cohesion: 0.15
Nodes (15): contexto_xv(), pedir(), historico(), ids_territoriales(), recoger(), main(), nombres_territorios(), render_area() (+7 more)

### Community 19 - "metodologia.py"
Cohesion: 0.09
Nodes (29): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+21 more)

### Community 20 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 24 - "test_legislatura.py"
Cohesion: 0.36
Nodes (6): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), render_csv()

### Community 25 - "Xvi"
Cohesion: 0.16
Nodes (3): Desgloses, Xvi, Metodologia

### Community 27 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 28 - "generar_territorios"
Cohesion: 0.28
Nodes (7): filas_csv_territorio(), generar_territorios(), pagina_territorio(), puesto(), render_fila_territorio(), render_territorio(), render_territorios_index()

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.07
Nodes (21): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026) (+13 more)

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `titulares.py`, `cunadeitor.py`, `municipios.py`, `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)`, `feed.py`, `memoria.py`, `re`, `promesas.py`, `main`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `cunadeitor.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06610259122157588 - nodes in this community are weakly interconnected._
- **Why does `Territorios` connect `Territorios` to `cunadeitor.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `cunadeitor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05901639344262295 - nodes in this community are weakly interconnected._