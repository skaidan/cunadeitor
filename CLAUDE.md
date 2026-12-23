# Cuñadeitor

Informes y verificación de declaraciones con el MCP de https://comovaespana.es/mcp (CC BY 4.0). Python sin dependencias. Estado y decisiones: [PLAN.md](PLAN.md).

- Tests: `python3 -m unittest test_cunadeitor test_verificar test_legislatura test_promesas test_memoria test_titulares test_feed test_estado test_metodologia test_oficial test_semanal test_buscador test_feed_territorios test_bolsillo test_afondo test_contrato test_erratas test_pagina test_votaciones test_calendario test_informes test_presupuestos test_contratos test_presidentes test_europeo test_luz test_elecciones`.
- Despliegue: GitHub Actions + Pages ([.github/workflows/diario.yml](.github/workflows/diario.yml)); la web está en https://skaidan.github.io/cunadeitor/, así que los enlaces internos deben ser relativos. Actions hace commit de `data/` cada día: haz `git pull --rebase` antes de trabajar.
- Llamar al MCP desde Python: `from cunadeitor import call_tool, read_resource; call_tool("tool", {...})`.
- Promesas: `python3 promesas.py` (genera `site/promesas/`). Memoria: `python3 memoria.py` (revisiones, previsiones y encuestas; genera `site/memoria/`).
- Titulares: `python3 titulares.py` (recogida diaria por tema y por palabra; `--pendientes`, `--extraer`, `--verificar`; genera `site/titulares/`).
- BOE y parámetros oficiales: `python3 oficial.py` (incremental e idempotente; guarda `data/boe/AAAA-MM-DD.json` desde el 30-11-2026 y los parámetros solo si cambian; genera `site/boe.html` y `site/parametros.html`; un fallo no pone el job en rojo y se ve en `estado.html`).
- Metodología: `python3 metodologia.py` (sin red; genera `site/metodologia.html` con las constantes de los scripts; ejecutar antes de `estado.py`).
- Fuente Atom: `python3 feed.py` (sin red; genera `site/feed.xml` con lo que hay en `data/`, últimos 30 días: novedades, récords, titulares, revisiones, BOE, parámetros y cambios de Gobierno).
- Feeds por territorio: `python3 feed_territorios.py` (sin red, después de `feed.py`; genera un Atom junto a cada página de comunidad, provincia y municipio de `site/legislatura/`, con los indicadores que cambian frente a su última aparición en ese territorio).
- Resumen semanal: `python3 semanal.py` (sin red, después de `feed.py`; genera `site/semanal/` con una página por semana ISO completa a partir de `data/` y no guarda nada).
- Parlamento Europeo: `python3 europeo.py` (antes de `feed.py`; pide el resumen de `parlamento_europeo` cada día y guarda `data/europeo/resumen/AAAA-MM-DD.json` solo si cambia, sin el porcentaje individual de los eurodiputados; las votaciones finales, un fichero por día de Pleno en `data/europeo/votaciones/AAAA-MM-DD.json`, incremental: la primera vez, o si lo guardado no suma las `votaciones_finales`, recoge todo por meses y parte por la mitad los tramos recortados; genera `site/europeo.html` con nuestro recuento por partido junto al de la fuente; un fallo no pone el job en rojo y se ve en `estado.html`).
- Elecciones: `python3 elecciones.py` (antes de `legislatura.py`; pide `resultados_elecciones` con `lugar` y siempre `tipo` para las 19 comunidades, 52 provincias y municipios con página, estos por código INE; primero el resultado nacional y solo los territorios cuyo escrutinio guardado no es el actual, hasta 60 por ejecución; valida que el lugar devuelto casa con lo pedido y que la fecha es el 29-11-2026; guarda `data/elecciones/2026-11-29.json`; no genera página: las secciones «Elecciones generales del 29-11-2026» las escribe `legislatura.py` en cada página de comunidad, provincia y municipio, como contexto; un fallo no pone el job en rojo y se ve en `estado.html`).
- Luz: `python3 luz.py` (antes de `feed.py`; pide `en_directo` con `precio_luz_pvpc` y `precio_luz_mayorista` por día, siempre con `fecha`, desde el 29-11-2026 hasta hoy en Madrid; incremental e idempotente: solo los días que faltan o con una parte fallida, y nunca reescribe un día completo; guarda `data/luz/AAAA-MM-DD.json` con media, hora más barata y más cara y las horas como pares [hora, valor]; genera `site/luz.html` con el resumen frente al 29-N, dos gráficas SVG y la tabla; el PVPC es la tarifa regulada y el mayorista no es la factura; un fallo no pone el job en rojo y se ve en `estado.html`).
- Presidentes: `python3 presidentes.py` (antes de `feed.py`; pide `comparar_presidentes` y el detalle de cada indicador de su tabla cada día; guarda `data/presidentes/AAAA-MM-DD.json` solo si cambia lo que se muestra; sin base; no guarda `mejor_si`; la página no ordena ni colorea por resultado y siempre va en orden cronológico; genera `site/presidentes.html`; un fallo no pone el job en rojo y se ve en `estado.html`).
- Contratos: `python3 contratos.py` (antes de `feed.py`; pide cinco vistas de `contratos_y_subvenciones` cada día; la ventana de 12 meses es móvil y se guarda una foto por ventana en `data/contratos/AAAA-MM.json` (AAAA-MM es el último mes del periodo), que solo se reescribe si cambia lo que se muestra; la base es la primera foto, en `data/legislatura/contratos-base.json` (no es «como estaba el 29-N»); genera `site/contratos.html`; un fallo no pone el job en rojo y se ve en `estado.html`).
- Presupuestos: `python3 presupuestos.py` (antes de `feed.py`; pide `presupuestos_del_estado` por políticas y por ministerios cada día; fija la base en `data/legislatura/presupuestos-base.json` el primer día que se recoge (no es «como estaba el 29-N») y guarda `data/presupuestos/AAAA-MM-DD.json` solo si cambia lo que se muestra; solo compara con la base si los dos ejercicios incluyen o no la Seguridad Social; genera `site/presupuestos.html`; un fallo no pone el job en rojo y se ve en `estado.html`).
- Informes: `python3 informes.py` (antes de `calendario.py`; pide `informes_de_organismos` una vez al día; guarda `data/informes/AAAA-MM-DD.json` solo si cambia y el acumulado `data/informes/publicados.json`; solo Banco de España, BCE, OCDE, FMI, Comisión Europea, AIReF y CNMC, sin textos hechos con IA; un fallo no pone el job en rojo y se ve en `estado.html`; no genera página: los muestran el calendario y el feed).
- Calendario: `python3 calendario.py` (sin red, lee también `data/informes/`, después de `semanal.py` y antes de `buscador.py`; genera `site/calendario.html` con las publicaciones de la última copia de `data/AAAA-MM-DD/proximas_publicaciones.json` por semana, desde hoy, y las páginas que cambiarán según `legislatura/linea-base.json`, `territorios-balance-base.json` y `bolsillo.alimenta`; no guarda nada; la portada lleva el bloque «Esta semana se publica»).
- Buscador: `python3 buscador.py` (sin red, después de `semanal.py`; genera `site/buscar.html` y `site/buscar.json` con indicadores, territorios, municipios, parámetros y páginas; cada URL sale de las funciones que generan las páginas).
- El bolsillo: `python3 bolsillo.py` (después de `oficial.py`; inflación por hogar y comunidad, lo que ha subido la vida, salario mínimo y vivienda; genera `site/bolsillo.html`, fija la base en `data/legislatura/bolsillo-base.json` y guarda `data/AAAA-MM-DD/bolsillo.json` solo si cambia).
- A fondo: `python3 afondo.py` (después de `bolsillo.py`; ocho temas de `datos_a_fondo`, cada uno se pide si han pasado 7 días o más desde su última recogida correcta o la última falló; genera `site/fondo/`, fija la base en `data/legislatura/fondo-base/` y guarda `data/fondo/<tema>/AAAA-MM-DD.json` solo si cambia).
- Páginas: todas las plantillas salen de `pagina.py` (estilo común, menú completo, enlace «Saltar al contenido», `<main id="contenido">`, tablas dentro de `div.tabla` y `scope` en los `th`). Una página nueva usa `pagina.plantilla(...)` envuelta en `pagina.Plantilla`; `test_pagina` genera las páginas de cada script con los datos de `data/` y falla si hay más de un h1, saltos de encabezado, tablas sin contenedor, ids repetidos o un menú que no resuelve.
- Fe de erratas: `python3 erratas.py` (sin red, antes de `feed.py`; valida `data/erratas.json`, escrito a mano, y genera `site/erratas.html`). **Al corregir un error que se llegó a publicar, añade su entrada en `data/erratas.json`** (`id`, `titulo`, `publicado`, `corregido`, `que`, `correcto`, `como`, `paginas`).
- Votaciones: `python3 votaciones.py` (después de `legislatura.py`; incremental e idempotente; fija el cierre de la XV en `data/legislatura/votaciones-xv.json` y guarda un fichero por día de Pleno de la XVI en `data/votaciones/AAAA-MM-DD.json`; genera `site/votaciones.html` con el balance por grupo, derrotas, votaciones ajustadas y coincidencia; un fallo no pone el job en rojo y se ve en `estado.html`).
- Contrato del MCP: `python3 contrato.py` (job semanal aparte, [.github/workflows/contrato.yml](.github/workflows/contrato.yml); llama una vez a cada herramienta y recurso que usan los scripts, compara con `tools/list` y comprueba las claves que leemos; no guarda ni publica nada; sale con 1 si algo está roto; `test_contrato` falla si un script llama a una herramienta que no está en su tabla `CONTRATO`).
- Estado de los datos: `python3 estado.py` (el último, después de `feed.py`; consulta `sobre_los_datos` y genera `site/estado.html` con la recogida del MCP, las copias diarias, los fallos por bloque de `data/estado.json` y la vigilancia de titulares).
- Informe de la legislatura: `python3 legislatura.py` (incremental e idempotente; genera `site/legislatura/`, con una página por comunidad y provincia en `territorios/` y, en `territorios/` y en `municipios/`, un `comparar.html` con su `comparar.json` (dos territorios o dos municipios lado a lado, con las mismas filas que el `datos.csv` de cada carpeta, sin valorar y con `?a=` y `?b=` para compartir); la portada lleva los días hasta tener Gobierno y el marcador desde la toma de posesión, y cada página de comunidad «Quién gobierna» (`gobierno` con `ver: comunidades`); la primera vez tarda varios minutos). Fija datos en `data/legislatura/` y guarda cada día `data/AAAA-MM-DD/`.

