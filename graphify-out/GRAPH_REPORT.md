# Graph Report - cunadeitor  (2026-12-22)

## Corpus Check
- 62 files · ~93,024 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1941 nodes · 4759 edges · 80 communities (59 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 154 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8ff93a26`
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
- .correr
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
- .test_minimos_razonables_en_lugar_de_recuentos_exactos
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- guardar
- bolsillo.py
- Recogida
- estado.py
- calendario.py
- Validacion
- pub
- afondo.py
- contratos.py
- steps
- Periodo
- pagina.py
- diario.yml
- erratas.py
- Estado
- guardar
- Rpc
- oficial.py
- test_buscador.py
- Clasificar
- test_memoria.py
- datetime
- presidentes.py
- re
- CLAUDE.md
- contrato.yml
- Xvi
- steps
- Desgloses
- Plan de Cuñadeitor
- Cuñadeitor
- legislatura.py
- Contraste
- Metodologia
- test_pagina.py
- Salida

## God Nodes (most connected - your core abstractions)
1. `leer()` - 77 edges
2. `call_tool()` - 70 edges
3. `guardar()` - 38 edges
4. `main()` - 35 edges
5. `Recogida` - 32 edges
6. `exigir()` - 32 edges
7. `motivo()` - 32 edges
8. `T` - 30 edges
9. `falso()` - 30 edges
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

## Communities (80 total, 21 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (20): aplanar(), candidatos_nuevos(), extraer(), fusionar(), id_titular(), ids_repetidos(), main(), pedir() (+12 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.11
Nodes (28): fecha_corta(), balance(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir() (+20 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.11
Nodes (18): render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios() (+10 more)

### Community 4 - "municipios.py"
Cohesion: 0.08
Nodes (22): con_atom(), render_index(), render_sin_base(), render_sin_base_definitiva(), render_territorio(), subperiodo(), texto_recuento(), abreviar() (+14 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.23
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.07
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 10 - "feed.py"
Cohesion: 0.07
Nodes (31): novedades(), contenido_semana(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_contratos() (+23 more)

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
Cohesion: 0.13
Nodes (8): Boe, a_medias(), dia(), disp(), falso(), Main, Parametros, parametros()

### Community 16 - "FeedTerritorios"
Cohesion: 0.30
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.21
Nodes (7): Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida, respuesta()

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "test_presupuestos.py"
Cohesion: 0.10
Nodes (11): Base, Diferencia, Mcp, Pagina, partida(), Recogida, raro(), respuesta() (+3 more)

### Community 20 - "test_contratos.py"
Cohesion: 0.12
Nodes (8): Base, Contrato, Feed, Mcp, Pagina, Recogida, reparto(), respuesta()

### Community 21 - "num"
Cohesion: 0.16
Nodes (30): euros_m(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc(), render_poblacion() (+22 more)

### Community 22 - "cunadeitor.py"
Cohesion: 0.13
Nodes (13): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+5 more)

### Community 23 - ".correr"
Cohesion: 0.10
Nodes (8): entradas_presidentes(), Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.13
Nodes (16): balance_territorio(), cambio(), filas(), gobierno(), interanual(), redondear(), tipo_interanual(), valoracion() (+8 more)

### Community 25 - "re"
Cohesion: 0.21
Nodes (9): clave_semana(), rango_semana(), semanas(), fechas_es(), main(), proximas(), relativo(), render_indice() (+1 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "metodologia.py"
Cohesion: 0.05
Nodes (45): ingredientes(), ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render() (+37 more)

### Community 30 - "exigir"
Cohesion: 0.23
Nodes (33): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+25 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (9): consumo(), falso(), Feed, FeedInversion, inversion(), par(), poblacion(), zonas() (+1 more)

### Community 33 - "memoria.py"
Cohesion: 0.12
Nodes (18): cargar_copias(), completar(), fijar(), _mismo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia() (+10 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.15
Nodes (22): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presidentes(), indice_presupuestos(), indice_territorios() (+14 more)

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "guardar"
Cohesion: 0.15
Nodes (15): intentar(), main(), mes_final(), acumular(), exigir(), filtrar(), main(), organismo_ok() (+7 more)

### Community 43 - "bolsillo.py"
Cohesion: 0.07
Nodes (32): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+24 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.18
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "calendario.py"
Cohesion: 0.08
Nodes (23): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fecha_es(), fila() (+15 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (5): Validacion, corta(), repetir(), ponla(), m()

### Community 48 - "pub"
Cohesion: 0.09
Nodes (10): bloque_semana(), semana_de(), Base, Informes, Pagina, PaginasDe, Portada, prox() (+2 more)

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (25): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), fila_periodo(), guardar_dato() (+17 more)

### Community 50 - "contratos.py"
Cohesion: 0.21
Nodes (14): enlace(), fecha_es(), firmado(), fotos(), n(), nota(), render(), reparto() (+6 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 53 - "pagina.py"
Cohesion: 0.15
Nodes (8): contraste(), hoy_madrid(), luminancia(), menu(), preparar(), _scope_fila(), _tablas(), HoyMadrid

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 55 - "erratas.py"
Cohesion: 0.24
Nodes (8): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.19
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.11
Nodes (18): entradas_boe(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), fecha_es(), guardar_si_cambia() (+10 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.16
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 63 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 65 - "presidentes.py"
Cohesion: 0.12
Nodes (18): comprobar_clave(), exigir(), guardable(), RespuestaInvalida, sin_textos(), validar(), cambios_de_lista(), columnas_de() (+10 more)

### Community 67 - "re"
Cohesion: 0.14
Nodes (5): un_ano_antes(), destino(), Pies, destino(), Enlaces

### Community 69 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 71 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 74 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 75 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 77 - "legislatura.py"
Cohesion: 0.05
Nodes (52): call_tool(), codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), balance_territorial() (+44 more)

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `call_tool()` connect `legislatura.py` to `datetime`, `memoria.py`, `presidentes.py`, `leer`, `municipios.py`, `verificar.py`, `recoger_xvi`, `guardar`, `bolsillo.py`, `estado.py`, `afondo.py`, `contratos.py`, `cunadeitor.py`, `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)`, `guardar`, `oficial.py`, `metodologia.py`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `datetime`, `memoria.py`, `presidentes.py`, `feed_territorios.py`, `leer`, `recoger_xvi`, `guardar`, `bolsillo.py`, `feed.py`, `estado.py`, `calendario.py`, `legislatura.py`, `afondo.py`, `contratos.py`, `guardar`, `oficial.py`, `metodologia.py`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Territorios` connect `Territorios` to `datetime`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11201079622132254 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10752688172043011 - nodes in this community are weakly interconnected._