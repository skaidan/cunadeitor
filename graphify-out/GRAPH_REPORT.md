# Graph Report - cunadeitor  (2026-12-23)

## Corpus Check
- 69 files · ~113,220 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 2275 nodes · 5544 edges · 100 communities (71 shown, 29 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 174 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ac87dc86`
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
- 8. Hoja de ruta
- re
- Municipios
- contrato.py
- consultar_base
- Recogida
- exigir
- Recogida
- test_afondo.py
- leer
- test_erratas.py
- Revision
- leer
- falso
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- metodologia.py
- num
- Recogida
- estado.py
- calendario.py
- Validacion
- pub
- guardar
- presupuestos.py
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
- unittest
- test_pagina.py
- presidentes.py
- bolsillo.py
- RevisionBase
- main
- Cuñadeitor
- Xvi
- Recogida
- Desgloses
- desgloses.py
- elecciones.py
- feed.py
- Categorias
- legislatura.py
- render_vivienda
- Metodologia
- GobiernoXvi
- Contraste
- hoy_madrid
- Salida
- test_metodologia.py
- main
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- unicodedata
- on
- render_europa
- validar
- Periodo
- datetime
- publicados_de
- cargar_copias
- id_indicador
- claves
- Pies

## God Nodes (most connected - your core abstractions)
1. `leer()` - 90 edges
2. `call_tool()` - 79 edges
3. `guardar()` - 46 edges
4. `motivo()` - 39 edges
5. `main()` - 37 edges
6. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 35 edges
7. `anotar()` - 32 edges
8. `Recogida` - 32 edges
9. `exigir()` - 32 edges
10. `T` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día)` --references--> `comunidades()`  [INFERRED]
  PLAN.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (100 total, 29 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "titulares.py"
Cohesion: 0.08
Nodes (27): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), categoria_de(), extraer(), ficheros(), fusionar() (+19 more)

### Community 2 - "recoger_xvi"
Cohesion: 0.11
Nodes (27): balance(), cargar_dias(), celda(), cierre_xv(), contar(), dias_guardados(), entero(), exigir() (+19 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.14
Nodes (14): etiqueta(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml(), feeds_municipios() (+6 more)

### Community 4 - "municipios.py"
Cohesion: 0.13
Nodes (13): render_csv(), render_csv_filas(), render_historico_csv(), abreviar(), dato(), expandir(), ficha(), fichas() (+5 more)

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
Nodes (18): contexto(), entrada(), entradas(), entradas_afondo(), entradas_autonomicos(), entradas_bolsillo(), entradas_contratos(), entradas_erratas() (+10 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 13 - "test_feed.py"
Cohesion: 0.15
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
Cohesion: 0.11
Nodes (8): Base, Contrato, Feed, Mcp, Pagina, Recogida, reparto(), respuesta()

### Community 21 - "luz.py"
Cohesion: 0.19
Nodes (16): fecha_corta(), dias_hasta(), dm(), escala(), grafica(), grafica_diaria(), grafica_horas(), leyenda() (+8 more)

### Community 22 - "json"
Cohesion: 0.13
Nodes (13): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+5 more)

### Community 23 - ".correr"
Cohesion: 0.11
Nodes (7): Base, Contrato, detalle(), Mcp, Pagina, Recogida, resumen()

### Community 24 - "8. Hoja de ruta"
Cohesion: 0.25
Nodes (7): gobierno(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

### Community 25 - "re"
Cohesion: 0.17
Nodes (11): clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main(), proximas() (+3 more)

### Community 27 - "contrato.py"
Cohesion: 0.07
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

### Community 28 - "consultar_base"
Cohesion: 0.29
Nodes (3): base_indicador(), consultar_base(), SinBase

### Community 29 - "Recogida"
Cohesion: 0.10
Nodes (6): Pagina, dia(), Recogida, resp(), Servidor, Validar

### Community 30 - "exigir"
Cohesion: 0.23
Nodes (33): aviso(), cerca(), edades_contiguas(), entero(), fecha_iso(), fecha_trimestre(), fuentes_de(), lista() (+25 more)

### Community 31 - "Recogida"
Cohesion: 0.11
Nodes (12): Base, escribir(), falso(), call(), Formulas, h(), hogares(), mapa() (+4 more)

### Community 32 - "test_afondo.py"
Cohesion: 0.10
Nodes (9): consumo(), falso(), Feed, FeedInversion, inversion(), par(), poblacion(), zonas() (+1 more)

### Community 33 - "leer"
Cohesion: 0.08
Nodes (29): main(), pedir(), recoger(), cargar_dias(), dias_guardados(), escribir(), main(), recoger() (+21 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.16
Nodes (5): Base, errata(), Integraciones, Pagina, Validar

### Community 36 - "leer"
Cohesion: 0.20
Nodes (15): construir(), indice_areas(), indice_erratas(), indice_europeo(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_presidentes() (+7 more)

### Community 38 - "Mcp"
Cohesion: 0.11
Nodes (11): Balance, Base, CierreXV, FeedYSemanal, Mcp, Mixto, Pagina, resumen() (+3 more)

### Community 41 - "test_pagina.py"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "metodologia.py"
Cohesion: 0.12
Nodes (26): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+18 more)

### Community 43 - "num"
Cohesion: 0.08
Nodes (45): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), euros_m(), fila_periodo() (+37 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.20
Nodes (11): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+3 more)

### Community 46 - "calendario.py"
Cohesion: 0.13
Nodes (15): dia_mes(), enlace_informe(), enlaces_relacionados(), etiqueta_dia(), fila(), nota_habitual(), paginas_de(), paginas_de_publicacion() (+7 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (5): Validacion, corta(), repetir(), ponla(), m()

### Community 48 - "pub"
Cohesion: 0.09
Nodes (10): bloque_semana(), semana_de(), Base, Informes, Pagina, PaginasDe, Portada, prox() (+2 more)

### Community 49 - "guardar"
Cohesion: 0.10
Nodes (23): call_tool(), completar(), fijar(), motivo(), pedir(), recoger(), cambio_entre_ediciones(), decimales() (+15 more)

### Community 50 - "presupuestos.py"
Cohesion: 0.11
Nodes (17): aplanar(), celda_importe(), claves(), diferencia(), exigir(), firmado(), mostrado(), numero() (+9 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "pagina.py"
Cohesion: 0.21
Nodes (6): contraste(), luminancia(), menu(), preparar(), _scope_fila(), _tablas()

### Community 53 - ".correr"
Cohesion: 0.10
Nodes (11): E(), Base, Integracion, Mcp, Pagina, partido(), Recuento, Resumen (+3 more)

### Community 54 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 55 - "erratas.py"
Cohesion: 0.31
Nodes (6): cargar(), cuando(), main(), render(), render_errata(), validar()

### Community 56 - "Estado"
Cohesion: 0.18
Nodes (3): cand(), Estado, sobre()

### Community 57 - "guardar"
Cohesion: 0.15
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 59 - "oficial.py"
Cohesion: 0.11
Nodes (17): entradas_boe(), entradas_parametros(), cargar_boe(), clasificar(), compactar(), diferencias(), enlace(), item() (+9 more)

### Community 60 - "test_buscador.py"
Cohesion: 0.18
Nodes (5): escribir(), Indice, montar(), Pagina, terr()

### Community 61 - "html"
Cohesion: 0.07
Nodes (23): agrupar(), clave(), datos_municipios(), datos_territorios(), duplicados_de(), enlace(), escribir_json(), render() (+15 more)

### Community 62 - "europeo.py"
Cohesion: 0.13
Nodes (18): ancla(), fecha_es(), ficha(), meses(), n(), pct(), periodo_es(), porcentaje() (+10 more)

### Community 63 - "unittest"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 65 - "presidentes.py"
Cohesion: 0.07
Nodes (36): comprobar_clave(), enlace(), exigir(), fecha_es(), firmado(), fotos(), guardable(), main() (+28 more)

### Community 66 - "bolsillo.py"
Cohesion: 0.09
Nodes (24): anos_de_sueldo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota(), es_num() (+16 more)

### Community 68 - "main"
Cohesion: 0.13
Nodes (15): contexto_xv(), pedir(), historico(), main(), nombres_territorios(), periodo_anterior(), render_index(), render_novedades() (+7 more)

### Community 69 - "Cuñadeitor"
Cohesion: 0.04
Nodes (36): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, concurrency (+28 more)

### Community 71 - "Recogida"
Cohesion: 0.14
Nodes (5): Nombres, Recogida, resp(), Seccion, Servidor

### Community 73 - "desgloses.py"
Cohesion: 0.18
Nodes (11): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), dato_actual(), ids_territoriales() (+3 more)

### Community 74 - "elecciones.py"
Cohesion: 0.14
Nodes (15): cargar(), casa_nombre(), exigir(), main(), normal(), numero(), numero_o_nada(), pedir() (+7 more)

### Community 75 - "feed.py"
Cohesion: 0.12
Nodes (13): novedades(), por_clave(), entradas_novedades(), entradas_records(), entradas_revisiones(), items_novedades(), main(), nombre_de() (+5 more)

### Community 77 - "legislatura.py"
Cohesion: 0.07
Nodes (32): balance_territorial(), balance_territorios(), bloque_territorios(), cis(), cis_base(), comunidades(), decimales_interanual(), es_entero() (+24 more)

### Community 78 - "render_vivienda"
Cohesion: 0.19
Nodes (16): aviso_fallo(), desde_cuando(), euros(), fecha_o(), nota_cotejo(), render(), render_comunidades(), render_hogares() (+8 more)

### Community 83 - "hoy_madrid"
Cohesion: 0.25
Nodes (5): copias(), generar(), main(), hoy_madrid(), HoyMadrid

### Community 86 - "main"
Cohesion: 0.29
Nodes (4): cargar_informes(), contexto(), main(), ultima_copia()

### Community 88 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.13
Nodes (14): balance_territorio(), cambio(), diferencia(), filas(), interanual(), redondear(), revision_base(), subperiodo() (+6 more)

### Community 89 - "unicodedata"
Cohesion: 0.14
Nodes (7): clave_cronologica(), comunidad_de_pagina(), quien_gobierna(), recorte(), render_dias_gobierno(), render_marcador(), render_xvi()

### Community 90 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 92 - "validar"
Cohesion: 0.33
Nodes (4): exigir(), numero(), RespuestaInvalida, validar()

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `leer()` connect `leer` to `titulares.py`, `recoger_xvi`, `feed_territorios.py`, `feed.py`, `luz.py`, `leer`, `metodologia.py`, `num`, `estado.py`, `calendario.py`, `guardar`, `presupuestos.py`, `guardar`, `oficial.py`, `europeo.py`, `presidentes.py`, `bolsillo.py`, `main`, `elecciones.py`, `feed.py`, `legislatura.py`, `hoy_madrid`, `main`, `datetime`, `cargar_copias`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10241820768136557 - nodes in this community are weakly interconnected._
- **Why does `call_tool()` connect `guardar` to `verificar.py`, `titulares.py`, `recoger_xvi`, `municipios.py`, `luz.py`, `json`, `8. Hoja de ruta`, `consultar_base`, `leer`, `num`, `estado.py`, `presupuestos.py`, `guardar`, `oficial.py`, `europeo.py`, `presidentes.py`, `bolsillo.py`, `main`, `desgloses.py`, `elecciones.py`, `legislatura.py`, `datetime`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Should `titulares.py` be split into smaller, more focused modules?**
  _Cohesion score 0.080338266384778 - nodes in this community are weakly interconnected._
- **Why does `T` connect `T` to `datetime`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `recoger_xvi` be split into smaller, more focused modules?**
  _Cohesion score 0.11095305832147938 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._