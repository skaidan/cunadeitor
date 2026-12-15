# Graph Report - cunadeitor  (2026-12-15)

## Corpus Check
- 52 files · ~76,946 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 1534 nodes · 3720 edges · 60 communities (47 shown, 13 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 145 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e034d3c0`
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
- afondo.py
- correlacion_anual
- desgloses.py
- Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)
- re
- Municipios
- contrato.py
- unittest
- Plan de Cuñadeitor
- exigir
- Recogida
- test_afondo.py
- pathlib
- test_erratas.py
- Revision
- test_buscador.py
- .test_poblacion_de_trimestres_distintos_muestra_cada_periodo
- Mcp
- Paginas
- CargarCopias
- Auditor
- metodologia.py
- diario.yml
- Recogida
- estado.py
- Parametros
- Validacion
- on
- afondo.py
- re
- steps
- ids_territoriales
- Contraste
- Preparar
- test_legislatura.py
- test_memoria.py

## God Nodes (most connected - your core abstractions)
1. `call_tool()` - 62 edges
2. `leer()` - 58 edges
3. `main()` - 35 edges
4. `Recogida` - 32 edges
5. `exigir()` - 32 edges
6. `falso()` - 30 edges
7. `guardar()` - 29 edges
8. `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` - 29 edges
9. `Revision` - 28 edges
10. `T` - 27 edges

## Surprising Connections (you probably didn't know these)
- `7. Verificación de declaraciones` --references--> `contraste_actual()`  [INFERRED]
  PLAN.md → verificar.py
- `Verificar titulares (sesión o tarea programada)` --references--> `motivo()`  [INFERRED]
  CLAUDE.md → legislatura.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `entradas_records()`  [INFERRED]
  PLAN.md → feed.py
- `Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)` --references--> `novedades_por_copia()`  [INFERRED]
  PLAN.md → feed.py

## Import Cycles
- None detected.

## Communities (60 total, 13 thin omitted)

### Community 0 - "verificar.py"
Cohesion: 0.10
Nodes (20): Enlaces, T, anadir_variacion_actual(), contraste_actual(), cumple(), escala(), fila(), fila_afirmacion() (+12 more)

### Community 1 - "leer"
Cohesion: 0.09
Nodes (24): aplanar(), candidatos_nuevos(), cargar_candidatos(), cargar_mapa(), extraer(), fusionar(), generar(), id_titular() (+16 more)

### Community 2 - "json"
Cohesion: 0.05
Nodes (35): indice_erratas(), generar_informes(), link(), main(), parse_sse(), read_resource(), render(), render_indice() (+27 more)

### Community 3 - "feed_territorios.py"
Cohesion: 0.12
Nodes (17): etiqueta(), main(), render(), clave(), con_periodo(), dias_necesarios(), entrada_dia(), escribir() (+9 more)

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
Cohesion: 0.10
Nodes (7): cifra(), Datos, falso(), falso(), noticias(), falso(), respuesta()

### Community 9 - "legislatura.py"
Cohesion: 0.09
Nodes (35): call_tool(), balance_territorial(), balance_territorios(), base_indicador(), bloque_territorios(), cis(), cis_base(), consultar_base() (+27 more)

### Community 10 - "feed.py"
Cohesion: 0.10
Nodes (22): novedades(), por_clave(), contexto(), entrada(), entradas(), entradas_afondo(), entradas_bolsillo(), entradas_erratas() (+14 more)

### Community 11 - "obj"
Cohesion: 0.22
Nodes (3): Estado, obj(), Salida

### Community 12 - "votaciones.py"
Cohesion: 0.06
Nodes (51): intentar(), anotar(), completar(), fijar(), guardar(), motivo(), cambio_entre_ediciones(), decimales() (+43 more)

### Community 13 - "test_feed.py"
Cohesion: 0.19
Nodes (4): dato(), escribir(), Feed, montar()

### Community 15 - "test_oficial.py"
Cohesion: 0.18
Nodes (6): Boe, a_medias(), dia(), disp(), falso(), Main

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
Cohesion: 0.11
Nodes (20): entradas_boe(), entradas_parametros(), entradas_votaciones(), cargar_boe(), clasificar(), compactar(), copias_parametros(), diferencias() (+12 more)

### Community 20 - "buscador.py"
Cohesion: 0.15
Nodes (20): construir(), indice_areas(), indice_indicadores(), indice_municipios(), indice_parametros(), indice_territorios(), indice_votaciones(), main() (+12 more)

### Community 21 - "afondo.py"
Cohesion: 0.13
Nodes (31): euros_m(), fila_periodo(), _p(), render_consumo(), render_electricidad(), render_embalses(), render_inversion(), pc() (+23 more)

### Community 22 - "correlacion_anual"
Cohesion: 0.15
Nodes (7): cambio_dispersion(), correlacion_anual(), dispersion(), estacionalidad(), fuerza_estacional(), render_diferencias(), residuos()

### Community 23 - "desgloses.py"
Cohesion: 0.14
Nodes (10): codigo(), etiqueta(), num(), recoger(), render_desgloses(), ultimo(), frente_ue(), render_europa() (+2 more)

### Community 24 - "Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)"
Cohesion: 0.14
Nodes (13): balance_territorio(), cambio(), filas(), historico(), interanual(), redondear(), subperiodo(), tipo_interanual() (+5 more)

### Community 25 - "re"
Cohesion: 0.16
Nodes (12): pedir(), clave_semana(), contenido_semana(), entradas_semanales(), rango_semana(), semanas(), fechas_es(), main() (+4 more)

### Community 27 - "contrato.py"
Cohesion: 0.06
Nodes (29): afondo_tema(), ambas(), _areas(), codigo_salida(), comprobar_ruta(), comprobar_rutas(), con_dato(), con_funcion() (+21 more)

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

### Community 33 - "pathlib"
Cohesion: 0.15
Nodes (4): cand(), Filtro, Pagina, resumen()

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

### Community 41 - "Auditor"
Cohesion: 0.12
Nodes (3): auditar(), Auditor, Paginas

### Community 42 - "metodologia.py"
Cohesion: 0.16
Nodes (18): ultimos_indicadores(), frase_base(), main(), miles(), num(), pct(), render(), seccion_accesibilidad() (+10 more)

### Community 43 - "diario.yml"
Cohesion: 0.18
Nodes (10): concurrency, cancel-in-progress, group, env, TZ, name, permissions, contents (+2 more)

### Community 44 - "Recogida"
Cohesion: 0.27
Nodes (3): embalses(), huella(), Recogida

### Community 45 - "estado.py"
Cohesion: 0.19
Nodes (12): actualizar_mcp(), al_dia(), copias_diarias(), estado_titulares(), main(), render(), render_bloques(), render_copias() (+4 more)

### Community 47 - "Validacion"
Cohesion: 0.18
Nodes (4): Validacion, corta(), repetir(), ponla()

### Community 48 - "on"
Cohesion: 0.33
Nodes (6): on, push, schedule, workflow_dispatch, branches, cron

### Community 49 - "afondo.py"
Cohesion: 0.10
Nodes (25): aviso_fallo(), cargar(), comparacion(), completar(), detalle_zonas(), entero_lista(), guardar_dato(), lista_es() (+17 more)

### Community 50 - "re"
Cohesion: 0.07
Nodes (33): anos_de_sueldo(), aviso_fallo(), calcular_vivienda(), con_recogido(), copias_bolsillo(), cotejar_cuota(), cotejar_piso(), cuota() (+25 more)

### Community 51 - "steps"
Cohesion: 0.13
Nodes (15): environment, runs-on, steps, name, url, jobs, diario, continue-on-error (+7 more)

### Community 52 - "ids_territoriales"
Cohesion: 0.25
Nodes (7): gobierno(), 8. Hoja de ruta, Calidad (transversal), Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día), Fase 2: Contador de la legislatura XVI (desde el 29-11-2026), Fase 3: Verificación a escala, Fase 4: Memoria propia (lo que solo podemos dar nosotros)

### Community 59 - "test_legislatura.py"
Cohesion: 0.10
Nodes (9): decimales_interanual(), render_csv(), render_csv_filas(), render_historico_csv(), texto_interanual(), Desgloses, Enlaces, Salida (+1 more)

### Community 63 - "test_memoria.py"
Cohesion: 0.14
Nodes (5): copia(), Paginas, Previsiones, Revisiones, Salida

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Revision` connect `Revision` to `test_afondo.py`, `.test_minimos_razonables_en_lugar_de_recuentos_exactos`, `.test_poblacion_de_trimestres_distintos_muestra_cada_periodo`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `verificar.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09986504723346828 - nodes in this community are weakly interconnected._
- **Why does `leer()` connect `feed_territorios.py` to `leer`, `json`, `legislatura.py`, `metodologia.py`, `feed.py`, `votaciones.py`, `estado.py`, `afondo.py`, `re`, `oficial.py`, `buscador.py`, `re`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `leer` be split into smaller, more focused modules?**
  _Cohesion score 0.08717948717948718 - nodes in this community are weakly interconnected._
- **Why does `Datos` connect `Datos` to `pathlib`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.053821800090456805 - nodes in this community are weakly interconnected._
- **Should `feed_territorios.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1206896551724138 - nodes in this community are weakly interconnected._