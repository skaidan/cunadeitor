# Graph Report - cunadeitor  (2026-12-23)

## Corpus Check
- 65 files · ~106,915 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 2081 nodes · 5110 edges · 100 communities (72 shown, 28 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bf419e86`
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
- json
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
- falso
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- presupuestos.py
- bolsillo.py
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
- test_memoria.py
- test_titulares.py
- presidentes.py
- periodo_es
- edades_contiguas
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
- test_europeo.py
- Metodologia
- comprobar
- test_pagina.py
- Pies
- Salida
- Enlaces
- falso
- Filtro
- Pagina
- generar
- cargar
- Pagina
- pendientes
- cargar_candidatos
- .tramo
- Mcp
- unir_poblacion

## God Nodes (most connected - your core abstractions)
1. `leer()` - 82 edges
2. `call_tool()` - 73 edges
3. `guardar()` - 42 edges
4. `motivo()` - 35 edges
5. `main()` - 35 edges
6. `Recogida` - 32 edges
7. `exigir()` - 32 edges
8. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 32 edges
9. `T` - 30 edges
10. `falso()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `fuerza_estacional()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `dato_actual()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `dato_actual()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (100 total, 28 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.14
Nodes (14): aplanar(), id_titular(), ids_repetidos(), main(), pedir(), pedir_medios(), pedir_tema(), recoger() (+6 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.11
Nodes (27): balance(), cargar_dias(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir() (+19 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.12
Nodes (17): etiqueta(), main(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir() (+9 more)

### Community 4 - "municipios.py"
Cohesion: 0.09
Nodes (22): con_atom(), render_csv(), render_csv_filas(), render_historico_csv(), texto_recuento(), abreviar(), dato(), expandir() (+14 more)

### Community 5 - "T"
Cohesion: 0.06
Nodes (3): a(), Estacionalidad, T

### Community 6 - "Semanal"
Cohesion: 0.22
Nodes (3): dato(), escribir(), Semanal

### Community 9 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 10 - "feed.py"
Cohesion: 0.09
Nodes (28): novedades(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_boe(), entradas_bolsillo(), entradas_contratos() (+20 more)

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
Cohesion: 0.11
Nodes (39): aviso_fallo(), comparacion(), detalle_zonas(), entero_lista(), euros_m(), fila_periodo(), lista_es(), n_zonas() (+31 more)

### Community 22 - "json"
Cohesion: 0.18
Nodes (9): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), rpc(), _rpc() (+1 more)

### Community 23 - ".correr"
Cohesion: 0.11
Nodes (7): Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.10
Nodes (20): balance_territorio(), cambio(), filas(), gobierno(), historico(), interanual(), redondear(), subperiodo() (+12 more)

### Community 25 - "re"
Cohesion: 0.17
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.10
Nodes (21): _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), contra_esquema(), ejecutar(), es_objeto() (+13 more)

### Community 28 - "metodologia.py"
Cohesion: 0.12
Nodes (25): ingredientes(), ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render() (+17 more)

### Community 30 - "exigir"
Cohesion: 0.29
Nodes (30): aviso(), cerca(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista(), numero() (+22 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.11
Nodes (7): consumo(), falso(), Feed, FeedInversion, inversion(), par(), zonas()

### Community 33 - "memoria.py"
Cohesion: 0.13
Nodes (19): cargar_copias(), completar(), fijar(), motivo(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia() (+11 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.17
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.16
Nodes (21): main(), pedir(), recoger(), construir(), indice_areas(), indice_erratas(), indice_europeo(), indice_indicadores() (+13 more)

### Community 37 - "falso"
Cohesion: 0.21
Nodes (4): poblacion(), m(), m(), _zonas_sin_fin()

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "presupuestos.py"
Cohesion: 0.09
Nodes (21): aplanar(), cambios_de_ejercicio(), celda_importe(), claves(), copias(), diferencia(), exigir(), firmado() (+13 more)

### Community 43 - "bolsillo.py"
Cohesion: 0.08
Nodes (24): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), desde_cuando() (+16 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.19
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "calendario.py"
Cohesion: 0.06
Nodes (33): cargar_informes(), contexto(), dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fila(), main() (+25 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "pub"
Cohesion: 0.08
Nodes (11): bloque_semana(), semana_de(), Base, HoyMadrid, Informes, Pagina, PaginasDe, Portada (+3 more)

### Community 49 - "guardar"
Cohesion: 0.14
Nodes (12): main(), mes_final(), cargar_dias(), dias_guardados(), escribir(), main(), meses(), recoger() (+4 more)

### Community 50 - "contratos.py"
Cohesion: 0.18
Nodes (14): enlace(), fecha_es(), firmado(), fotos(), guardable(), n(), nota(), render() (+6 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "pagina.py"
Cohesion: 0.13
Nodes (11): render_indice(), abrir(), cerrar(), contraste(), hoy_madrid(), luminancia(), menu(), plantilla() (+3 more)

### Community 53 - ".correr"
Cohesion: 0.18
Nodes (4): E(), Integracion, vot(), Votaciones

### Community 54 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 55 - "erratas.py"
Cohesion: 0.27
Nodes (6): cargar(), cuando(), main(), render(), render_errata(), validar()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.18
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.11
Nodes (17): cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace(), guardar_si_cambia(), item() (+9 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.26
Nodes (5): Anclas, escribir(), Indice, montar(), terr()

### Community 61 - "html"
Cohesion: 0.09
Nodes (15): agrupar(), clave(), datos_municipios(), datos_territorios(), duplicados_de(), enlace(), escribir_json(), render() (+7 more)

### Community 62 - "europeo.py"
Cohesion: 0.18
Nodes (16): tabla(), ancla(), fecha_es(), ficha(), n(), pct(), periodo_es(), porcentaje() (+8 more)

### Community 63 - "test_memoria.py"
Cohesion: 0.13
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 64 - "test_titulares.py"
Cohesion: 0.33
Nodes (3): cifra(), falso(), respuesta()

### Community 65 - "presidentes.py"
Cohesion: 0.11
Nodes (21): comprobar_clave(), exigir(), RespuestaInvalida, sin_textos(), validar(), validar_resumen(), validar_votaciones(), votacion() (+13 more)

### Community 66 - "periodo_es"
Cohesion: 0.20
Nodes (16): aviso_fallo(), euros(), fecha_o(), nota_cotejo(), periodo_es(), por_clave(), render(), render_comunidades() (+8 more)

### Community 69 - "contrato.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, name, on, schedule, workflow_dispatch, permissions (+2 more)

### Community 71 - "steps"
Cohesion: 0.25
Nodes (8): runs-on, steps, timeout-minutes, jobs, contrato, name, run, uses

### Community 73 - "desgloses.py"
Cohesion: 0.15
Nodes (9): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+1 more)

### Community 74 - "Plan de Cuñadeitor"
Cohesion: 0.25
Nodes (8): 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026), 2. Informes, 3. Mirror: recomendación, 4. Despliegue: Amplify o Oracle, 5. Vigilancia de que sigue saliendo gratis, 6. Estado, 7. Verificación de declaraciones, Plan de Cuñadeitor

### Community 75 - "Cuñadeitor"
Cohesion: 0.33
Nodes (6): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada)

### Community 77 - "legislatura.py"
Cohesion: 0.07
Nodes (39): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+31 more)

### Community 78 - "test_europeo.py"
Cohesion: 0.18
Nodes (6): Base, Pagina, partido(), Recuento, Resumen, resumen()

### Community 80 - "comprobar"
Cohesion: 0.15
Nodes (8): afondo_tema(), ambas(), con_funcion(), comprobar(), en_cualquier_sitio(), comprobar(), hay(), respuesta_simulada()

### Community 82 - "test_pagina.py"
Cohesion: 0.11
Nodes (3): Contraste, Metodologia, Preparar

### Community 86 - "falso"
Cohesion: 0.25
Nodes (3): falso(), falso(), noticias()

### Community 90 - "generar"
Cohesion: 0.22
Nodes (6): cargar_mapa(), categoria_de(), generar(), recuento_por_medio(), render(), seccion_no_comprobable()

### Community 91 - "cargar"
Cohesion: 0.29
Nodes (5): cargar(), completar(), guardar_dato(), render_indice(), ruta_base()

### Community 93 - "pendientes"
Cohesion: 0.33
Nodes (3): candidatos_nuevos(), pendientes(), puntuacion_cifras()

### Community 95 - "cargar_candidatos"
Cohesion: 0.40
Nodes (3): cargar_candidatos(), extraer(), fusionar()

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Revision` connect `Revision` to `test_afondo.py`, `falso`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `legislatura.py` to `verificar.py`, `leer`, `recoger_xvi`, `municipios.py`, `num`, `json`, `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)`, `memoria.py`, `leer`, `presupuestos.py`, `bolsillo.py`, `estado.py`, `calendario.py`, `guardar`, `contratos.py`, `guardar`, `oficial.py`, `europeo.py`, `presidentes.py`, `desgloses.py`, `.tramo`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.1383399209486166 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `municipios.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11095305832147938 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11822660098522167 - nodes in this community are weakly interconnected._