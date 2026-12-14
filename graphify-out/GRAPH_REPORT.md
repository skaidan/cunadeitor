# Graph Report - cunadeitor  (2026-12-14)

## Corpus Check
- 43 files · ~63,179 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1169 nodes · 2901 edges · 57 communities (44 shown, 13 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 116 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `88bef441`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
- cunadeitor.py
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
- generar_territorios
- oficial.py
- buscador.py
- promesas.py
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- steps
- metodologia.py
- Plan de Cuñadeitor
- bolsillo.py
- Recogida
- test_afondo.py
- entradas_records
- Desgloses
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- test_memoria.py
- Paginas
- afondo.py
- Salida
- Pagina
- exigir
- Recogida
- Xvi
- estado.py
- Validacion
- periodo_es
- afondo.py
- diario.yml
- test_metodologia.py
- entradas_novedades
- Paginas
- on
- render_boe

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 58 edges
2. `leer()` - 54 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `falso()` - 30 edges
7. `Revision` - 28 edges
8. `T` - 27 edges
9. `guardar()` - 27 edges
10. `num()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `aviso()`  [INFERRED]
  PLAN.md → afondo.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `render()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `revisiones()`  [INFERRED]
  PLAN.md → memoria.py

## Import Cycles
- None detected.

## Communities (57 total, 13 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.09
Nodes (19): aplanar(), candidatos_nuevos(), extraer(), fusionar(), id_titular(), ids_repetidos(), main(), pedir_medios() (+11 more)

### Community 2 - "cunadeitor.py"
Cohesion: 0.20
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+1 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): main(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.09
Nodes (21): render_csv(), render_csv_filas(), render_historico_csv(), render_territorios_index(), texto_recuento(), abreviar(), dato(), expandir() (+13 more)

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
Cohesion: 0.08
Nodes (37): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+29 more)

### Community 10 - "feed.py"
Cohesion: 0.11
Nodes (21): novedades(), por_clave(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_boe(), entradas_bolsillo() (+13 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.15
Nodes (17): completar(), fijar(), motivo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main() (+9 more)

### Community 13 - "test_feed.py"
Cohesion: 0.19
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.11
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 18 - "generar_territorios"
Cohesion: 0.18
Nodes (8): cambio_dispersion(), con_atom(), filas_csv_territorio(), generar_territorios(), puesto(), render_diferencias(), render_fila_territorio(), render_territorio()

### Community 19 - "oficial.py"
Cohesion: 0.12
Nodes (17): main(), pedir(), recoger(), anotar(), guardar(), leer(), compactar(), copias_parametros() (+9 more)

### Community 20 - "buscador.py"
Cohesion: 0.30
Nodes (12): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+4 more)

### Community 21 - "promesas.py"
Cohesion: 0.15
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.20
Nodes (5): correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.16
Nodes (9): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+1 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.10
Nodes (20): balance_territorio(), cambio(), filas(), gobierno(), interanual(), redondear(), subperiodo(), tipo_interanual() (+12 more)

### Community 25 - "re"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 28 - "metodologia.py"
Cohesion: 0.14
Nodes (18): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_afondo() (+10 more)

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.09
Nodes (16): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026) (+8 more)

### Community 30 - "bolsillo.py"
Cohesion: 0.08
Nodes (26): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), desde_cuando() (+18 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "entradas_records"
Cohesion: 0.25
Nodes (5): entradas_records(), etiqueta(), items_novedades(), nombre_de(), url_indicador()

### Community 36 - "test_buscador.py"
Cohesion: 0.26
Nodes (5): Anclas, escribir(), Indice, montar(), terr()

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "test_memoria.py"
Cohesion: 0.19
Nodes (4): copia(), Previsiones, Revisiones, Salida

### Community 40 - "afondo.py"
Cohesion: 0.16
Nodes (29): euros_m(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc(), render_poblacion() (+21 more)

### Community 43 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 46 - "estado.py"
Cohesion: 0.15
Nodes (16): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+8 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "periodo_es"
Cohesion: 0.33
Nodes (9): aviso_fallo(), fecha_o(), nota_cotejo(), render(), render_comunidades(), render_hogares(), render_sueldo(), render_vida() (+1 more)

### Community 49 - "afondo.py"
Cohesion: 0.09
Nodes (24): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), fila_periodo(), guardar_dato() (+16 more)

### Community 50 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 52 - "entradas_novedades"
Cohesion: 0.40
Nodes (3): entradas_novedades(), novedades_por_copia(), novedades()

### Community 55 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09615384615384616 - nodes in this community are weakly interconnected._
- **Why does `Estacionalidad` connect `T` to `municipios.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0946969696969697 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `oficial.py` to `titulares.py`, `cunadeitor.py`, `feed_territorios.py`, `legislatura.py`, `feed.py`, `memoria.py`, `estado.py`, `afondo.py`, `buscador.py`, `promesas.py`, `metodologia.py`, `bolsillo.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._