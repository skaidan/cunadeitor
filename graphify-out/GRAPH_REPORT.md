# Graph Report - cunadeitor  (2026-12-13)

## Corpus Check
- 35 files · ~41,961 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 751 nodes · 1654 edges · 35 communities (28 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 51 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ef6a314f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
- municipios.py
- ids_territoriales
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
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- main
- metodologia.py
- Estado
- entradas_records
- correlacion_anual
- desgloses.py
- test_legislatura.py
- fecha_es
- Municipios
- steps
- generar_territorios
- Plan de Cuñadeitor
- feed.py
- render_europa
- Desgloses
- Metodologia
- recorte

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 49 edges
2. `leer()` - 35 edges
3. `main()` - 35 edges
4. `T` - 27 edges
5. `guardar()` - 21 edges
6. `Semanal` - 21 edges
7. `Feed` - 19 edges
8. `main()` - 18 edges
9. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 17 edges
10. `motivo()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `semanas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `contenido_semana()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_semanales()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (35 total, 7 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.07
Nodes (35): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+27 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.05
Nodes (19): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+11 more)

### Community 3 - "municipios.py"
Cohesion: 0.11
Nodes (16): subperiodo(), abreviar(), dato(), expandir(), ficha(), fichas(), fetch(), filas_csv() (+8 more)

### Community 4 - "ids_territoriales"
Cohesion: 0.18
Nodes (9): balance_territorio(), cambio(), dato_actual(), filas(), ids_territoriales(), recoger(), redondear(), valorar() (+1 more)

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
Cohesion: 0.14
Nodes (18): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+10 more)

### Community 10 - "oficial.py"
Cohesion: 0.13
Nodes (14): anotar(), guardar(), compactar(), copias_parametros(), diferencias(), guardar_si_cambia(), main(), normalizar_parametros() (+6 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.08
Nodes (27): completar(), fijar(), motivo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main() (+19 more)

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "datetime"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 17 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.20
Nodes (6): novedades_por_copia(), interanual(), novedades(), un_ano_antes(), valoracion(), Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)

### Community 18 - "main"
Cohesion: 0.20
Nodes (13): contexto_xv(), pedir(), historico(), main(), nombres_territorios(), render_area(), render_index(), render_indicador() (+5 more)

### Community 19 - "metodologia.py"
Cohesion: 0.09
Nodes (29): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+21 more)

### Community 20 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 21 - "entradas_records"
Cohesion: 0.25
Nodes (5): entradas_records(), etiqueta(), items_novedades(), nombre_de(), url_indicador()

### Community 22 - "correlacion_anual"
Cohesion: 0.12
Nodes (10): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), periodo_anterior(), render_diferencias(), residuos() (+2 more)

### Community 23 - "desgloses.py"
Cohesion: 0.26
Nodes (7): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), sparkline()

### Community 24 - "test_legislatura.py"
Cohesion: 0.36
Nodes (6): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), render_csv()

### Community 25 - "fecha_es"
Cohesion: 0.40
Nodes (4): clasificar(), fecha_es(), item(), render_boe()

### Community 27 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 28 - "generar_territorios"
Cohesion: 0.28
Nodes (7): filas_csv_territorio(), generar_territorios(), pagina_territorio(), puesto(), render_fila_territorio(), render_territorio(), render_territorios_index()

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.07
Nodes (23): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, gobierno() (+15 more)

### Community 30 - "feed.py"
Cohesion: 0.18
Nodes (18): contexto(), entrada(), entradas(), entradas_boe(), entradas_gobierno(), entradas_novedades(), entradas_parametros(), entradas_revisiones() (+10 more)

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `titulares.py`, `cunadeitor.py`, `municipios.py`, `ids_territoriales`, `oficial.py`, `memoria.py`, `main`, `correlacion_anual`, `desgloses.py`, `Plan de Cuñadeitor`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `cunadeitor.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06558441558441558 - nodes in this community are weakly interconnected._
- **Why does `Territorios` connect `Territorios` to `cunadeitor.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `cunadeitor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052917232021709636 - nodes in this community are weakly interconnected._