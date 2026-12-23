# Graph Report - cunadeitor  (2026-12-23)

## Corpus Check
- 67 files · ~107,384 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 2175 nodes · 5314 edges · 95 communities (70 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 167 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `91b57fbc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verificar.py
- titulares.py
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
- luz.py
- json
- .correr
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- call_tool
- Recogida
- exigir
- Recogida
- test_afondo.py
- informes.py
- test_erratas.py
- Revision
- leer
- falso
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- presupuestos.py
- num
- Recogida
- render_vivienda
- calendario.py
- Validacion
- pub
- guardar
- contratos.py
- steps
- pagina.py
- .correr
- diario.yml
- erratas.py
- Estado
- guardar
- Rpc
- oficial.py
- test_buscador.py
- html
- europeo.py
- copia
- feed.py
- presidentes.py
- bolsillo.py
- RevisionBase
- main
- Plan de Cuñadeitor
- Xvi
- fecha_corta
- Desgloses
- desgloses.py
- exigir
- main
- Categorias
- render_indicador
- Periodo
- Metodologia
- recoger_xvi
- Contraste
- Preparar
- Salida
- re
- on
- io
- Previsiones
- .tramo
- afondo.py
- cambios_de_ejercicio
- Paginas
- union_horas

## God Nodes (most connected - your core abstractions)
1. `leer()` - 85 edges
2. `call_tool()` - 75 edges
3. `guardar()` - 44 edges
4. `motivo()` - 37 edges
5. `main()` - 35 edges
6. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 33 edges
7. `Recogida` - 32 edges
8. `exigir()` - 32 edges
9. `T` - 30 edges
10. `falso()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `puntuacion_cifras()`  [INFERRED]
  PLAN.md → titulares.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Cuñadeitor` --references--> `alimenta()`  [INFERRED]
  CLAUDE.md → bolsillo.py

## Import Cycles
- None detected.

## Communities (95 total, 25 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.06
Nodes (39): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+31 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.13
Nodes (24): balance(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir(), fecha_es() (+16 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.14
Nodes (14): render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios() (+6 more)

### Community 4 - "municipios.py"
Cohesion: 0.10
Nodes (18): con_atom(), subperiodo(), texto_recuento(), abreviar(), dato(), expandir(), ficha(), fichas() (+10 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.23
Nodes (3): dato(), escribir(), Semanal

### Community 8 - "Datos"
Cohesion: 0.06
Nodes (11): cand(), cifra(), Datos, falso(), falso(), noticias(), falso(), Filtro (+3 more)

### Community 9 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 10 - "feed.py"
Cohesion: 0.07
Nodes (35): novedades(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_boe(), entradas_bolsillo(), entradas_contratos() (+27 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "alimenta"
Cohesion: 0.25
Nodes (3): alimenta(), smi_en(), AtadoAlCodigo

### Community 13 - "test_feed.py"
Cohesion: 0.19
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.12
Nodes (9): Boe, a_medias(), Clasificar, dia(), disp(), falso(), Main, Parametros (+1 more)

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

### Community 21 - "luz.py"
Cohesion: 0.14
Nodes (13): claves(), copias(), dias_hasta(), exigir(), generar(), main(), numero(), pedir() (+5 more)

### Community 22 - "json"
Cohesion: 0.13
Nodes (13): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+5 more)

### Community 23 - ".correr"
Cohesion: 0.11
Nodes (7): Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.10
Nodes (19): balance_territorio(), cambio(), diferencia(), filas(), gobierno(), historico(), interanual(), redondear() (+11 more)

### Community 25 - "re"
Cohesion: 0.15
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.07
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "call_tool"
Cohesion: 0.09
Nodes (25): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+17 more)

### Community 29 - "Recogida"
Cohesion: 0.10
Nodes (6): Pagina, dia(), Recogida, resp(), Servidor, Validar

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.10
Nodes (9): consumo(), falso(), Feed, FeedInversion, inversion(), par(), poblacion(), zonas() (+1 more)

### Community 33 - "informes.py"
Cohesion: 0.10
Nodes (17): pedir(), fotos(), main(), ventanas(), acumular(), cargar_publicados(), exigir(), fecha_madrid() (+9 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.23
Nodes (14): construir(), indice_areas(), indice_erratas(), indice_europeo(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presidentes() (+6 more)

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "presupuestos.py"
Cohesion: 0.06
Nodes (45): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+37 more)

### Community 43 - "num"
Cohesion: 0.15
Nodes (28): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+20 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "render_vivienda"
Cohesion: 0.16
Nodes (17): aviso_fallo(), desde_cuando(), euros(), fecha_o(), nota_cotejo(), por_clave(), render(), render_comunidades() (+9 more)

### Community 46 - "calendario.py"
Cohesion: 0.12
Nodes (15): enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fila(), nota_habitual(), paginas_de(), paginas_de_publicacion(), proximos_de() (+7 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (5): Validacion, corta(), repetir(), ponla(), m()

### Community 48 - "pub"
Cohesion: 0.09
Nodes (10): bloque_semana(), semana_de(), Base, Informes, Pagina, PaginasDe, Portada, prox() (+2 more)

### Community 49 - "guardar"
Cohesion: 0.12
Nodes (20): intentar(), cargar_copias(), completar(), fijar(), motivo(), cambio_entre_ediciones(), decimales(), fmt() (+12 more)

### Community 50 - "contratos.py"
Cohesion: 0.23
Nodes (12): enlace(), fecha_es(), firmado(), mes_final(), n(), nota(), render(), reparto() (+4 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "pagina.py"
Cohesion: 0.15
Nodes (8): contraste(), hoy_madrid(), luminancia(), menu(), preparar(), _scope_fila(), _tablas(), HoyMadrid

### Community 53 - ".correr"
Cohesion: 0.10
Nodes (11): E(), Base, Integracion, Mcp, Pagina, partido(), Recuento, Resumen (+3 more)

### Community 54 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 55 - "erratas.py"
Cohesion: 0.27
Nodes (6): cargar(), cuando(), main(), render(), render_errata(), validar()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.19
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.14
Nodes (11): compactar(), item(), main(), normalizar_parametros(), parametros_por_clave(), pedir_dia(), recoger_boe(), recoger_parametros() (+3 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 61 - "html"
Cohesion: 0.09
Nodes (16): agrupar(), clave(), datos_municipios(), datos_territorios(), duplicados_de(), enlace(), escribir_json(), render() (+8 more)

### Community 62 - "europeo.py"
Cohesion: 0.12
Nodes (22): ancla(), cargar_dias(), dias_guardados(), escribir(), fecha_es(), ficha(), main(), meses() (+14 more)

### Community 64 - "feed.py"
Cohesion: 0.18
Nodes (3): Enlaces, Salida, Metodologia

### Community 65 - "presidentes.py"
Cohesion: 0.20
Nodes (12): sin_textos(), tabla(), cambios_de_lista(), copias(), enlace_indicador(), lista_de(), main(), periodo() (+4 more)

### Community 66 - "bolsillo.py"
Cohesion: 0.10
Nodes (22): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), es_num() (+14 more)

### Community 68 - "main"
Cohesion: 0.14
Nodes (14): contexto_xv(), pedir(), ids_territoriales(), recoger(), main(), nombres_territorios(), novedades(), render_index() (+6 more)

### Community 69 - "Plan de Cuñadeitor"
Cohesion: 0.04
Nodes (36): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, concurrency (+28 more)

### Community 71 - "fecha_corta"
Cohesion: 0.24
Nodes (12): fecha_corta(), dm(), escala(), grafica(), grafica_diaria(), grafica_horas(), leyenda(), num() (+4 more)

### Community 73 - "desgloses.py"
Cohesion: 0.15
Nodes (10): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+2 more)

### Community 74 - "exigir"
Cohesion: 0.14
Nodes (11): comprobar_clave(), exigir(), guardable(), RespuestaInvalida, validar(), validar_resumen(), validar_votaciones(), votacion() (+3 more)

### Community 75 - "main"
Cohesion: 0.20
Nodes (6): cargar_informes(), contexto(), dia_mes(), main(), semanas(), ultima_copia()

### Community 77 - "render_indicador"
Cohesion: 0.20
Nodes (7): decimales_interanual(), nota_revision(), num_es(), num_u(), render_area(), render_indicador(), texto_interanual()

### Community 80 - "recoger_xvi"
Cohesion: 0.29
Nodes (4): cargar_dias(), main(), recoger_xvi(), votaciones_xvi()

### Community 85 - "re"
Cohesion: 0.13
Nodes (5): un_ano_antes(), destino(), Pies, destino(), Enlaces

### Community 86 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 88 - "io"
Cohesion: 0.53
Nodes (4): render_csv(), render_csv_filas(), render_historico_csv(), render_csv()

### Community 91 - "afondo.py"
Cohesion: 0.10
Nodes (21): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+13 more)

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Datos` connect `Datos` to `feed.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `Paginas` connect `Paginas` to `test_afondo.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06001984126984127 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `titulares.py` to `recoger_xvi`, `feed_territorios.py`, `feed.py`, `luz.py`, `call_tool`, `informes.py`, `leer`, `presupuestos.py`, `calendario.py`, `guardar`, `contratos.py`, `guardar`, `oficial.py`, `europeo.py`, `feed.py`, `presidentes.py`, `bolsillo.py`, `main`, `main`, `recoger_xvi`, `afondo.py`, `cambios_de_ejercicio`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.12878787878787878 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._