## Cómo se trabaja en este repo

- **Opus (la sesión principal) orquesta y planifica.** Decide qué hacer y escribe un plan concreto (archivos, funciones, tests), pero no escribe el código.
- **`coder` (Sonnet, [.claude/agents/coder.md](.claude/agents/coder.md)) escribe el código** según ese plan.
- **`Explore` (Haiku, [.claude/agents/Explore.md](.claude/agents/Explore.md)) revisa en solo lectura** cada cambio de `coder`. Si encuentra algo, vuelve a `coder` con los fallos; el cambio no se da por hecho hasta que la revisión sale limpia y los tests pasan.
- Herramientas instaladas: **graphify** (ver abajo), **mempalace** (ala `cunadeitor`; para decisiones pasadas, `mempalace search "..."` o la skill `mempalace-recall`) y el plugin **caveman** (se activa con "caveman" y se apaga con "stop caveman").

## Cuando te pegan una declaración para verificar

1. **Crea `declaraciones/AAAA-MM-DD-persona-tema.json`**, con el formato de [declaraciones/README.md](declaraciones/README.md). `fecha` es la fecha en que se dijo, no la de hoy. `texto` es la frase literal y `fuente` es el enlace si lo hay. Si falta la persona o la fecha, pregúntalas: sin ellas el cotejo no vale.
2. **Cifras de indicadores → `cifras`**: una entrada por cifra, con su `cita` literal.
   - `tipo`: `nivel` para "el paro está en el 10 %" y `variacion` para "ha subido un 20 %" (con `sentido` y `desde`, por ejemplo "hace un año" o "2019").
   - `matiz`: "más de" → `mas_de`, "menos de" o "por debajo" → `menos_de`, "unos" o "casi" → `aproximada`, y si no se matiza, `exacta`.
   - `unidad` tal como se dice ("millones de personas", "mil millones de euros", "%" o "puntos").
   - `lugar` (y `tipo_lugar`) si no es España.
   - Si no sabes qué indicador es, búscalo con `buscar_indicadores`.
