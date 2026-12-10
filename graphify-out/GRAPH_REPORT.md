# Graph Report - cunadeitor  (2026-12-10)

## Corpus Check
- 25 files · ~20,571 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 421 nodes · 856 edges · 15 communities (13 shown, 2 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 18 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `94ac66fa`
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
- feed.py
- obj
- memoria.py
- test_feed.py
- test_legislatura.py

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 38 edges
2. `main()` - 26 edges
3. `T` - 23 edges
4. `leer()` - 21 edges
5. `main()` - 17 edges
6. `Datos` - 14 edges
7. `guardar()` - 14 edges
8. `Feed` - 13 edges
9. `recoger()` - 12 edges
10. `contraste_actual()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 5: Territorio y difusión` --references--> `dato_actual()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py
- `url_indicador()` --calls--> `slug()`  [EXTRACTED]
  feed.py → legislatura.py

## Import Cycles
- None detected.

## Communities (15 total, 2 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.10
Nodes (22): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), fusionar(), generar() (+14 more)

### Community 2 - "json"
Cohesion: 0.09
Nodes (18): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+10 more)

### Community 3 - "Plan de Cuñadeitor"
Cohesion: 0.12
Nodes (16): gobierno(), 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones (+8 more)

### Community 4 - "diario.yml"
Cohesion: 0.04
Nodes (38): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, concurrency (+30 more)

### Community 6 - "test_memoria.py"
Cohesion: 0.13
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 8 - "Datos"
Cohesion: 0.11
Nodes (8): cand(), cifra(), Datos, falso(), Filtro, Pagina, respuesta(), resumen()

### Community 9 - "legislatura.py"
Cohesion: 0.07
Nodes (47): call_tool(), balance_territorial(), balance_territorio(), balance_territorios(), base_indicador(), bloque_territorios(), cambio(), cis() (+39 more)

### Community 10 - "feed.py"
Cohesion: 0.21
Nodes (12): entrada(), entradas(), entradas_novedades(), entradas_records(), entradas_revisiones(), entradas_titulares(), lista(), main() (+4 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.14
Nodes (21): cargar_copias(), completar(), fijar(), guardar(), leer(), motivo(), cambio_entre_ediciones(), decimales() (+13 more)

### Community 13 - "test_feed.py"
Cohesion: 0.25
Nodes (4): dato(), escribir(), Feed, montar()

### Community 14 - "test_legislatura.py"
Cohesion: 0.10
Nodes (6): render_csv(), render_historico_csv(), Enlaces, Salida, Territorios, Xvi

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Plan de Cuñadeitor` connect `Plan de Cuñadeitor` to `diario.yml`?**
  _High betweenness centrality (0.217) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09615384615384616 - nodes in this community are weakly interconnected._
- **Why does `contraste_actual()` connect `verificar.py` to `Plan de Cuñadeitor`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `7. Verificación de declaraciones` connect `Plan de Cuñadeitor` to `verificar.py`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.09358974358974359 - nodes in this community are weakly interconnected._