# Graph Report - cunadeitor  (2026-12-22)

## Corpus Check
- 54 files · ~80,527 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1627 nodes · 3926 edges · 71 communities (54 shown, 17 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 149 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e993ca9b`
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
- Estado
- entrada
- oficial.py
- buscador.py
- num
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- metodologia.py
- Plan de Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- memoria.py
- test_erratas.py
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- Mcp
- Paginas
- CargarCopias
- test_pagina.py
- guardar
- diario.yml
- Recogida
- estado.py
- calendario.py
- Validacion
- test_calendario.py
- afondo.py
- bolsillo.py
- steps
- ids_territoriales
- pagina.py
- promesas.py
- Contraste
- Pagina
- erratas.py
- Rpc
- leer
- alimenta
- PaginasDe
- test_memoria.py
- Preparar
- novedades
- SinBase
- test_legislatura.py
- Desgloses

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 62 edges
2. `leer()` - 61 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `T` - 30 edges
7. `falso()` - 30 edges
8. `guardar()` - 29 edges
9. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
10. `Revision` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Fase 5: Territorio y difusión` --references--> `valorar()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `fuerza_estacional()`  [INFERRED]
  PLAN.md → legislatura.py
- `Fase 5: Territorio y difusión` --references--> `dato_actual()`  [INFERRED]
  PLAN.md → legislatura.py

## Import Cycles
- None detected.

## Communities (71 total, 17 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.10
Nodes (17): aplanar(), candidatos_nuevos(), fusionar(), id_titular(), ids_repetidos(), main(), pedir(), pedir_medios() (+9 more)

### Community 2 - "json"
Cohesion: 0.17
Nodes (11): generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice(), rpc() (+3 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.13
Nodes (15): etiqueta(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir(), feed_xml() (+7 more)

### Community 4 - "municipios.py"
Cohesion: 0.10
Nodes (16): con_atom(), abreviar(), dato(), expandir(), ficha(), fichas(), fetch(), filas_csv() (+8 more)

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
Cohesion: 0.08
Nodes (37): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+29 more)

### Community 10 - "feed.py"
Cohesion: 0.11
Nodes (24): novedades(), por_clave(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_boe(), entradas_bolsillo() (+16 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "votaciones.py"
Cohesion: 0.11
Nodes (29): fecha_corta(), balance(), cargar_dias(), celda(), cierre_xv(), contar(), dias_guardados(), entero() (+21 more)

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
Nodes (16): ClavesObligatorias, Cobertura, contenido(), correr(), Ejecutar, rpc(), entrada(), entrada_de() (+8 more)

### Community 19 - "oficial.py"
Cohesion: 0.11
Nodes (16): cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias(), enlace(), guardar_si_cambia(), item() (+8 more)

### Community 20 - "buscador.py"
Cohesion: 0.18
Nodes (17): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), indice_votaciones(), main() (+9 more)

### Community 21 - "num"
Cohesion: 0.13
Nodes (32): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+24 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.15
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
Cohesion: 0.16
Nodes (19): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+11 more)

### Community 29 - "Plan de Cuñadeitor"
Cohesion: 0.04
Nodes (36): Cuando te pasen un programa o una promesa, Cuando te pegan una declaración para verificar, Cuñadeitor, Cómo se trabaja en este repo, graphify, Verificar titulares (sesión o tarea programada), Declaraciones, concurrency (+28 more)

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
Cohesion: 0.16
Nodes (16): anotar(), cambio_entre_ediciones(), decimales(), fmt(), guardar_si_cambia(), main(), pedir_previsiones(), render_encuestas() (+8 more)

### Community 34 - "test_erratas.py"
Cohesion: 0.07
Nodes (10): Base, destino(), errata(), Integraciones, Pagina, Pies, Validar, destino() (+2 more)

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
Cohesion: 0.10
Nodes (4): auditar(), Auditor, Metodologia, Paginas

### Community 42 - "guardar"
Cohesion: 0.24
Nodes (7): completar(), fijar(), guardar(), motivo(), recoger_boe(), resumen_cifra(), verificar()

### Community 43 - "diario.yml"
Cohesion: 0.12
Nodes (16): concurrency, cancel-in-progress, group, env, TZ, name, on, push (+8 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.18
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 46 - "calendario.py"
Cohesion: 0.16
Nodes (12): contexto(), dia_mes(), etiqueta_dia(), fecha_es(), fila(), main(), nota_habitual(), paginas_de_publicacion() (+4 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "test_calendario.py"
Cohesion: 0.20
Nodes (5): bloque_semana(), semana_de(), Portada, pub(), Semanas

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (24): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+16 more)

### Community 50 - "bolsillo.py"
Cohesion: 0.07
Nodes (33): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+25 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "ids_territoriales"
Cohesion: 0.17
Nodes (10): gobierno(), ids_territoriales(), recoger(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala (+2 more)

### Community 53 - "pagina.py"
Cohesion: 0.17
Nodes (8): abrir(), contraste(), luminancia(), menu(), plantilla(), preparar(), _scope_fila(), _tablas()

### Community 54 - "promesas.py"
Cohesion: 0.19
Nodes (9): cargar(), estado(), estado_indicador(), evidencia_ley(), main(), pct(), render_index(), render_promesa() (+1 more)

### Community 57 - "erratas.py"
Cohesion: 0.27
Nodes (8): indice_erratas(), cargar(), cuando(), fecha_es(), main(), render(), render_errata(), validar()

### Community 59 - "leer"
Cohesion: 0.29
Nodes (8): pedir(), entradas_titulares(), leer(), cargar_candidatos(), cargar_mapa(), extraer(), ficheros(), generar()

### Community 61 - "alimenta"
Cohesion: 0.20
Nodes (4): alimenta(), smi_en(), paginas_de(), AtadoAlCodigo

### Community 63 - "test_memoria.py"
Cohesion: 0.12
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

### Community 68 - "test_legislatura.py"
Cohesion: 0.12
Nodes (8): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), Enlaces, Salida, Xvi

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `T` connect `T` to `test_legislatura.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `leer` to `memoria.py`, `json`, `feed_territorios.py`, `leer`, `legislatura.py`, `feed.py`, `guardar`, `votaciones.py`, `estado.py`, `calendario.py`, `afondo.py`, `bolsillo.py`, `oficial.py`, `buscador.py`, `promesas.py`, `metodologia.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
- **Should `municipios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._
- **Should `T` be split into smaller, more focused modules?**
  _Cohesion score 0.05585106382978723 - nodes in this community are weakly interconnected._