3. **Votaciones → `afirmaciones`** con `tipo: "votacion"`, `grupo` (la sigla), `voto` (`sí`/`no`/`abstención`) y una `consulta` que encuentre **una sola** votación. Usa el número de la norma ("27/2026") o acota con `desde`/`hasta`/`tipo_votacion`. Si hay varias, sale "no comprobable".
4. **Qué dice una ley → `afirmaciones`** con `tipo: "ley"` y `ley` (número o id del BOE).
5. **Ejecuta `python3 verificar.py`.** Para las leyes, lee la evidencia que ha quedado en `resultados/<archivo>.json` (`modifica`, `materias`, `estado`, y el texto del BOE si hace falta). Después escribe en la afirmación de la declaración su `veredicto` (`coincide`/`no_coincide`/`no_comprobable`) y una `explicacion` que se pueda comprobar. Vuelve a ejecutar el script para regenerar el HTML.
6. Las opiniones y predicciones ("esto va a hundir la economía") no se comprueban: déjalas fuera.

`resultados/` no se regenera: es el cotejo con los datos de esa fecha. Si una declaración sale mal, corrige el JSON, borra solo su resultado y vuelve a ejecutar el script.

## Cuando te pasen un programa o una promesa

1. **Crea `promesas/AAAA-partido-tema.json`** con el formato de [promesas/README.md](promesas/README.md): `partido`, `fuente` (URL del programa o del discurso), `cita` literal y `fecha`. Si falta el partido o la fuente, pregúntalos. No inventes promesas ni pongas ejemplos en `promesas/`.
2. **Con cifra → `tipo: "indicador"`**: `indicador` es el id del catálogo (búscalo con `buscar_indicadores`) y `objetivo` lleva `valor`, `sentido` (`sube`/`baja`/`alcanzar`) y `fecha_limite` si la hay.
3. **Una ley → `tipo: "ley"`** con una `consulta` para `buscar_leyes` que encuentre la norma. El `veredicto` lo escribes tú después de leer la evidencia que queda en `data/AAAA-MM-DD/promesas.json`.
4. **Lo demás → `tipo: "otra"`**, con `veredicto` y `explicacion` a mano o sin ellos (sale «pendiente de revisar»).
5. Ejecuta `python3 promesas.py` para regenerar `site/promesas/`.

