# Graph Report - cunadeitor  (2026-12-23)

## Corpus Check
- 65 files · ~103,116 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 2096 nodes · 5141 edges · 90 communities (65 shown, 25 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 165 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a039dfb3`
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
- num
- json
- .correr
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- call_tool
- Cuñadeitor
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
- recoger
- Recogida
- estado.py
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
- CLAUDE.md
- contrato.yml
- Xvi
- steps
- Desgloses
- desgloses.py
- Plan de Cuñadeitor
- Cuñadeitor
- Categorias
- legislatura.py
- Periodo
- Metodologia
- Previsiones
- Contraste
- Preparar
- Salida
- re
- Paginas
- afondo.py
- .tramo

## God Nodes (most connected - your core abstractions)
1. `leer()` - 82 edges
2. `call_tool()` - 73 edges
3. `guardar()` - 42 edges
4. `motivo()` - 35 edges
5. `main()` - 35 edges
6. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 33 edges
7. `Recogida` - 32 edges
8. `exigir()` - 32 edges
9. `T` - 30 edges
10. `falso()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `fuerza_estacional()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `ids_territoriales()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)` --references--> `gobierno()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (90 total, 25 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.08
Nodes (28): entradas_titulares(), aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), categoria_de(), extraer(), ficheros() (+20 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.06
Nodes (49): intentar(), cargar_copias(), completar(), fijar(), _mismo(), motivo(), cambio_entre_ediciones(), decimales() (+41 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.12
Nodes (17): etiqueta(), main(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir() (+9 more)

### Community 4 - "municipios.py"
Cohesion: 0.10
Nodes (20): con_atom(), render_index(), render_sin_base(), render_sin_base_definitiva(), render_territorio(), texto_recuento(), abreviar(), dato() (+12 more)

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
Cohesion: 0.10
Nodes (17): entrada(), entradas(), entradas_afondo(), entradas_contratos(), entradas_europeo(), entradas_gobierno(), entradas_novedades(), entradas_records() (+9 more)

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
Cohesion: 0.30
Nodes (4): escribir(), FeedTerritorios, ficha_m(), terr()

### Community 17 - "test_informes.py"
Cohesion: 0.17
Nodes (9): entradas_informes(), fecha_madrid(), Base, Fechas, FeedYSemanal, proximo(), publicado(), Recogida (+1 more)

### Community 18 - "entrada"
Cohesion: 0.08
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "test_presupuestos.py"
Cohesion: 0.10
Nodes (12): entradas_presupuestos(), Base, Diferencia, Mcp, Pagina, partida(), Recogida, raro() (+4 more)

### Community 20 - "test_contratos.py"
Cohesion: 0.12
Nodes (8): Base, Contrato, Feed, Mcp, Pagina, Recogida, reparto(), respuesta()

### Community 21 - "num"
Cohesion: 0.15
Nodes (27): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+19 more)

### Community 22 - "json"
Cohesion: 0.13
Nodes (13): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+5 more)

### Community 23 - ".correr"
Cohesion: 0.10
Nodes (8): entradas_presidentes(), Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.10
Nodes (21): balance_territorio(), cambio(), dato_actual(), filas(), gobierno(), interanual(), redondear(), revision_base() (+13 more)

### Community 25 - "re"
Cohesion: 0.16
Nodes (11): clave_semana(), contenido_semana(), contexto(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.07
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "call_tool"
Cohesion: 0.09
Nodes (17): call_tool(), base_indicador(), cis(), cis_base(), consultar_base(), contexto_xv(), pedir(), escanos() (+9 more)

### Community 30 - "exigir"
Cohesion: 0.26
Nodes (31): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+23 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.12
Nodes (8): falso(), Feed, FeedInversion, inversion(), par(), m(), zonas(), _zonas_sin_fin()

### Community 33 - "informes.py"
Cohesion: 0.18
Nodes (10): acumular(), cargar_publicados(), exigir(), filtrar(), main(), organismo_ok(), RespuestaInvalida, texto() (+2 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.20
Nodes (19): construir(), indice_areas(), indice_erratas(), indice_europeo(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presidentes() (+11 more)

### Community 38 - "Mcp"
Cohesion: 0.10
Nodes (12): entradas_votaciones(), Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina (+4 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "presupuestos.py"
Cohesion: 0.05
Nodes (47): ingredientes(), ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render() (+39 more)

### Community 43 - "recoger"
Cohesion: 0.13
Nodes (12): cotejar_cuota(), cotejar_piso(), es_num(), es_txt(), hogar(), mes_anyo(), pedir_comunidades(), pedir_hogares() (+4 more)

### Community 44 - "Recogida"
Cohesion: 0.24
Nodes (4): consumo(), embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.20
Nodes (11): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+3 more)

### Community 46 - "calendario.py"
Cohesion: 0.09
Nodes (22): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fila(), main() (+14 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "pub"
Cohesion: 0.09
Nodes (10): bloque_semana(), semana_de(), Base, Informes, Pagina, PaginasDe, Portada, prox() (+2 more)

### Community 49 - "guardar"
Cohesion: 0.13
Nodes (14): pedir(), main(), mes_final(), sin_textos(), cargar_dias(), dias_guardados(), escribir(), main() (+6 more)

### Community 50 - "contratos.py"
Cohesion: 0.18
Nodes (14): enlace(), fecha_es(), firmado(), fotos(), guardable(), n(), nota(), render() (+6 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "pagina.py"
Cohesion: 0.10
Nodes (9): contraste(), hoy_madrid(), luminancia(), menu(), preparar(), _scope_fila(), _tablas(), HoyMadrid (+1 more)

### Community 53 - ".correr"
Cohesion: 0.10
Nodes (11): E(), Base, Integracion, Mcp, Pagina, partido(), Recuento, Resumen (+3 more)

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 55 - "erratas.py"
Cohesion: 0.23
Nodes (7): cargar(), cuando(), main(), render(), render_errata(), validar(), entradas_erratas()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.18
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.10
Nodes (19): entradas_boe(), entradas_parametros(), cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace() (+11 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.15
Nodes (6): Anclas, escribir(), Indice, montar(), Pagina, terr()

### Community 61 - "html"
Cohesion: 0.09
Nodes (12): agrupar(), clave(), datos_municipios(), datos_territorios(), duplicados_de(), enlace(), escribir_json(), render() (+4 more)

### Community 62 - "europeo.py"
Cohesion: 0.21
Nodes (15): tabla(), ancla(), fecha_es(), ficha(), n(), pct(), periodo_es(), porcentaje() (+7 more)

### Community 65 - "presidentes.py"
Cohesion: 0.13
Nodes (16): comprobar_clave(), exigir(), RespuestaInvalida, validar(), validar_resumen(), cambios_de_lista(), columnas_de(), copias() (+8 more)

### Community 66 - "bolsillo.py"
Cohesion: 0.10
Nodes (28): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cuota(), desde_cuando(), euros() (+20 more)

### Community 69 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 71 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 73 - "desgloses.py"
Cohesion: 0.22
Nodes (8): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), ids_territoriales(), recoger()

### Community 74 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 75 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 77 - "legislatura.py"
Cohesion: 0.07
Nodes (29): balance_territorial(), balance_territorios(), bloque_territorios(), decimales_interanual(), frente_ue(), historico(), main(), nota_revision() (+21 more)

### Community 85 - "re"
Cohesion: 0.14
Nodes (5): un_ano_antes(), destino(), Pies, destino(), Enlaces

### Community 91 - "afondo.py"
Cohesion: 0.10
Nodes (22): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+14 more)

### Community 96 - ".tramo"
Cohesion: 0.29
Nodes (3): Recogida, validar_votaciones(), votacion()

## Knowledge Gaps
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `leer()` connect `leer` to `titulares.py`, `recoger_xvi`, `feed_territorios.py`, `feed.py`, `re`, `informes.py`, `presupuestos.py`, `recoger`, `estado.py`, `calendario.py`, `guardar`, `contratos.py`, `guardar`, `oficial.py`, `europeo.py`, `feed.py`, `presidentes.py`, `bolsillo.py`, `legislatura.py`, `afondo.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `legislatura.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07632850241545894 - nodes in this community are weakly interconnected._
- **Why does `Estacionalidad` connect `T` to `legislatura.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.056338028169014086 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11822660098522167 - nodes in this community are weakly interconnected._