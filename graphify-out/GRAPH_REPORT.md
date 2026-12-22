# Graph Report - cunadeitor  (2026-12-22)

## Corpus Check
- 60 files · ~89,823 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1871 nodes · 4547 edges · 85 communities (62 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 153 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e4fbda47`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- leer
- recoger_xvi
- feed_territorios.py
- municipios.py
- T
- Semanal
- README.md
- Datos
- correlacion_anual
- feed.py
- obj
- alimenta
- test_feed.py
- Territorios
- test_oficial.py
- FeedTerritorios
- test_informes.py
- entrada
- test_presupuestos.py
- test_contratos.py
- num
- cunadeitor.py
- html
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- metodologia.py
- Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- memoria.py
- test_erratas.py
- Revision
- leer
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- metodologia.py
- bolsillo.py
- Recogida
- estado.py
- calendario.py
- Validacion
- pub
- afondo.py
- contratos.py
- steps
- main
- pagina.py
- diario.yml
- erratas.py
- Estado
- guardar
- Rpc
- oficial.py
- test_buscador.py
- bloque_semana
- test_memoria.py
- test_calendario.py
- validar
- Informes
- test_erratas.py
- CLAUDE.md
- contrato.yml
- Xvi
- steps
- Desgloses
- 8. Hoja de ruta
- Plan de Cuñadeitor
- Cuñadeitor
- render_europa
- call_tool
- Contraste
- Metodologia
- Preparar
- test_metodologia.py
- Salida

## God Nodes (most connected - your core abstractions)
1. `leer()` - 73 edges
2. `call_tool()` - 68 edges
3. `guardar()` - 36 edges
4. `main()` - 35 edges
5. `Recogida` - 32 edges
6. `exigir()` - 32 edges
7. `T` - 30 edges
8. `falso()` - 30 edges
9. `motivo()` - 30 edges
10. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `contenido_semana()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (85 total, 23 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (19): aplanar(), candidatos_nuevos(), fusionar(), id_titular(), ids_repetidos(), main(), pedir(), pedir_medios() (+11 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.12
Nodes (27): balance(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir(), fecha_es() (+19 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): etiqueta(), lista(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.09
Nodes (20): con_atom(), render_csv(), render_csv_filas(), render_historico_csv(), abreviar(), dato(), expandir(), ficha() (+12 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.07
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 10 - "feed.py"
Cohesion: 0.08
Nodes (24): novedades(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_contratos(), entradas_gobierno(), entradas_informes() (+16 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "alimenta"
Cohesion: 0.25
Nodes (3): alimenta(), smi_en(), AtadoAlCodigo

### Community 13 - "test_feed.py"
Cohesion: 0.20
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

### Community 16 - "FeedTerritorios"
Cohesion: 0.29
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.21
Nodes (7): Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida, respuesta()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "test_presupuestos.py"
Cohesion: 0.11
Nodes (11): Base, Diferencia, Mcp, Pagina, partida(), Recogida, raro(), respuesta() (+3 more)

### Community 20 - "test_contratos.py"
Cohesion: 0.10
Nodes (9): Base, Contrato, Feed, Mcp, Pagina, Periodo, Recogida, reparto() (+1 more)

### Community 21 - "num"
Cohesion: 0.16
Nodes (28): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+20 more)

### Community 22 - "cunadeitor.py"
Cohesion: 0.17
Nodes (10): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+2 more)

### Community 23 - "html"
Cohesion: 0.23
Nodes (8): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), sparkline(), Fase 5: Territorio y difusión

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.12
Nodes (15): balance_territorio(), cambio(), decimales_interanual(), filas(), historico(), interanual(), redondear(), subperiodo() (+7 more)

### Community 25 - "re"
Cohesion: 0.15
Nodes (13): pedir(), clave_semana(), contenido_semana(), contexto(), entradas_semanales(), rango_semana(), semanas(), fechas_es() (+5 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "metodologia.py"
Cohesion: 0.10
Nodes (21): anotar(), aplanar(), celda_importe(), claves(), diferencia(), exigir(), fecha_es(), firmado() (+13 more)

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "memoria.py"
Cohesion: 0.17
Nodes (15): cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones(), render_encuestas(), render_index() (+7 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.11
Nodes (7): Base, destino(), errata(), Integraciones, Pagina, Pies, Validar

### Community 36 - "leer"
Cohesion: 0.12
Nodes (22): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presupuestos(), indice_territorios(), indice_votaciones() (+14 more)

### Community 37 - ".test_poblacion_de_trimestres_distintos_muestra_cada_periodo"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.10
Nodes (4): auditar(), Auditor, Metodologia, Paginas

### Community 42 - "metodologia.py"
Cohesion: 0.14
Nodes (21): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+13 more)

### Community 43 - "bolsillo.py"
Cohesion: 0.07
Nodes (35): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+27 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.18
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "calendario.py"
Cohesion: 0.06
Nodes (32): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fecha_es(), fila() (+24 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "pub"
Cohesion: 0.24
Nodes (4): Base, Pagina, pub(), Semanas

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (26): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+18 more)

### Community 50 - "contratos.py"
Cohesion: 0.17
Nodes (16): enlace(), fecha_es(), firmado(), fotos(), main(), mes_final(), n(), render() (+8 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "main"
Cohesion: 0.14
Nodes (19): contexto_xv(), pedir(), filas_csv_territorio(), generar_territorios(), ids_territoriales(), recoger(), main(), nombres_territorios() (+11 more)

### Community 53 - "pagina.py"
Cohesion: 0.14
Nodes (10): abrir(), cerrar(), contraste(), hoy_madrid(), luminancia(), menu(), plantilla(), preparar() (+2 more)

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 55 - "erratas.py"
Cohesion: 0.21
Nodes (9): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar() (+1 more)

### Community 56 - "Estado"
Cohesion: 0.14
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.12
Nodes (15): intentar(), completar(), fijar(), guardar(), motivo(), recoger_boe(), cargar(), estado() (+7 more)

### Community 59 - "oficial.py"
Cohesion: 0.12
Nodes (18): entradas_boe(), entradas_parametros(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), fecha_es() (+10 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 62 - "bloque_semana"
Cohesion: 0.25
Nodes (3): bloque_semana(), semana_de(), Portada

### Community 63 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 65 - "validar"
Cohesion: 0.25
Nodes (5): comprobar_clave(), exigir(), guardable(), RespuestaInvalida, validar()

### Community 69 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 71 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 73 - "8. Hoja de ruta"
Cohesion: 0.25
Nodes (7): gobierno(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

### Community 74 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 75 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 77 - "call_tool"
Cohesion: 0.08
Nodes (29): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+21 more)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `leer()` connect `leer` to `memoria.py`, `leer`, `feed_territorios.py`, `recoger_xvi`, `metodologia.py`, `bolsillo.py`, `feed.py`, `estado.py`, `calendario.py`, `call_tool`, `afondo.py`, `contratos.py`, `main`, `cunadeitor.py`, `re`, `oficial.py`, `metodologia.py`, `guardar`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `municipios.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.0928030303030303 - nodes in this community are weakly interconnected._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11522048364153627 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
- **Should `municipios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08888888888888889 - nodes in this community are weakly interconnected._