## Verificar titulares (sesión o tarea programada)

La recogida diaria (`titulares.py` en el workflow) deja candidatos con cifras en `data/titulares/candidatos/`. La extracción de cifras la haces tú; el script hace el resto. Sigue estos pasos tal cual:

1. Si `git status --porcelain` no está vacío, `git stash -u` y sigue (avísalo en el informe final). Después `git checkout main` (la tarea en la nube puede arrancar en un HEAD desacoplado) y `git pull --rebase`; si falla, para sin tocar nada e informa.
2. `python3 titulares.py --pendientes`. Lista como máximo 60 **grupos** (una noticia por grupo): primero un titular representativo (`id | medio | titular`) y debajo, con `+`, los demás titulares de la misma noticia. Si dice «Sin pendientes.», **no hagas nada más**.
3. Escribe el JSON de la tanda en `/tmp/tanda-titulares.json` (no en el repo; bórralo al final) y ejecútalo con `python3 titulares.py --extraer /tmp/tanda-titulares.json`. Un id no puede repetirse en la tanda (ni como clave y dentro de `ids`, ni en dos `ids`): el script rechaza la tanda entera. Reparte cada entrada en `data/titulares/extraccion/AAAA-MM-DD.json` sin pisar ids ya extraídos. Formato: un mapa `id -> entrada`.

   Entrada con cifras (un nivel y una variación):

   ```json
   "a1b2c3d4e5f6": {"cifras": [
     {"cita": "la tasa de paro baja al 10,2 %", "dato": "tasa de paro", "valor": 10.2, "unidad": "%", "tipo": "nivel", "matiz": "exacta"},
     {"cita": "los precios suben un 3 % en un año", "dato": "IPC", "valor": 3, "unidad": "%", "tipo": "variacion", "sentido": "sube", "desde": "hace un año", "matiz": "aproximada"}
   ]}
   ```

   Entrada sin nada comprobable: `"f6e5d4c3b2a1": {"cifras": [], "motivo": "resultado deportivo", "categoria": "deporte"}`. Sin cifras, `motivo` y `categoria` son obligatorios y `categoria` es una de estas claves:
   - `deporte`: resultados, fichajes, clasificaciones.
   - `suceso`: sucesos y tribunales (detenidos, víctimas, sentencias, multas).
   - `empresa`: empresas y mercados (cifras de una empresa, bolsa, subastas).
   - `gasto_publico`: presupuestos, ayudas e inversiones públicas.
   - `decision`: decisiones del Gobierno o de un organismo (tipos, revalorizaciones, plazas).
   - `encuesta_prevision`: encuestas, previsiones y promesas.
   - `extranjero`: cifras de fuera de España.
   - `sin_indicador`: otra cifra sin indicador oficial.
   - `sin_cifra`: sin cifra (fechas, edades, nombres).

   Reglas de la entrada:
   - Cada cifra: `cita` (literal del titular) y `dato` (indicador) en texto; `tipo` es `nivel`, `variacion` u `otra`; `valor` numérico (solo con `otra` puede faltar); `unidad` en texto; `matiz` opcional (`exacta`, `mas_de`, `menos_de`, `aproximada`). Si aplican, `sentido` (`sube`/`baja`), `desde` («hace un año», «2019»), `lugar` y `tipo_lugar` (`municipio`, `comunidad`…). Máximo 5 cifras por titular.
   - Si dudas de cuál es el indicador, búscalo con `buscar_indicadores` y usa su nombre en `dato`; si no hay ninguno, la cifra no es comprobable.
   - Comprobable: una cifra sobre España (o una comunidad, provincia o municipio) que corresponda a un indicador oficial: paro, inflación, PIB, deuda, precios, población, pensiones, salarios…
   - No comprobable (`cifras: []` y un `motivo` corto): resultados deportivos, cifras de una empresa o de un suceso (detenidos, víctimas, aforos), encuestas, previsiones, opiniones, comarcas.
   - Copia la cifra tal como se dice; no la corrijas ni la completes. **Una cifra dicha con palabras se pasa a número en `valor` y la `cita` queda literal**: «un millón» → `valor: 1`, `unidad: "millones"`; «la mitad» → `valor: 50`, `unidad: "%"`.
   - Los titulares de un grupo suelen decir lo mismo: añade `"ids": ["id2", "id3"]` a la entrada para aplicar la misma extracción a esos titulares. **Si los titulares de un grupo dicen cifras distintas, extráelos por separado.**
   - Si `--extraer` sale con 1, lee el error de stderr, corrige **solo las entradas rechazadas** (las válidas ya están guardadas) y vuelve a ejecutarlo con un JSON que contenga solo esas.
