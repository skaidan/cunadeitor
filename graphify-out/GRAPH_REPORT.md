# Graph Report - cunadeitor  (2026-12-14)

## Corpus Check
- 50 files · ~71,627 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1422 nodes · 3420 edges · 75 communities (53 shown, 22 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 137 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b5dee795`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- leer
- json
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
- entrada
- oficial.py
- buscador.py
- afondo.py
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- pathlib
- CLAUDE.md
- main
- Recogida
- test_afondo.py
- re
- errata
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- copia
- Paginas
- CargarCopias
- Auditor
- Pagina
- pagina.py
- Recogida
- estado.py
- texto_recuento
- Validacion
- Salida
- cargar
- bolsillo.py
- steps
- diario.yml
- promesas.py
- on
- diario.yml
- test_pagina.py
- Cuñadeitor
- steps
- guardar
- 8. Hoja de ruta
- Xvi
- Desgloses
- Previsiones
- Metodologia
- Paginas
- Plan de Cuñadeitor
- contrato.yml
- Cuñadeitor
- csv
- Contraste
- on

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 58 edges
2. `leer()` - 54 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `falso()` - 30 edges
7. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
8. `Revision` - 28 edges
9. `T` - 27 edges
10. `guardar()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `preparar()`  [INFERRED]
  PLAN.md → pagina.py
- `Cuñadeitor` --references--> `Plantilla`  [INFERRED]
  CLAUDE.md → pagina.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (75 total, 22 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (24): leer(), aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), fusionar(), generar() (+16 more)

### Community 2 - "json"
Cohesion: 0.15
Nodes (10): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+2 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): etiqueta(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.11
Nodes (16): subperiodo(), abreviar(), dato(), expandir(), ficha(), fichas(), fetch(), filas_csv() (+8 more)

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
Cohesion: 0.09
Nodes (25): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+17 more)

### Community 10 - "feed.py"
Cohesion: 0.11
Nodes (22): novedades(), por_clave(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_erratas() (+14 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.12
Nodes (20): cargar_copias(), completar(), fijar(), _mismo(), motivo(), cambio_entre_ediciones(), decimales(), fmt() (+12 more)

### Community 13 - "test_feed.py"
Cohesion: 0.20
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (14): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, entrada(), entrada_de(), herramienta() (+6 more)

### Community 19 - "oficial.py"
Cohesion: 0.14
Nodes (13): entradas_boe(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), fecha_es(), item() (+5 more)

### Community 20 - "buscador.py"
Cohesion: 0.17
Nodes (17): construir(), indice_areas(), indice_erratas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main() (+9 more)

### Community 21 - "afondo.py"
Cohesion: 0.07
Nodes (89): aviso(), aviso_fallo(), cerca(), comparacion(), detalle_zonas(), edades_contiguas(), entero(), entero_lista() (+81 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.16
Nodes (9): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+1 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.21
Nodes (10): balance_territorio(), cambio(), filas(), interanual(), redondear(), un_ano_antes(), valoracion(), valorar() (+2 more)

### Community 25 - "re"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 30 - "main"
Cohesion: 0.15
Nodes (11): dato_actual(), historico(), ids_territoriales(), recoger(), main(), novedades(), recorte(), render_novedades() (+3 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "re"
Cohesion: 0.23
Nodes (3): destino(), Pies, destino()

### Community 34 - "errata"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "test_buscador.py"
Cohesion: 0.26
Nodes (5): Anclas, escribir(), Indice, montar(), terr()

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 41 - "Auditor"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 43 - "pagina.py"
Cohesion: 0.16
Nodes (9): abrir(), cerrar(), contraste(), luminancia(), menu(), plantilla(), preparar(), _scope_fila() (+1 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.19
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "texto_recuento"
Cohesion: 0.20
Nodes (11): con_atom(), decimales_interanual(), puesto(), render_area(), render_fila_territorio(), render_index(), render_indicador(), render_sin_base() (+3 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 49 - "cargar"
Cohesion: 0.16
Nodes (9): cargar(), completar(), guardar_dato(), main(), pedir(), recoger(), render_indice(), ruta_base() (+1 more)

### Community 50 - "bolsillo.py"
Cohesion: 0.06
Nodes (41): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), es_num() (+33 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 53 - "promesas.py"
Cohesion: 0.19
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 54 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 55 - "diario.yml"
Cohesion: 0.26
Nodes (7): cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar()

### Community 58 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 59 - "guardar"
Cohesion: 0.27
Nodes (6): anotar(), guardar(), guardar_si_cambia(), main(), recoger_boe(), recoger_parametros()

### Community 60 - "8. Hoja de ruta"
Cohesion: 0.40
Nodes (5): 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

### Community 66 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 67 - "contrato.yml"
Cohesion: 0.29
Nodes (6): concurrency, cancel-in-progress, group, name, permissions, contents

### Community 68 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 69 - "csv"
Cohesion: 0.53
Nodes (4): render_csv(), render_csv_filas(), render_historico_csv(), render_csv()

### Community 72 - "on"
Cohesion: 0.50
Nodes (4): on, schedule, workflow_dispatch, cron

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `leer()` connect `leer` to `json`, `feed_territorios.py`, `legislatura.py`, `feed.py`, `memoria.py`, `estado.py`, `cargar`, `bolsillo.py`, `oficial.py`, `buscador.py`, `afondo.py`, `promesas.py`, `guardar`, `main`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.09024390243902439 - nodes in this community are weakly interconnected._
- **Why does `Estacionalidad` connect `T` to `pathlib`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._