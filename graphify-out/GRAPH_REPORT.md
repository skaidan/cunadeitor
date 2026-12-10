# Graph Report - cunadeitor  (2026-12-10)

## Corpus Check
- 16 files · ~9,566 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 212 nodes · 380 edges · 9 communities (7 shown, 2 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `966dfda6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- cunadeitor.py
- Plan de Cuñadeitor
- diario.yml
- T
- steps
- README.md
- legislatura.py
- csv

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 24 edges
2. `main()` - 23 edges
3. `T` - 23 edges
4. `contraste_actual()` - 12 edges
5. `T` - 10 edges
6. `Plan de Cuñadeitor` - 9 edges
7. `generar_informes()` - 8 edges
8. `steps` - 7 edges
9. `render()` - 7 edges
10. `slug()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `pedir()` --calls--> `call_tool()`  [EXTRACTED]
  legislatura.py → cunadeitor.py
- `iniciativas_aprobadas()` --calls--> `call_tool()`  [EXTRACTED]
  legislatura.py → cunadeitor.py
- `n_leyes()` --calls--> `call_tool()`  [EXTRACTED]
  legislatura.py → cunadeitor.py
- `normas_desde_29n()` --calls--> `call_tool()`  [EXTRACTED]
  legislatura.py → cunadeitor.py

## Import Cycles
- None detected.

## Communities (9 total, 2 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.09
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.17
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+1 more)

### Community 3 - "Plan de Cuñadeitor"
Cohesion: 0.08
Nodes (20): Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación (+12 more)

### Community 4 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 6 - "steps"
Cohesion: 0.14
Nodes (14): environment, runs-on, steps, name, url, jobs, diario, id (+6 more)

### Community 9 - "legislatura.py"
Cohesion: 0.08
Nodes (40): call_tool(), base_indicador(), bloque_territorios(), cambio(), cargar_copias(), cis(), cis_base(), completar() (+32 more)

### Community 11 - "csv"
Cohesion: 0.20
Nodes (4): render_csv(), render_historico_csv(), Enlaces, Salida

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `contraste_actual()` connect `verificar.py` to `Plan de Cuñadeitor`?**
  _High betweenness centrality (0.418) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08943089430894309 - nodes in this community are weakly interconnected._
- **Why does `7. Verificación de declaraciones` connect `Plan de Cuñadeitor` to `verificar.py`?**
  _High betweenness centrality (0.382) - this node is a cross-community bridge._
- **Should `Plan de Cuñadeitor` be split into smaller, more focused modules?**
  _Cohesion score 0.08 - nodes in this community are weakly interconnected._
- **Should `diario.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Should `T` be split into smaller, more focused modules?**
  _Cohesion score 0.12318840579710146 - nodes in this community are weakly interconnected._