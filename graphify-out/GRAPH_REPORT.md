# Graph Report - cunadeitor  (2026-12-14)

## Corpus Check
- 41 files · ~52,425 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 960 nodes · 2271 edges · 44 communities (35 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 65 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `353067bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
- feed_territorios.py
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
- oficial.py
- buscador.py
- promesas.py
- correlacion_anual
- desgloses.py
- test_legislatura.py
- re
- Municipios
- steps
- metodologia.py
- Plan de Cuñadeitor
- bolsillo.py
- Recogida
- municipios.py
- 8. Hoja de ruta
- Desgloses
- Xvi
- test_buscador.py
- leer
- tempfile
- Previsiones
- ficha
- Salida
- Pagina
- render_europa

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 56 edges
2. `leer()` - 49 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `falso()` - 30 edges
6. `T` - 27 edges
7. `guardar()` - 24 edges
8. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 21 edges
9. `Semanal` - 21 edges
10. `recoger()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `hogares()`  [INFERRED]
  PLAN.md → test_bolsillo.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `sparkline()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (44 total, 9 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.07
Nodes (23): destino(), Enlaces, Metodologia, Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple() (+15 more)

### Community 1 - "titulares.py"
Cohesion: 0.09
Nodes (25): estado_titulares(), aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), fusionar() (+17 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.21
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+1 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): etiqueta(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "valoracion"
Cohesion: 0.16
Nodes (12): balance_territorio(), cambio(), filas(), interanual(), redondear(), subperiodo(), tipo_interanual(), un_ano_antes() (+4 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.10
Nodes (9): cand(), cifra(), Datos, falso(), falso(), Filtro, Pagina, respuesta() (+1 more)

### Community 9 - "legislatura.py"
Cohesion: 0.11
Nodes (22): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+14 more)

### Community 10 - "feed.py"
Cohesion: 0.12
Nodes (20): contexto(), entrada(), entradas(), entradas_boe(), entradas_bolsillo(), entradas_gobierno(), entradas_novedades(), entradas_records() (+12 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.07
Nodes (33): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+25 more)

### Community 13 - "test_feed.py"
Cohesion: 0.18
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "estado.py"
Cohesion: 0.10
Nodes (13): actualizar_mcp(), al_dia(), copias_diarias(), main(), render(), render_bloques(), render_copias(), render_mcp() (+5 more)

### Community 18 - "main"
Cohesion: 0.16
Nodes (13): decimales_interanual(), historico(), main(), recorte(), render_area(), render_index(), render_indicador(), render_novedades() (+5 more)

### Community 19 - "oficial.py"
Cohesion: 0.11
Nodes (19): entradas_parametros(), cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace(), fecha_es() (+11 more)

### Community 20 - "buscador.py"
Cohesion: 0.16
Nodes (18): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+10 more)

### Community 21 - "promesas.py"
Cohesion: 0.16
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.26
Nodes (7): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), sparkline()

### Community 24 - "test_legislatura.py"
Cohesion: 0.33
Nodes (5): render_csv(), render_csv_filas(), render_historico_csv(), render_csv(), Enlaces

### Community 25 - "re"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 28 - "metodologia.py"
Cohesion: 0.18
Nodes (15): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_base() (+7 more)

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.09
Nodes (16): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026) (+8 more)

### Community 30 - "bolsillo.py"
Cohesion: 0.07
Nodes (44): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), cotejar_cuota(), cotejar_piso(), cuota(), desde_cuando() (+36 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "municipios.py"
Cohesion: 0.15
Nodes (11): con_atom(), dato(), expandir(), filas_csv(), generar(), lista_municipios(), miles(), pagina() (+3 more)

### Community 33 - "8. Hoja de ruta"
Cohesion: 0.15
Nodes (11): dato_actual(), gobierno(), ids_territoriales(), recoger(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026) (+3 more)

### Community 36 - "test_buscador.py"
Cohesion: 0.26
Nodes (5): Anclas, escribir(), Indice, montar(), terr()

### Community 37 - "leer"
Cohesion: 0.31
Nodes (7): copias_bolsillo(), guardar_si_cambia(), main(), anotar(), fijar(), guardar(), leer()

### Community 38 - "tempfile"
Cohesion: 0.19
Nodes (4): copia(), Paginas, Revisiones, Salida

### Community 40 - "ficha"
Cohesion: 0.29
Nodes (4): abreviar(), ficha(), fichas(), fetch()

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `call_tool()` connect `legislatura.py` to `municipios.py`, `8. Hoja de ruta`, `cunadeitor.py`, `titulares.py`, `verificar.py`, `ficha`, `memoria.py`, `estado.py`, `oficial.py`, `promesas.py`, `desgloses.py`, `bolsillo.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06623376623376623 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `test_legislatura.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08780487804878048 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `titulares.py`, `cunadeitor.py`, `feed_territorios.py`, `legislatura.py`, `feed.py`, `memoria.py`, `estado.py`, `main`, `oficial.py`, `buscador.py`, `promesas.py`, `metodologia.py`, `bolsillo.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._