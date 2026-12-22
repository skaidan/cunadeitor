# Graph Report - cunadeitor  (2026-12-22)

## Corpus Check
- 56 files · ~83,100 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1705 nodes · 4130 edges · 81 communities (59 shown, 22 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 150 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `01429d20`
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
- votaciones.py
- test_feed.py
- Territorios
- test_oficial.py
- FeedTerritorios
- test_informes.py
- entrada
- bloque_semana
- leer
- num
- test_calendario.py
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- metodologia.py
- Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- oficial.py
- test_erratas.py
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- Informes
- bolsillo.py
- Recogida
- estado.py
- calendario.py
- Validacion
- pub
- afondo.py
- generar
- steps
- ids_territoriales
- pagina.py
- promesas.py
- Contraste
- Estado
- erratas.py
- Rpc
- fecha_es
- alimenta
- Cuñadeitor
- test_memoria.py
- unittest
- contrato.yml
- Parametros
- Enlaces
- test_legislatura.py
- CLAUDE.md
- Xvi
- steps
- Desgloses
- permissions
- Plan de Cuñadeitor
- Preparar
- on
- call_tool
- Metodologia

## God Nodes (most connected - your core abstractions)
1. `leer()` - 65 edges
2. `call_tool()` - 64 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `guardar()` - 32 edges
6. `exigir()` - 32 edges
7. `T` - 30 edges
8. `falso()` - 30 edges
9. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
10. `Revision` - 28 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `Cuñadeitor` --references--> `Plantilla`  [INFERRED]
  CLAUDE.md → pagina.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (81 total, 22 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.08
Nodes (26): anotar(), aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), fusionar() (+18 more)

### Community 2 - "json"
Cohesion: 0.17
Nodes (10): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+2 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.14
Nodes (14): etiqueta(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios() (+6 more)

### Community 4 - "municipios.py"
Cohesion: 0.15
Nodes (9): abreviar(), dato(), expandir(), ficha(), fichas(), fetch(), lista_municipios(), miles() (+1 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.07
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "legislatura.py"
Cohesion: 0.05
Nodes (50): balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cambio_dispersion(), cis(), cis_base(), con_atom() (+42 more)

### Community 10 - "feed.py"
Cohesion: 0.09
Nodes (23): novedades(), por_clave(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_gobierno(), entradas_informes() (+15 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "votaciones.py"
Cohesion: 0.11
Nodes (28): fecha_corta(), balance(), cargar_dias(), celda(), cierre_xv(), contar(), dias_guardados(), entero() (+20 more)

### Community 13 - "test_feed.py"
Cohesion: 0.19
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.18
Nodes (6): Boe, a_medias(), dia(), disp(), falso(), Main

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.21
Nodes (7): Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida, respuesta()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "bloque_semana"
Cohesion: 0.25
Nodes (3): bloque_semana(), semana_de(), Portada

### Community 20 - "leer"
Cohesion: 0.15
Nodes (17): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), indice_votaciones(), main() (+9 more)

### Community 21 - "num"
Cohesion: 0.13
Nodes (32): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+24 more)

### Community 23 - "desgloses.py"
Cohesion: 0.36
Nodes (6): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo()

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.16
Nodes (12): balance_territorio(), cambio(), filas(), interanual(), redondear(), subperiodo(), tipo_interanual(), un_ano_antes() (+4 more)

### Community 25 - "re"
Cohesion: 0.17
Nodes (12): clave_semana(), contenido_semana(), contexto(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main() (+4 more)

### Community 27 - "contrato.py"
Cohesion: 0.07
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "metodologia.py"
Cohesion: 0.16
Nodes (19): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+11 more)

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "oficial.py"
Cohesion: 0.07
Nodes (27): concurrency, cancel-in-progress, group, env, TZ, name, cambio_entre_ediciones(), decimales() (+19 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.10
Nodes (8): Base, destino(), errata(), Integraciones, Pagina, Pies, Validar, destino()

### Community 36 - "test_buscador.py"
Cohesion: 0.16
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 43 - "bolsillo.py"
Cohesion: 0.07
Nodes (33): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+25 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.11
Nodes (19): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+11 more)

### Community 46 - "calendario.py"
Cohesion: 0.06
Nodes (30): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fecha_es(), fila() (+22 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "pub"
Cohesion: 0.24
Nodes (4): Base, Pagina, pub(), Semanas

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (24): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+16 more)

### Community 50 - "generar"
Cohesion: 0.29
Nodes (4): filas_csv(), generar(), pagina(), render_indice()

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "ids_territoriales"
Cohesion: 0.25
Nodes (7): gobierno(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

### Community 53 - "pagina.py"
Cohesion: 0.14
Nodes (10): abrir(), cerrar(), contraste(), hoy_madrid(), luminancia(), menu(), plantilla(), preparar() (+2 more)

### Community 54 - "promesas.py"
Cohesion: 0.16
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "erratas.py"
Cohesion: 0.23
Nodes (9): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar() (+1 more)

### Community 59 - "fecha_es"
Cohesion: 0.21
Nodes (10): entradas_boe(), entradas_parametros(), clasificar(), diferencias(), enlace(), fecha_es(), item(), parametros_por_clave() (+2 more)

### Community 61 - "alimenta"
Cohesion: 0.25
Nodes (3): alimenta(), smi_en(), AtadoAlCodigo

### Community 62 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 63 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 65 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 68 - "test_legislatura.py"
Cohesion: 0.21
Nodes (5): render_csv_filas(), render_historico_csv(), render_csv(), Enlaces, Salida

### Community 71 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 73 - "permissions"
Cohesion: 0.50
Nodes (4): permissions, contents, id-token, pages

### Community 74 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 76 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 77 - "call_tool"
Cohesion: 0.10
Nodes (14): pedir(), call_tool(), consultar_base(), contexto_xv(), pedir(), escanos(), iniciativas_aprobadas(), n_leyes() (+6 more)

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `leer`, `json`, `feed_territorios.py`, `oficial.py`, `legislatura.py`, `feed.py`, `bolsillo.py`, `votaciones.py`, `call_tool`, `calendario.py`, `estado.py`, `afondo.py`, `promesas.py`, `re`, `fecha_es`, `metodologia.py`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.08478513356562137 - nodes in this community are weakly interconnected._
- **Why does `Paginas` connect `Paginas` to `test_afondo.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._
- **Should `T` be split into smaller, more focused modules?**
  _Cohesion score 0.05585106382978723 - nodes in this community are weakly interconnected._