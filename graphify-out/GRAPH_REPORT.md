# Graph Report - cunadeitor  (2026-12-14)

## Corpus Check
- 48 files · ~69,598 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1361 nodes · 3322 edges · 63 communities (49 shown, 14 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 131 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d455020d`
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
- entradas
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
- exigir
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- metodologia.py
- Plan de Cuñadeitor
- feed.py
- Recogida
- test_afondo.py
- re
- errata
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- test_memoria.py
- Paginas
- CargarCopias
- main
- Pagina
- embalses
- Recogida
- estado.py
- num
- Validacion
- Salida
- afondo.py
- bolsillo.py
- steps
- diario.yml
- promesas.py
- on
- erratas.py
- Enlaces
- legislatura.py
- Pies
- entradas_boe
- 8. Hoja de ruta
- Xvi
- Desgloses

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 58 edges
2. `leer()` - 54 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `falso()` - 30 edges
7. `Revision` - 28 edges
8. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 28 edges
9. `T` - 27 edges
10. `guardar()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `cargar_copias()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (63 total, 14 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (24): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), fusionar(), generar() (+16 more)

### Community 2 - "json"
Cohesion: 0.21
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+1 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): main(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.11
Nodes (19): render_csv(), render_csv_filas(), render_historico_csv(), texto_recuento(), abreviar(), dato(), expandir(), ficha() (+11 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.09
Nodes (9): cand(), cifra(), Datos, falso(), falso(), Filtro, Pagina, respuesta() (+1 more)

### Community 9 - "legislatura.py"
Cohesion: 0.10
Nodes (18): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), cis(), cis_base(), consultar_base(), contexto_xv() (+10 more)

### Community 10 - "entradas"
Cohesion: 0.16
Nodes (12): contexto(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_erratas(), entradas_gobierno(), entradas_parametros() (+4 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "memoria.py"
Cohesion: 0.12
Nodes (21): anotar(), cargar_copias(), completar(), fijar(), leer(), _mismo(), cambio_entre_ediciones(), decimales() (+13 more)

### Community 13 - "test_feed.py"
Cohesion: 0.19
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
Cohesion: 0.13
Nodes (14): pedir(), guardar(), motivo(), compactar(), copias_parametros(), guardar_si_cambia(), main(), normalizar_parametros() (+6 more)

### Community 20 - "buscador.py"
Cohesion: 0.33
Nodes (9): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), main(), render_pagina() (+1 more)

### Community 21 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.25
Nodes (4): correlacion_anual(), estacionalidad(), fuerza_estacional(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.16
Nodes (9): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+1 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.14
Nodes (13): balance_territorio(), cambio(), filas(), historico(), interanual(), redondear(), subperiodo(), tipo_interanual() (+5 more)

### Community 25 - "re"
Cohesion: 0.19
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "metodologia.py"
Cohesion: 0.14
Nodes (18): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_afondo() (+10 more)

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.05
Nodes (34): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, concurrency (+26 more)

### Community 30 - "feed.py"
Cohesion: 0.13
Nodes (11): novedades(), por_clave(), entradas_novedades(), entradas_records(), entradas_revisiones(), etiqueta(), items_novedades(), nombre_de() (+3 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.19
Nodes (5): consumo(), falso(), FeedInversion, inversion(), par()

### Community 34 - "errata"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "test_buscador.py"
Cohesion: 0.26
Nodes (5): Anclas, escribir(), Indice, montar(), terr()

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.14
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 41 - "main"
Cohesion: 0.15
Nodes (15): dato_actual(), ids_territoriales(), recoger(), main(), nombres_territorios(), novedades(), periodo_anterior(), render_index() (+7 more)

### Community 43 - "embalses"
Cohesion: 0.20
Nodes (3): embalses(), Feed, zonas()

### Community 45 - "estado.py"
Cohesion: 0.18
Nodes (11): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+3 more)

### Community 46 - "num"
Cohesion: 0.13
Nodes (32): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+24 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (24): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+16 more)

### Community 50 - "bolsillo.py"
Cohesion: 0.07
Nodes (34): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+26 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 53 - "promesas.py"
Cohesion: 0.16
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 54 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 55 - "erratas.py"
Cohesion: 0.27
Nodes (8): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar()

### Community 57 - "legislatura.py"
Cohesion: 0.11
Nodes (19): bloque_territorios(), cambio_dispersion(), con_atom(), decimales_interanual(), dispersion(), filas_csv_territorio(), generar_territorios(), pagina_territorio() (+11 more)

### Community 59 - "entradas_boe"
Cohesion: 0.25
Nodes (6): entradas_boe(), cargar_boe(), clasificar(), enlace(), item(), render_boe()

### Community 60 - "8. Hoja de ruta"
Cohesion: 0.25
Nodes (7): gobierno(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `main()` (e.g. with `cis_base()` and `dato_actual()`) actually correct?**
  _`main()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `Estacionalidad` connect `T` to `municipios.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.0931174089068826 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `leer`, `json`, `municipios.py`, `main`, `memoria.py`, `estado.py`, `afondo.py`, `bolsillo.py`, `oficial.py`, `promesas.py`, `desgloses.py`, `legislatura.py`, `8. Hoja de ruta`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._