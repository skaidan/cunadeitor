# Graph Report - cunadeitor  (2026-12-10)

## Corpus Check
- 13 files · ~3,995 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 86 nodes · 150 edges · 8 communities (5 shown, 3 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0000caf0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- contraste_actual
- cunadeitor.py
- Plan de Cuñadeitor
- check_free.py
- periodo_desde
- setup.sh
- README.md

## God Nodes (most connected - your core abstractions)
1. `contraste_actual()` - 12 edges
2. `T` - 10 edges
3. `call_tool()` - 9 edges
4. `Plan de Cuñadeitor` - 8 edges
5. `render_decl()` - 7 edges
6. `parse_sse()` - 6 edges
7. `periodo_desde()` - 6 edges
8. `verificar()` - 6 edges
9. `main()` - 6 edges
10. `render()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `anadir_variacion_actual()` --calls--> `call_tool()`  [EXTRACTED]
  verificar.py → cunadeitor.py
- `verificar()` --calls--> `call_tool()`  [EXTRACTED]
  verificar.py → cunadeitor.py
- `verificar_ley()` --calls--> `call_tool()`  [EXTRACTED]
  verificar.py → cunadeitor.py
- `verificar_votacion()` --calls--> `call_tool()`  [EXTRACTED]
  verificar.py → cunadeitor.py

## Import Cycles
- None detected.

## Communities (8 total, 3 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.20
Nodes (12): call_tool(), anadir_variacion_actual(), fila_afirmacion(), main(), norm(), recuento(), render_index(), veredicto_afirmacion() (+4 more)

### Community 1 - "contraste_actual"
Cohesion: 0.18
Nodes (7): T, contraste_actual(), cumple(), escala(), fila(), redondeo(), render_decl()

### Community 2 - "cunadeitor.py"
Cohesion: 0.17
Nodes (5): link(), main(), parse_sse(), render(), T

### Community 3 - "Plan de Cuñadeitor"
Cohesion: 0.14
Nodes (11): Cuando te pegan una declaración para verificar, Cuñadeitor, Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis (+3 more)

### Community 4 - "check_free.py"
Cohesion: 0.29
Nodes (4): main(), oci(), problems(), T

## Knowledge Gaps
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `contraste_actual()` connect `contraste_actual` to `verificar.py`, `Plan de Cuñadeitor`?**
  _High betweenness centrality (0.342) - this node is a cross-community bridge._
- **Should `Plan de Cuñadeitor` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `7. Verificación de declaraciones` connect `Plan de Cuñadeitor` to `contraste_actual`?**
  _High betweenness centrality (0.248) - this node is a cross-community bridge._