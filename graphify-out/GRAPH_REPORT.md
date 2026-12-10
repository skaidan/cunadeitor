# Graph Report - cunadeitor  (2026-12-10)

## Corpus Check
- 23 files · ~17,893 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 365 nodes · 706 edges · 13 communities (11 shown, 2 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `05d05e77`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- json
- Plan de Cuñadeitor
- diario.yml
- T
- test_memoria.py
- README.md
- Datos
- legislatura.py
- memoria.py
- obj
- test_legislatura.py

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 37 edges
2. `main()` - 24 edges
3. `T` - 23 edges
4. `leer()` - 18 edges
5. `main()` - 17 edges
6. `Datos` - 14 edges
7. `guardar()` - 14 edges
8. `recoger()` - 12 edges
9. `contraste_actual()` - 12 edges
10. `main()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py
- `cargar_candidatos()` --calls--> `leer()`  [EXTRACTED]
  titulares.py → legislatura.py
- `cargar_mapa()` --calls--> `leer()`  [EXTRACTED]
  titulares.py → legislatura.py
- `extraer()` --calls--> `guardar()`  [EXTRACTED]
  titulares.py → legislatura.py

## Import Cycles
- None detected.

## Communities (13 total, 2 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.07
Nodes (26): estado(), estado_indicador(), pct(), render_index(), render_promesa(), aplanar(), candidatos_nuevos(), cargar_candidatos() (+18 more)

### Community 2 - "json"
Cohesion: 0.15
Nodes (11): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+3 more)

### Community 3 - "Plan de Cuñadeitor"
Cohesion: 0.07
Nodes (22): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026) (+14 more)

### Community 4 - "diario.yml"
Cohesion: 0.06
Nodes (30): concurrency, cancel-in-progress, group, environment, runs-on, steps, env, TZ (+22 more)

### Community 6 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 8 - "Datos"
Cohesion: 0.11
Nodes (8): cand(), cifra(), Datos, falso(), Filtro, Pagina, respuesta(), resumen()

### Community 9 - "legislatura.py"
Cohesion: 0.07
Nodes (42): call_tool(), base_indicador(), bloque_territorios(), cambio(), cis(), cis_base(), consultar_base(), contexto_xv() (+34 more)

### Community 10 - "memoria.py"
Cohesion: 0.13
Nodes (23): cargar_copias(), completar(), fijar(), guardar(), leer(), motivo(), cambio_entre_ediciones(), decimales() (+15 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "test_legislatura.py"
Cohesion: 0.12
Nodes (5): render_csv(), render_historico_csv(), Enlaces, Salida, Xvi

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `contraste_actual()` connect `verificar.py` to `Plan de Cuñadeitor`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09615384615384616 - nodes in this community are weakly interconnected._
- **Why does `7. Verificación de declaraciones` connect `Plan de Cuñadeitor` to `verificar.py`?**
  _High betweenness centrality (0.174) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06676342525399129 - nodes in this community are weakly interconnected._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.14761904761904762 - nodes in this community are weakly interconnected._
- **Should `Plan de Cuñadeitor` be split into smaller, more focused modules?**
  _Cohesion score 0.07142857142857142 - nodes in this community are weakly interconnected._