4. `python3 titulares.py --verificar`. Pide `comprobar_cifras` solo para lo que no está verificado, regenera `site/titulares/` y anota los fallos en el bloque «verificacion» de `data/estado.json`. **En la tarea en la nube falla con un 403 o sin red (su proxy bloquea comovaespana.es): es lo esperado.** Actions verifica al recibir el push (paso `titulares.py --verificar` del workflow). Sigue con los tests y el commit. Si sale con 1 en otro entorno, anota los fallos de stderr: los ids fallidos se reintentan en la siguiente ejecución, pero **lo ya verificado se sube igualmente**.
5. Ejecuta los tests: `python3 -m unittest test_cunadeitor test_verificar test_legislatura test_promesas test_memoria test_titulares test_feed test_estado test_metodologia test_oficial test_semanal test_buscador test_feed_territorios test_bolsillo test_afondo test_contrato test_erratas test_pagina test_votaciones test_calendario test_informes test_presupuestos test_contratos test_presidentes test_europeo test_luz test_elecciones`. Si fallan, **no hagas commit ni push**: informa y termina.
6. Commit solo si `git status --porcelain data/titulares` muestra cambios. Primero la identidad: `git config user.name skaidan` y `git config user.email 12232701+skaidan@users.noreply.github.com` (ya es la identidad pública de los commits del repo); después `git add data/titulares` (explícito) y `git commit -m "Titulares AAAA-MM-DD"`, sin mencionar a Claude ni poner `Co-Authored-By`.
7. `git push` a main. Si falla, `git pull --rebase` y otro push, **como máximo 2 reintentos**. Si hay conflicto: `git rebase --abort`, termina sin push e informa del problema (los datos quedan para la siguiente ejecución).
8. Informa de cuántos grupos extraíste, cuántas cifras se verificaron y de los fallos, si los hubo.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
