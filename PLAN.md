# Plan de Cuñadeitor

## 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026)

- MCP por HTTP (streamable, respuestas SSE), **sin autenticación** y sin sesión: basta con hacer `POST` de JSON-RPC.
- **49 tools**, 2 resources (`comovaespana://guia`, `comovaespana://indicadores`) y varios prompts.
- Tools útiles para informes periódicos:
  - `resumen_de_espana`, `ultimos_datos`, `proximas_publicaciones`: el núcleo de un informe diario o semanal.
  - `consultar_indicador`, `comparar_territorios`, `informe_de_lugar`, `consultar_territorio`: informes temáticos o por lugar.
  - `encuestas_electorales`, `barometro_cis`, `buscar_votaciones`, `en_directo` (BOE del día): política.
  - `consultar_ine`, `consultar_eurostat`, `consultar_bde`: datos crudos de las fuentes originales.
- Datos: 551 indicadores. Se descargan cada noche, y los que tienen hora de publicación, a los pocos minutos de salir. Licencia **CC BY 4.0**: se pueden reutilizar citando la fuente.

## 2. Informes

Un script (Python, sin dependencias) que llama a las tools y genera Markdown/HTML estático:

- **Diario**: `ultimos_datos` + `proximas_publicaciones`.
- **Semanal**: `resumen_de_espana` + la evolución de los indicadores que elijamos.

Se ejecuta por cron después de la descarga nocturna del sitio (por ejemplo, a las 08:00).

## 3. Mirror: recomendación

`robots.txt` lo permite todo (`Allow: /`), y los sitemaps tienen unas 13.000 URL (4.972 municipios y 8.192 informes).

**Recomiendo no hacer un mirror del HTML.** Duplica una web que ya funciona, no añade datos y sería un uso de su servidor poco amable. En su lugar propongo un **mirror de datos**: guardar cada noche en el repo, como JSON, las respuestas de las tools clave (catálogo de indicadores y resumen). Así tenemos un **histórico propio** que el sitio no ofrece y, con git, podemos ver qué ha cambiado de un día a otro.

## 4. Despliegue: Amplify o Oracle

| | AWS Amplify | Oracle Always Free |
|---|---|---|
| ¿Gratis para siempre? | **No para cuentas nuevas**: desde julio de 2025, el plan gratuito de AWS funciona con créditos que caducan a los 6 meses. Las cuentas antiguas tenían 12 meses. | **Sí**, sin fecha de caducidad |
| Cron para los informes | Habría que montar EventBridge + Lambda aparte | Cron normal en la VM |
| Mantenimiento | Ninguno (hosting gestionado) | Hay que mantener la VM (actualizaciones, servidor web) |
| Riesgo | Que se acaben los créditos o el periodo gratuito y empiece a cobrar | Oracle **recupera las VM inactivas** (uso de CPU muy bajo durante 7 días). Si la cuenta pasa a pago por uso, algo mal configurado sí cobraría. |

**Recomendación inicial: Oracle Always Free.** Es el único de los dos que sigue siendo gratis indefinidamente, y una sola VM ARM con cron + Caddy sirviendo los HTML estáticos lo resuelve todo.

**Decisión del 10-12-2026: GitHub Actions + GitHub Pages**, por la complejidad de la consola de Oracle; además resuelve la copia de `data/` fuera de la máquina. El repo es público y la web se sirve en https://skaidan.github.io/cunadeitor/ (por eso los enlaces internos son relativos). Workflow: `.github/workflows/diario.yml` (diario a las 07:17 UTC, fuera de la hora en punto porque GitHub retrasa mucho las programadas a esa hora, y antes de la tarea de titulares de las 10:00 UTC; manual y en cada push a `main`: tests, los tres scripts, commit de `data/` y `resultados/`, y publicación de `site/`). Sin dependencias: se usa el `python3` de ubuntu-latest (3.12). Probado con 3.11 en local y con 3.12 en Actions; las f-strings no llevan comillas ni barras invertidas dentro de la expresión, que antes de 3.12 son un `SyntaxError`.

## 5. Vigilancia de que sigue saliendo gratis

Ya no hace falta: GitHub Actions y Pages son gratis en repos públicos.

## 6. Estado

- [x] Plataforma: **GitHub Actions + Pages** (decidido el 10-12-2026; sustituye a Oracle).
- [x] `.github/workflows/diario.yml`: tests, scripts, commit de `data/` y publicación. Copia de `data/` en el propio repo.
- [x] Repo público, Pages activado y primera ejecución en verde (10-12-2026). Las fusiones se hacen en local, no desde la web de GitHub, que usa el correo personal de la cuenta.
- [x] `cunadeitor.py`: informe diario (`site/`) + snapshot de datos (`data/AAAA-MM-DD/`). Tests: `python3 -m unittest test_cunadeitor`.
- [ ] Elegir temas para informes adicionales.

## 7. Verificación de declaraciones

El MCP tiene `comprobar_cifras`: coteja cifras con el dato publicado **en la fecha de la declaración**. Limitaciones que cubrimos desde el repo:

- [x] No guarda quién lo dice → `declaraciones/*.json` con persona, fecha y fuente; índice por persona en `site/verificaciones/`.
- [x] "No comprobable" si no hay edición archivada de esa fecha → contraste **orientativo** con el dato actual (`contraste_actual`).
- [x] Resultados fijados en `resultados/` (no se vuelven a pedir: el cotejo es con los datos de esa fecha).
- [x] Necesita las cifras ya extraídas → la extracción la hace Claude en la sesión, siguiendo [CLAUDE.md](CLAUDE.md).
- [x] Solo comprueba cifras de indicadores → `afirmaciones`: votaciones (veredicto automático con `buscar_votaciones`) y leyes (evidencia de `consultar_ley`; el veredicto lo fija quien revisa).
- [x] Contraste orientativo también para variaciones (con `consultar_indicador` y `desde`) y unidades "mil", "mil millones", "billones" y singulares, escalando también el dato oficial.
- [ ] Variaciones de lugares distintos de España en el contraste orientativo (`consultar_indicador` solo da la serie nacional).

## 8. Hoja de ruta

Lo que nos distingue de comovaespana.es: el sitio da el dato de hoy, y nosotros **guardamos la historia** (qué se publicó cada día, qué se dijo y qué se prometió) y **cruzamos** los datos con la política. Cada bloque se publica como páginas estáticas en `site/`.

### Fase 1: Informe de la legislatura (línea base 29-N, actualizado cada día)

**Decidido el 10-12-2026:** el informe se actualiza cada día y compara el último dato con una **línea base**: el valor publicado el 29-11-2026. El archivo del MCP (`publicado_el`) empieza el 30-11-2026, así que cada indicador usa la edición archivada más cercana al 29-N (hasta el 06-12); en la práctica van del 30-11 al 05-12 y la edición usada se guarda y se muestra. La línea base de **todos** los indicadores se fija una sola vez en `data/legislatura/linea-base.json` (los que no tienen historial se registran en `sin-linea-base.json` y se reintentan). El balance de la legislatura XV (17-11-2023 → día de la consulta) va como contexto de cada indicador.

Implementación: `legislatura.py` → `site/legislatura/`. Cron diario después de `cunadeitor.py`.

**Hecho (10-12-2026):** `legislatura.py` con línea base de todos los indicadores, contexto XV por área, dato actual diario, UE y comunidades (solo indicadores principales), bloque político, histórico acumulado y novedades del día, gráficas SVG, `datos.csv` e `historico.csv`; tests en `test_legislatura.py`. Los indicadores con `mejor_si` nulo o neutral se muestran y se cuentan aparte como «sin valorar».

- **Base (MCP):** `balance_presidente` con `presidente: Sánchez`, `desde_gobierno: "2023"` y `todos: true`, pedido **área por área**, porque entero es demasiado grande. Son 13 áreas y 494 indicadores (165 mejoran, 67 empeoran, 42 sin cambio apreciable y 220 sin valorar). Cada indicador trae su valor al empezar y al acabar, la valoración y la comparación con la media de la UE. Su método evita los efectos estacionales: compara la media de 4 trimestres o de 12 meses al principio y al final, no un mes suelto.
- **Lo que añadimos nosotros:**
  1. **Corte el día de las elecciones**: para todos los indicadores, `consultar_indicador` con `publicado_el: 2026-11-29` (o la edición archivada más cercana) da los datos que se conocían al votar. Así se ve lo que las revisiones posteriores han cambiado.
  2. **España frente a la UE**: con `comparar_territorios` (nivel `paises_ue`, periodo inicial y final) se ve en qué puesto de los 27 estaba España al empezar y en cuál al acabar.
  3. **Comunidades autónomas**: con `comparar_territorios` (nivel `comunidades`) se ve si se han acercado o alejado entre sí, y en qué comunidad ha ido el indicador más y menos en la dirección que se considera mejor (solo en los indicadores con «mejor si sube» o «mejor si baja»).
  4. **La parte política**:
     - Leyes aprobadas (`buscar_leyes`), proyectos y proposiciones de ley (`iniciativas_legislativas`) y decretos-ley convalidados o derogados (`buscar_votaciones`).
     - Presupuestos prorrogados (`presupuestos_del_estado`).
     - Qué preocupaba al empezar y al acabar según el CIS (`barometro_cis`).
  5. **Gráficas**: una línea pequeña por indicador (SVG en línea, sin dependencias) y un CSV descargable con todos los datos.
- **Reglas:**
  - Se pone delante el aviso de contexto del MCP: los datos dicen qué pasó, no por qué ni quién gobernó mejor.
  - Lo que el MCP deja "sin valorar" (o con `mejor_si` neutral) se muestra y se cuenta aparte, nunca como mejor ni peor.
  - Siempre se cita la fuente (CC BY 4.0).
- **Salida:** `site/legislatura/` (`index.html` con aviso, recuento y principales; una página por sección del catálogo; `datos.csv` e `historico.csv`). Datos fijados en `data/legislatura/` (línea base, contexto XV, política XV, territorios base, balance territorial base) y copia diaria en `data/AAAA-MM-DD/`: no se vuelven a pedir.

### Fase 2: Contador de la legislatura XVI (desde el 29-11-2026)

El mismo balance, pero en marcha: la referencia es el día de las elecciones y se actualiza cada día con el cron.

- `seguimiento_del_gobierno`: los pasos hasta tener Gobierno (constitución de las Cortes, investidura, toma de posesión).
- **Promesas electorales**: los compromisos con cifra de los programas del 29-N, cada uno ligado a un indicador o a una ley. Se siguen con las mismas herramientas que las declaraciones.

**Hecho (10-12-2026):**
- Bloque «Legislatura XVI (desde el 29-N)» en `site/legislatura/index.html` (`legislatura.py`): días desde las elecciones, estado del Gobierno (`seguimiento_del_gobierno`; `gobierno` se pide cada día pero solo se muestra con presidente nombrado), reparto de escaños (`congreso_de_los_diputados`), normas desde el 29-11-2026 (`buscar_leyes`) y votaciones del Pleno (`buscar_votaciones`; hoy «aún no tiene votaciones»).
- `promesas.py` → `site/promesas/`; formato en `promesas/README.md`. Indicadores: se siguen solos (línea base frente al último dato; estados `cumplida`/`en_camino`/`sin_avance`/`en_contra`/`sin_datos`/`vencida`). Leyes: evidencia de `buscar_leyes` en `data/AAAA-MM-DD/promesas.json`, veredicto a mano. Otras: veredicto a mano. El directorio `promesas/` está vacío a propósito (no hay promesas reales registradas aún).
- Fuera: las normas del bloque XVI no distinguen por tipo los reales decretos-ley (se listan todas las normas); no hay promesas cargadas.

### Fase 3: Verificación a escala

- **Titulares con cifras**: cada día, `titulares_de_prensa` → seleccionar los que llevan cifras → `comprobar_cifras`. Con eso, un recuento por medio (y su orientación según el CIS, de `medios_de_comunicacion`).

  **Hecho (10-12-2026):** `titulares.py` → `site/titulares/`. Sin API de LLM: el script recoge (por temas economía, política, sociedad y actualidad), filtra con una función pura los titulares con cifras (no solo año, fecha u hora) y no repite ids ya vistos (`data/titulares/candidatos/`). La extracción de cifras la hace una sesión o tarea programada de Claude (pasos en CLAUDE.md, «Verificar titulares»): `--pendientes` lista, `--extraer` guarda en `data/titulares/extraccion/` sin pisar, `--verificar` llama a `comprobar_cifras` (≤ 20 cifras por llamada, `fecha_del_texto` = día de la recogida) y fija el resultado por id en `data/titulares/verificados/`. La página lleva el recuento por medio con su orientación, la lista verificada, los pendientes y el aviso de que extrae una IA. Fuera: el workflow solo recoge; la extracción y la verificación no corren solas.
- **Declaraciones**: la extracción en la sesión (CLAUDE.md) más un modo por lotes para debates y entrevistas largas.
- **Contraste de variaciones por territorio**: lo que falta en el contraste orientativo (ver la sección 7).

### Fase 4: Memoria propia (lo que solo podemos dar nosotros)

- **Revisiones de los datos**: comparando las copias diarias de `data/` se detecta cuándo un organismo revisa una cifra ya publicada, y se lleva la cuenta de cuánto y en qué dirección.
- **Previsiones frente a lo que pasó**: guardar `previsiones_economicas` (FMI, Comisión Europea, OCDE, Banco de España) cada vez que cambian. Cuando salga el dato real, se ve cuánto se desvió cada uno.
- **Encuestas frente al 29-N**: `encuestas_electorales` frente a `resultados_elecciones` para ver cuánto se equivocó cada encuestadora, en voto y en escaños.

**Hecho (10-12-2026):** `memoria.py` → `site/memoria/` (`revisiones.html`, `previsiones.html`, `encuestas.html`).
- Revisiones: copia diaria frente a la anterior (todos los indicadores) y, para los 28 principales, serie de la edición base (`data/memoria/series-base.json`, fijada) frente a la actual. Las ediciones archivadas vienen redondeadas, así que un cambio de hasta medio paso de su última cifra no cuenta como revisión.
- Previsiones: una llamada de `previsiones_economicas` por año (2024-2027, sin `variable`: da las cinco); `data/AAAA-MM-DD/previsiones.json` solo si cambia.
- Encuestas: `ver: acierto` de los ciclos 2026 y 2023, fijado en `data/memoria/encuestas-acierto-<ciclo>.json`. El de 2026 se comparó con el escrutinio provisional (aviso del MCP) y no se vuelve a pedir: si cambia el escrutinio definitivo, borrar ese fichero.
- Fuera: previsiones por organismo con desvío medio histórico; revisiones de los indicadores no principales frente a su edición base.

### Fase 5: Territorio y difusión

- **Un balance de la legislatura por comunidad y por provincia.** Solo comunidades y provincias: no copiar los 8.100 municipios.
- **Avisos**: fuente Atom con los récords (`contexto_historico`) y los datos del día. Un bot de redes sociales, solo si se decide publicar fuera.

**Hecho (10-12-2026):**
- `legislatura.py` → `site/legislatura/territorios/` (índice con dos tablas alfabéticas y el recuento de valoraciones por territorio, más una página por territorio: 19 comunidades `ccaa-<slug>.html` y 52 provincias `prov-<slug>.html`). Cada fila: valor en la base y ahora, cambio, valoración con `valorar()`, puesto («5.º de 52 → 3.º de 52», con el orden) y dato de España. Una llamada de `comparar_territorios` por indicador principal y nivel, en el periodo exacto (sin reintentos; sin datos, se omite). Se fija en `data/legislatura/territorios-balance-base.json` y se guarda cada día en `data/AAAA-MM-DD/territorios-balance.json`. Es un fichero aparte de `territorios-base.json` porque este no guarda puestos ni textos y no se reescribe. Los fallos no ponen el job en rojo.
- `dato_actual` guarda `contexto_historico` en `data/AAAA-MM-DD/indicadores.json` cuando no es nulo (la copia de hoy es anterior al cambio y no lo lleva).
- `feed.py` → `site/feed.xml` (Atom 1.0, sin red, últimos 30 días): novedades por día, récords nuevos, titulares verificados por día y revisiones por día. Enlazado desde la portada (`<link rel="alternate">` y «Suscríbete (RSS/Atom)»). Último paso del workflow. Tests en `test_feed.py`.
- Balance territorial ampliado: además de los 28 principales, entran los indicadores que `consultar_territorio` lista para una comunidad y una provincia (`ids_territoriales`), y `territorios/diferencias.html` compara la dispersión entre territorios (coeficiente de variación, o desviación típica si hay valores no positivos) en la base y ahora, sin valorarla.
- Gráficas pequeñas (`sparkline`: España, media UE y línea base) en cada indicador; `site/legislatura/europa.html` (España frente a la media UE en la base y ahora, tendencia y puesto entre los 27; `ue-base.json` fijado y `ue.json` diario).
- `desgloses.py` → `site/legislatura/desgloses.html`: 7 desgloses por sexo y edad de Eurostat (`consultar_eurostat`; `desgloses-base.json` fijado con el primer dato recogido, `desgloses.json` diario). Sin valorar; la brecha salarial solo trae España (Eurostat no da la media UE). Se quitó `grafica` (la sustituye `sparkline`).
- `municipios.py` → `site/legislatura/municipios/`: 155 municipios (>= 50.000 habitantes y las 52 capitales; lista fijada en `municipios.json`), ficha por código INE (`consultar_territorio` con `detalle: todo` da valor y periodo numéricos), base fijada `municipios-base.json` (primer dato recogido: el MCP no archiva municipios) y copia diaria compacta (~484 KB; `en_espana` se abrevia solo si cumple el patrón entero, como lista, sin ambigüedad). CSV por territorio, por municipio y combinados (`datos.csv`) con la nota CC BY 4.0.
- Los titulares verificados se agrupan en el feed por `verificado_el` (los anteriores al cambio, por la fecha del titular). El día en que las copias empiezan a traer `contexto_historico` no se emiten récords, para no dar todos los vigentes como nuevos.
- Fuera: avisos por redes sociales (descartados salvo que se decida publicar fuera). Los indicadores territoriales se toman de la ficha de Madrid: los que solo tenga otro territorio no entran.

### Fase 6: Mejoras y extensiones (propuesta del 10-12-2026, por prioridad)

**6.1 Que nada engañe (primero).**
- **Estacionalidad.** Los indicadores mensuales con estacionalidad (paro registrado, afiliación, turismo…) comparan hoy el último dato con el del 29-N, y el cambio puede ser solo de calendario. Valorarlos por su variación interanual (ahora frente a hace un año, comparada con la misma en la base) o marcar «estacional». Afecta a `valorar`, a la portada y a los territorios.
  **Hecho (10-12-2026):** `fuerza_estacional` (media móvil centrada 2×12 o 2×4, parte estacional por mes o trimestre, fuerza = 1 - var(resto)/var(estacional+resto); estacional desde 0,6) fijada en `data/legislatura/estacionales.json` con la serie del primer día (127 de 286 mensuales y trimestrales). Un estacional con otro mes o trimestre que la base se valora por su ritmo interanual (`valoracion`, que usan la portada, `novedades` y `feed.py`); en territorios y municipios sale `sin_valorar` con marca.
  Además: `interanual` en cada fila, en las páginas y en `datos.csv` (`interanual_base`, `interanual_ahora`, con la serie actual). Fuera: los 7 indicadores nuevos del catálogo y la copia de hoy no traen `variacion_anual` del MCP hasta la próxima copia; las series con saltos anuales (pensiones, salario mínimo) salen estacionales.
- **Revisiones mezcladas.** Marcar cuándo el cambio frente a la base viene sobre todo de una revisión del pasado y no de un dato nuevo (enlazar con `memoria.py`).
- **Estado de los datos.** Página `site/estado.html` con los fallos no críticos de cada bloque (territorios, UE, desgloses, municipios, titulares) y cuándo se actualizó cada uno por última vez, sin tener que mirar el log de Actions.
  **Hecho (12-12-2026):** `estado.py` → `site/estado.html`, último paso del workflow tras `feed.py`. `anotar` (en `legislatura.py`) guarda en `data/estado.json`, por script y bloque, `ultima_ejecucion`, `ultima_sin_fallos`, `n_fallos` y los 20 primeros motivos (solo fechas, sin horas, para no generar un commit por ejecución); lo llaman `legislatura.py`, `memoria.py`, `oficial.py` y la recogida diaria de `titulares.py` (no `--pendientes`, `--extraer` ni `--verificar`). La página añade la recogida del MCP (`sobre_los_datos`, con aviso si algo no está al día; si la llamada falla, conserva el último dato y lo dice, sin poner el job en rojo), las copias diarias de `data/AAAA-MM-DD/` y la vigilancia de titulares. Tests en `test_estado.py`.
- **Despliegue.** Un reintento en `deploy-pages` para el error transitorio «No artifacts named github-pages» (visto el 10-12-2026).
  **Hecho (12-12-2026):** el paso Publicar lleva `continue-on-error`; si falla, espera 30 s y lo repite en «Publicar (reintento)» (sin `continue-on-error`: si también falla, el job queda en rojo). La URL del environment es la del que haya funcionado.

- **Redondeo de `cambio`**: 84,00 → 84,05 años se mostraba como «84,0 → 84,1» y «Cambio: +0,0» (0,05 redondeado a la baja en coma flotante).
  **Hecho (12-12-2026):** `redondear` (`Decimal` con ROUND_HALF_UP, que en los negativos aleja del cero) lo usan `cambio`, que también resta en `Decimal`, y el `sin_cambio` de `valorar`, para que coincidan.

**6.2 Seguimiento del Gobierno y del Parlamento (MCP, sin usar aún).**
- **BOE diario** (`en_directo`, `boe_de_hoy`): leyes, decretos-ley y nombramientos de la XVI, con lista acumulada y entrada en el feed.
  **Hecho (13-12-2026):** `oficial.py` → `site/boe.html`. Un fichero por día en `data/boe/AAAA-MM-DD.json` desde el 30-11-2026 (incremental e idempotente): sección I completa y, de los nombramientos, solo los de la sección II.A cuyo título empieza por «Real Decreto». Un día pasado sin BOE se guarda como `{"sin_boe": true}`; hoy sin BOE no se guarda (puede salir luego); un error no guarda nada y se reintenta. La página lleva el recuento por tipo (estatales y autonómicas, con `clasificar`), la lista acumulada de leyes, leyes orgánicas y reales decretos-ley estatales, los nombramientos y ceses por real decreto y lo demás de la sección I de los últimos 14 días, con aviso si el MCP recortó la lista. Feed: entrada `boe` por día. Fuera: la sección II.A que no es real decreto (universidades, jueces), las secciones III a V, y las votaciones y los presupuestos de este apartado.
- **Votaciones por grupo** (`buscar_votaciones`): balance de cada grupo en la XVI (con el Gobierno, votaciones ajustadas, derrotas). **Hecho (15-12-2026)** en `votaciones.py` y `site/votaciones.html`: cierre de la XV, balance de la XVI día a día, derrotas, ajustadas y coincidencia; «con el Gobierno» queda para cuando haya Gobierno investido.
- **Presupuestos** (`presupuestos_del_estado`): aprobados o prorrogados, y gasto por políticas en la base y ahora. **Hecho (22-12-2026):** `presupuestos.py` → `site/presupuestos.html` (red, antes de `feed.py`): situación, gasto por políticas y por ministerios, otros ejercicios; la base es el primer día recogido (`data/legislatura/presupuestos-base.json`, no el 29-N) y la copia `data/presupuestos/AAAA-MM-DD.json` solo si cambia lo que se muestra. No compara aprobados con prorrogados (distinto `incluye_la_seguridad_social`). Entrada en el feed y el semanal solo si cambia el ejercicio o la situación.
- **Contratos y subvenciones** (`contratos_y_subvenciones`): totales por mes y las mayores adjudicaciones. **Hecho (22-12-2026):** `contratos.py` → `site/contratos.html` (red, antes de `feed.py`; cinco vistas cada día, una foto por ventana móvil de 12 meses en `data/contratos/AAAA-MM.json`, base = primera foto en `data/legislatura/contratos-base.json`; mayores contratos, convocatorias, concesiones y beneficiarios; entrada en el feed por ventana nueva; bloque «contratos» en `estado.html`).
- **Informes de organismos** (`informes_de_organismos`): Banco de España, BCE y OCDE en el calendario y el feed. **Hecho (22-12-2026):** `informes.py` (red, una vez al día; `data/informes/AAAA-MM-DD.json` solo si cambia y acumulado `publicados.json`), sección «Informes de organismos» en `calendario.html` y entradas en el feed y el semanal. Solo organismos oficiales (Banco de España, BCE, OCDE, FMI, Comisión Europea, AIReF y CNMC); fuera OCU, Funcas y los textos hechos con IA.

**6.3 Más contexto para cada cifra.**
- **Presidentes** (`comparar_presidentes`): cómo se movió cada indicador principal con Aznar, Zapatero, Rajoy y Sánchez, sin valorar a nadie. **Hecho (22-12-2026):** `presidentes.py` → `site/presidentes.html` (red, antes de `feed.py`; tabla de mandatos y detalle de cada indicador; copia en `data/presidentes/AAAA-MM-DD.json` solo si cambia; sin `mejor_si`, sin orden ni color por resultado; entrada en el feed solo si cambia la lista de presidentes; bloque «presidentes» en `estado.html`).
- **Calendario** (`proximas_publicaciones`, que ya se guarda): qué se publica esta semana y qué páginas cambiarán. **Hecho (15-12-2026):** `calendario.py` → `site/calendario.html` (sin red, antes de `buscador.py`): última copia de `proximas_publicaciones.json` por semana ISO desde hoy, con «páginas que cambiarán» ligadas por id (área del informe, balance por territorio y bolsillo vía `bolsillo.alimenta`: ingredientes de vivienda, salario mínimo e `ipc-`); «A fondo» no se liga porque no hay relación por indicador. Bloque «Esta semana se publica» en la portada y enlace desde el semanal.
- **Resumen semanal**: cada lunes, página y entrada del feed con lo que cambió (datos nuevos, récords, revisiones, titulares verificados, BOE).
  **Hecho (13-12-2026):** `semanal.py` → `site/semanal/AAAA-Wnn.html` e `index.html` para cada semana ISO completa (su domingo es anterior a hoy) con alguna copia diaria; la primera, 2026-W50, sale el 14-12. La lógica está en `feed.py` (`semanas`, `contenido_semana`, `entradas_semanales`) y no guarda nada nuevo en `data/`. Datos nuevos es el cambio neto (última copia anterior al lunes, o la primera de la semana si no hay, frente a la última), con el recuento de valoraciones frente a la línea base del 29-N; récords (solo el último por indicador), revisiones, titulares verificados, BOE, parámetros y Gobierno son los de los días de la semana. La página muestra todo (el tope de 30 es solo del feed), enlaza la semana anterior y la siguiente y cierra con el calendario de la semana siguiente (`proximas_publicaciones.json`). Feed: entrada `semanal` con id estable por semana y fecha del lunes siguiente. «Semanal» en la nav de `cunadeitor.py` y `estado.py`. Tests en `test_semanal.py`.
  «Semanal» está también en la nav de `metodologia.py`; las demás páginas (memoria, titulares, BOE…) llevan menús cortos y no lo enlazan. **Hecho (15-12-2026):** el calendario de la semana en curso en la portada (bloque «Esta semana se publica») y la página `calendario.html` con «qué páginas cambiarán». Correcciones del mismo día: `entradas_records`, las novedades y `memoria.revisiones` comparan cada indicador con su última aparición anterior (un indicador recién entrado en el catálogo no genera récord, y uno que falta un día no pierde su cambio); el feed y la semana no muestran el `aviso` de `contexto_historico` y llaman a `sin_dato_nuevo` «mismo periodo que la línea base, cifra revisada»; `dato_actual` guarda `nombre` para los indicadores sin línea base.

**6.4 Verificación.**
- **Titulares**: reconocer cifras escritas con palabras («un millón», «la mitad») y quitar los «puntos» deportivos del filtro. Publicar qué parte sale no comprobable y por qué, para ajustar el filtro. **Hecho (23-12-2026):** `puntuacion_cifras` reconoce cifras con palabras («un millón», «mil millones», «la mitad de», «uno de cada cuatro») y descarta los «puntos» de deporte y bolsa y los marcadores con guion largo; las extracciones sin cifras llevan `categoria` (`CATEGORIAS`) y la página publica «Lo que no se puede comprobar» por categoría. La verificación no se hacía nunca porque la tarea en la nube recibe un 403 del proxy al llamar a comovaespana.es: ahora la hace Actions (`titulares.py --verificar`, `continue-on-error`) y anota sus fallos en el bloque «verificacion» de `estado.json`.
- **Promesas**: `promesas/` sigue vacía. Cargar los programas cuando se tengan las fuentes (URL de cada programa); no se inventa ninguna.
- **Declaraciones**: proponer en `declaraciones/` las declaraciones relacionadas con cifras ya verificadas en titulares.

**6.5 Uso.**
- **Buscador** en la web: índice JSON estático y JS mínimo, sin dependencias (indicadores, territorios, municipios).
  **Hecho (13-12-2026):** `buscador.py` → `site/buscar.html` y `site/buscar.json` (sin red, después de `semanal.py`). Índice `{t, g, u, d}` con los indicadores con línea base (ancla en `legislatura/<área>.html`; los que no la tienen no se sabe en qué área están y no se incluyen), comunidades, provincias, municipios con página, parámetros oficiales (cada fila de `parametros.html` lleva ahora `id="<grupo>-<parámetro>"`) y las páginas principales y las áreas de la legislatura. La búsqueda es del lado del cliente: sin distinguir mayúsculas ni tildes, todas las palabras en título o contexto; primero el título que empieza por la consulta, luego palabra que empieza, luego el resto; máximo 50 resultados; `?q=` compartible. Sin `innerHTML`. «Buscar» en los menús completos y formulario GET en la portada. Tests en `test_buscador.py`.
- **Comparar dos territorios** en una página, a partir de los CSV.
- **Feed por territorio** (comunidad, provincia o municipio).
  **Hecho (13-12-2026):** `feed_territorios.py` → un Atom junto a cada una de las 226 páginas (`site/legislatura/territorios/ccaa-….xml`, `prov-….xml` y `site/legislatura/municipios/muni-….xml`), sin red y después de `feed.py` en el workflow. Una entrada por día y territorio (id `TAG/territorio/<página>/<fecha>`) con los indicadores cuyo periodo o valor cambió frente a su última aparición anterior en ese territorio, no solo frente a la víspera; uno que no había aparecido nunca no es novedad, y un cambio solo de puesto tampoco (si hay dato nuevo se muestra el puesto antes → ahora). Los periodos de municipios en texto («noviembre de 2026») se normalizan para no confundir un cambio de formato con un dato. Mismo periodo y otro valor sale como «revisado». La valoración frente a la línea base sale de `balance_territorio` y `filas_municipio` (estacionales: «sin valorar»); cada fila enlaza el ancla de su página. Lee los últimos 30 días más 30 de margen para la aparición anterior (una anterior más antigua se trata como nueva) y cada fichero una sola vez. Sin entradas, `updated` es la fecha de la primera copia. `<link rel="alternate">` y «Suscríbete (RSS/Atom)» en cada página, una frase en los dos índices y el feed principal en la portada de la legislatura. `feed.render` admite id, título, subtítulo y enlaces. Tests en `test_feed_territorios.py`.
- **Móvil y accesibilidad**: tablas con desplazamiento, contraste y texto alternativo en todas las gráficas.
  **Hecho (2026-12-14):** `pagina.py` (sin red, sin importar otros scripts) reúne el estilo común, el menú completo (14 secciones, con `aria-current`), el enlace «Saltar al contenido», `<main id="contenido">` y `preparar`, que mete cada `<table>` en `div.tabla` (desplazamiento horizontal, sin duplicar) y pone `scope` a los `th`. Las plantillas de todos los scripts (legislatura y territorios, memoria, promesas, titulares, verificar, semanal, afondo, bolsillo, buscador, estado, oficial, metodología, erratas y portada e índice de informes) salen de ahí, con sus pies, licencias y enlace a Erratas intactos. Foco visible, `overflow-wrap`, zona táctil del menú de 24 px y contraste calculado en un test (≥ 4,5 en texto, ≥ 3 en líneas de gráficas). Encabezados sin saltos en las áreas de legislatura, territorios y municipios (anclas sin cambiar). Medido en Edge a 375 px con las páginas generadas con los datos actuales: ninguna pasa de 375 (antes se salían index 389, europa 538, desgloses 405, bolsillo 399, parámetros 445, estado 463 y semanal 405). Apartado «Accesibilidad» en la metodología: qué se ha comprobado y que no se ha probado con lectores de pantalla ni hay auditoría externa. `test_pagina.py` genera las páginas de cada script (sin red) y comprueba un h1, encabezados sin saltos, un `<main>`, salto a un id existente, tablas con contenedor, ids únicos y enlaces del menú que resuelven.

**6.6 Mantenimiento.**
- **Crecimiento de `data/`**: ~1,4 MB/día sin comprimir. Opciones: copias completas solo de los últimos 90 días y diferencias después, o mover el histórico a un release mensual. Decidir antes de que pese.
  **Hecho (2026-12-14):** medido: `data/` crece ~1,9 MB al día (un año ≈ 660 MB en disco, pero solo unos pocos MB en git, que comprime por diferencias). Lo que pesaba era la memoria: `cargar_copias` (`legislatura.py`) con 365 copias simuladas ocupaba 1.126 MB. Ahora los campos que no cambian entre copias (serie, contexto…) comparten objeto con la última aparición del indicador (comparados con su tipo, así que 6 y 6.0 no se confunden): 50 MB (pico de 56 MB) y resultado idéntico (json, `revisiones`, `novedades_por_copia`, récords e `historico`); la carga pasa de ~8 s a ~11-13 s y `feed.entradas` tarda 40-46 s con el año simulado. Los consumidores (`legislatura`, `feed`, `semanal`, `memoria`) no modifican las copias en el sitio. **Decisión:** se conservan todas las copias y no se mueve ni se reescribe nada de `data/`; volver a mirarlo si `feed.py` pasa de un minuto (hoy < 1 s; con un año simulado, ~40 s).
- **Actions en Node 20**: subir las versiones de checkout y pages antes de que GitHub las retire.
  **Hecho (2026-12-14):** `checkout@v7`, `configure-pages@v6`, `upload-pages-artifact@v5` y `deploy-pages@v5` (las dos veces) en `diario.yml`, y `checkout@v7` en `contrato.yml`; todas corren en Node 24. Se comprobó que seguimos usando solo `path` (upload-pages-artifact) y `page_url` (deploy-pages), que existen en sus `action.yml`, y que ningún script escribe ficheros ni carpetas ocultas en `site/` (el artefacto ya no los sube).
- **Línea base imposible (22-12-2026):** `sin-base.json` fija los indicadores cuyo historial empieza después de BASE_LIMITE y no se vuelven a pedir. Pendiente: revisarlos de vez en cuando por si el MCP rellena el historial hacia atrás.

**6.7 Más fuentes del MCP (revisadas el 10-12-2026, sin usar aún).**
- **Parámetros oficiales** (`parametros_oficiales`): salario mínimo, IPREM, IRAV, IRPH, pensiones, cotización, impuestos y energía. Copia diaria; cuando uno cambia (por BOE), entrada en el feed con la norma y su enlace. Página con el valor en la base y ahora.
  **Hecho (13-12-2026):** `oficial.py` → `site/parametros.html`. Base fijada una vez en `data/legislatura/parametros-base.json` (con `recogido`) y copia en `data/AAAA-MM-DD/parametros.json` solo si cambia (valor, texto o norma) frente a la última copia; sin horas ni `actualizado`. Sin valorar. Feed: entrada `parametros` por día de copia con cambios (antes → ahora, norma y enlace; la primera se compara con la base). Las copias y los bloques del script salen en `estado.html`.
- **El bolsillo** (`calculadoras` y `datos_a_fondo`): unos pocos perfiles fijos y declarados (por ejemplo, sueldo mediano, hogar con hijos o pensionista; inflación por tipo de hogar y comunidad). Se calculan en la base y ahora: «lo que ha subido la vida», «sueldo frente a precios», «años de sueldo para un piso» y cuota de hipoteca. Sin valorar; los perfiles se explican en la página.
  **Hecho (14-12-2026):** `bolsillo.py` → `site/bolsillo.html` (después de `oficial.py` en el workflow). Cinco bloques con su fallo anotado (`hogares`, `comunidades`, `vida`, `sueldo`, `vivienda`): (1) `datos_a_fondo` `inflacion_por_hogar`, los 21 hogares por renta, edad, tipo de hogar y vivienda (5 + 4 + 8 + 4) más el total de «este cálculo» y el IPC oficial al lado (cálculo propio del MCP, no estadística oficial; no se usa `calcular_tu_inflacion`, que da otro total), y `mapa_de_la_inflacion`, el IPC oficial de las 19 comunidades (no un cálculo por hogar); si falta un dato o no es del tipo esperado, una sección está incompleta, hay claves repetidas o no hay 19 comunidades, es un fallo anotado: se conserva la copia anterior y no se fija la base (la validación es estricta también en las copias posteriores). La base es el primer dato recogido, fijado una vez en `data/legislatura/bolsillo-base.json`, y mientras el periodo sea el de la base la página dice «todavía no hay un mes nuevo». (2) `calculadoras` «lo que ha subido la vida», 1.000 € desde 2019 y desde 2023 (se comprueba que `desde` y `hasta` son el mismo mes; avisa si el IPC es un avance). (3) Salario mínimo frente a precios desde 2023, con el SMI mensual (14 pagas) de la serie guardada en `indicadores.json` en el mes de partida y en el de llegada; si la serie no llega, se omite. No se usa el salario medio (su último dato es de 2024). (4) Vivienda: cuota de una hipoteca de ejemplo (150.000 €, 25 años, euríbor a 12 meses más 1 punto, préstamo francés) y años de sueldo para un piso de 90 m², calculados aquí con la línea base y con el último dato guardado; el «ahora» se coteja con la calculadora (argumentos explícitos desde las constantes; la del piso solo fija los metros, para probar también los ingredientes) y, si difiere más del redondeo (1 € la cuota, 0,05 años el piso) o falla, se anota el fallo y se conserva el último «ahora» cotejado con su fecha; solo si nunca hubo uno no se publica. El piso mezcla el precio de 2026 con el salario de 2024 y la página lo avisa. Cada bloque guarda `recogido` (la fecha en que se obtuvo el valor), que no cuenta como cambio. Copia en `data/AAAA-MM-DD/bolsillo.json` solo si cambia (sin horas). Para no repetir las llamadas, un bloque recogido sin fallos hoy (según `data/estado.json`) no se vuelve a pedir: una primera ejecución hace 7 llamadas y las siguientes del día, ninguna. Un fallo no pone el job en rojo; la página usa la última copia buena y dice de cuándo es. Feed y resumen semanal: entrada `bolsillo` cuando llega un mes nuevo de inflación por hogar, con todos los hogares antes → ahora. Menú «Bolsillo», entrada en el buscador, sección 7 de la metodología y `test_bolsillo.py`. Fuera: perfiles de renta o de sueldo propios (mediano, pensionista), la inflación por hogar y comunidad a la vez, la serie mes a mes de cada hogar, el sueldo medio, el cotejo de la base del 29-N con las calculadoras (solo dan el cálculo de hoy) y las otras calculadoras (IRPF, alquiler, jubilación…).
- **A fondo** (`datos_a_fondo`), con copia semanal y página cada uno:
  - ejecución de la inversión del Estado (seguimiento del Gobierno);
  - embalses;
  - generación eléctrica;
  - precios y consumo de alimentos;
  - zonas tensionadas;
  - viviendas sin residentes;
  - pirámide de población;
  - nacidos en el extranjero.
  **Hecho (14-12-2026):** `afondo.py` → `site/fondo/` (índice y ocho páginas: inversión, embalses, electricidad, precios de alimentos, consumo de alimentos, zonas tensionadas, viviendas sin residentes y población, que junta la pirámide y los nacidos en el extranjero: nueve llamadas a `datos_a_fondo`), después de `bolsillo.py` en el workflow. Dirigido por la tabla `TEMAS` ({tema, slug, título, llamadas, validar, resumir, render}). Recogida semanal: un tema se pide si han pasado 7 días o más desde su última recogida correcta (`data/estado.json`, script `afondo`; solo se anotan los temas intentados), si la última falló o si no hay datos; un push normal no llama a nada y un tema caído no afecta a los demás ni pone el job en rojo. Validación estricta antes de guardar (tipos, números finitos, listas completas, claves únicas y sumas): un dato raro es un fallo anotado, se conserva la copia anterior y no se fija la base. La base es el primer dato recogido (`data/legislatura/fondo-base/<tema>.json`, con `recogido`) y las copias `data/fondo/<tema>/AAAA-MM-DD.json` solo si el contenido cambia, en JSON compacto y sin los textos si son los de la base. Tamaño: la base entera ocupa unos 35 KB; las copias, unos 380 KB al año (precios ~170 KB con 52 copias, zonas ~100 KB suponiendo 6 cambios de lista, electricidad ~27 KB, embalses ~44 KB, consumo ~21 KB, inversión ~9 KB, población ~5 KB, viviendas 0: es el Censo de 2021). Cada página: qué mide, el dato más reciente con su periodo, avisos del MCP sin instrucciones (`sin_instrucciones`), base frente a ahora con el periodo de cada uno (si coinciden, «todavía no hay un dato nuevo»), tablas con `th scope`, fuente con enlace y licencia (la de Red Eléctrica en electricidad). Inversión: año en curso frente a la misma fecha del anterior, y años cerrados aparte (provisionales marcados, sin compararlos con el año a medias); embalses: avisa de que es estacional y no da tendencia (la respuesta no trae el dato de hace un año para el total ni las cuencas, solo por embalse en los más llenos y vacíos, que no se muestran); electricidad: el reparto por comunidades lleva otro periodo y lo dice; precios: origen y Mercas de una semana y los que más suben y bajan de otra, sin márgenes; zonas: lista completa en `<details>` y los municipios que entran y salen frente a la copia anterior y a la base; viviendas: «sin residentes» y «vacías» con las dos cifras y dos tablas provinciales (el INE las publica en tablas distintas y difieren en unas pocas viviendas); población: pirámide SVG accesible con tabla. `estado.py`: bloque por tema, que avisa solo pasados 8 días. Feed y resumen semanal: una entrada `afondo` por tema y día con la cifra principal antes → ahora (en zonas, los que entran y salen); solo si esa cifra cambia. «A fondo» en los menús completos, las nueve páginas en el buscador, sección 8 de la metodología (Fuentes pasa a la 9) y `test_afondo.py`. Validación con mínimos razonables en las listas (provincias, 52, y grupos de edad contiguos sí exactos); un recuento distinto de la base sale «no estaba» o «ya no está»; «todavía no hay un dato nuevo» solo si no cambia nada de lo guardado, y un valor distinto del mismo periodo sale «cifra revisada». Un tema que falla se reintenta una vez al día como mucho; en población, la llamada que salió bien queda en `data/fondo/poblacion/pendiente.json` hasta que salgan las dos. Los datos de Red Eléctrica no van con CC BY 4.0 y la página cita su licencia con el último mes y la fecha de recogida. Fuera: los más llenos y los más vacíos de los embalses, `pagado` de la inversión, el detalle por municipio de las viviendas, la serie semanal de cada precio, y la comparación de la pirámide con otros años en gráfica.
- **Titulares: más cobertura**: el servidor clasifica casi todo en «actualidad» (494 de 545 noticias el 14-12-2026) y solo se leen las 25 primeras de cada tema; buscar además por palabra (paro, inflación, PIB, vivienda…) con `consulta`, vigilando el tope de 60 grupos por tanda.
  **Hecho (15-12-2026):** `titulares.py` recoge, además de los cuatro temas, 23 palabras sueltas (`CONSULTAS`: millones, euros, por ciento, sube, paro, IPC, vivienda…; no se usan frases porque el servidor une las palabras ni «%», que da «demasiado extensa»), en serie y con el mismo reintento por límite. Un titular que sale por tema y por palabra se guarda una vez con su origen de tema; los que solo salen por palabra llevan la clave `consulta`, y un fallo se anota como `consulta palabra`. Medido el 15-12: unos 49 candidatos nuevos al día que antes no se veían. Entrada nueva en `contrato.py` y lista de palabras en la metodología.
- **Luz** (`en_directo`, `precio_luz_pvpc` y `precio_luz_mayorista`): precio diario desde la base, con gráfica.
- **Gobierno** (`gobierno` y `seguimiento_del_gobierno`):
  - Copia diaria del Gobierno; cuando cambia un ministro o una cartera, entrada en el feed.
    **Hecho (13-12-2026):** entrada `gobierno` en el feed, comparando el bloque `gobierno` de `data/AAAA-MM-DD/politica.json` entre copias consecutivas que lo tengan (clave `nombre`, incluido el presidente): quién entra, sale o cambia de cargo, sin valorar. Una copia sin el bloque no cuenta como cambio. Lo demás de «Gobierno» (días en funciones, marcador de doce datos, quién gobierna en cada comunidad) sigue pendiente.
  - Días en funciones frente a otras legislaturas.
  - El marcador de doce datos desde la toma de posesión, al lado del nuestro desde el 29-N.
  - En cada página de comunidad, quién gobierna allí (`ver: comunidades`), como contexto.
- **Elecciones por territorio** (`resultados_elecciones` con `lugar`): el resultado del 29-N y su cambio frente a 2023 en cada página de comunidad, provincia y municipio, como contexto, sin cruzarlo con los indicadores.
- **CIS en el tiempo** (`barometro_cis`, `problemas_en_el_tiempo`): los principales problemas y la valoración de la economía en cada barómetro desde el 29-N, frente a la base fijada.
- **Parlamento Europeo** (`parlamento_europeo`): qué votó cada partido español en las votaciones finales del Pleno, con un recuento por partido. **Hecho (23-12-2026):** `europeo.py` → `site/europeo.html` (red, antes de `feed.py`; resumen en `data/europeo/resumen/` sin el porcentaje individual de los eurodiputados, un fichero por día de Pleno en `data/europeo/votaciones/`, incremental con recogida por meses y tramos partidos si vienen recortados; nuestro recuento por partido junto al de la fuente; entrada de feed y sección del semanal por día de Pleno; bloque «europeo» en `estado.html`).
- **Historias de ciudades** (`historias`): enlazar desde cada página de municipio las historias en las que sale (renta y edad, paro y renta…), con su aviso de que una correlación no explica la causa.
- **Banco de España** (`consultar_bde`): más profundidad financiera (crédito nuevo, tipos de las hipotecas nuevas, morosidad), como los desgloses de Eurostat.
- **Calidad del MCP** (`sobre_los_datos`): las erratas y las revisiones que publica la web, enlazadas a `memoria`. La hora de `control_de_calidad.recogida` va en la página de estado: si el MCP lleva días sin recoger, se avisa en vez de dar por nuevo lo que no lo es.
- Descartados por ahora:
  - `donde_vivir`, porque sus pesos son una opinión;
  - `estudios_consumo` (OCU), porque no es oficial; solo entraría aparte y con aviso;
  - `fuentes_lgtbi`, `problemas_de_suministro`, avisos y terremotos, porque quedan fuera del seguimiento.

**6.8 Producto y confianza.**
- **Metodología**: una página `metodologia.html` con:
  **Hecho (13-12-2026):** `metodologia.py` → `site/metodologia.html` (sin red, antes de `estado.py`). Siete secciones con ancla: línea base de cada bloque, cómo se valora (con las constantes de estacionalidad), verificación, qué hace una IA y qué no, qué se guarda y las revisiones, limitaciones y fuentes. Si existe `linea-base.json`, dice cuántos indicadores la tienen y el rango de ediciones. Enlazada en la navegación de la portada y de estado y en el pie de legislatura (también territorios y municipios), memoria, promesas, titulares y verificaciones. Fuera, todavía: fe de erratas, JSON por página, tarjetas para compartir e iframe.
  Contenido:
  - qué es la línea base de cada bloque (29-N archivado o primer dato recogido);
  - cómo se valora y por qué hay indicadores neutrales;
  - qué hace una IA (la extracción de titulares) y qué no;
  - las fuentes y la licencia.
- **Fe de erratas propia**: un registro de los errores de Cuñadeitor corregidos (fecha, qué estaba mal y desde cuándo), enlazado en el pie.
  **Hecho (2026-12-14):** `data/erratas.json` (a mano: `id`, `titulo`, `publicado`, `corregido`, `que`, `correcto`, `como` y `paginas` con URL relativa) con las cuatro erratas conocidas (récords falsos del feed, indicadores estacionales, redondeo de la esperanza de vida y «Legislatura XV»). `erratas.py` (sin red, antes de `feed.py` en el workflow) valida el fichero (campos, fechas ISO, publicado ≤ corregido, ids únicos, URL interna) y, si falla, sale con error sin escribir la página; genera `site/erratas.html`, con las más recientes primero, un ancla por id, qué no se incluye y cómo avisar (incidencias de GitHub). El pie de todas las páginas enlaza a `erratas.html` (no el menú); entrada `errata` en el feed en su fecha de corrección, sección «Correcciones» en el resumen semanal, la página y cada errata en el buscador, y una frase con enlace en la metodología. Regla: al corregir un error que se llegó a publicar, añadir su entrada en `data/erratas.json`. Tests en `test_erratas.py`.
- **Datos en JSON** además de CSV, por página, para quien quiera reutilizarlos.
- **Tarjetas para compartir**: etiquetas Open Graph (título, descripción y la cifra principal) en cada página de indicador, territorio y municipio.
- **Insertar en otra web**: una tarjeta mínima por indicador y territorio para usar en un iframe, como la que ofrece el MCP (`insertar_en_tu_web`).
- **Vigilancia de la tarea de titulares**: la página de estado muestra la última extracción y la última verificación (por fechas de `data/titulares/`). Si pasa más de un día sin ninguna, se ve.
  **Hecho (12-12-2026):** `estado.html` muestra los pendientes, la última extracción y la última verificación, y avisa solo si el pendiente más antiguo es de hace más de un día: se mide así, y no por la última extracción o verificación, porque un día sin candidatos, o sin cifras comprobables, no es una avería.
- **Prueba de contrato semanal** con el MCP: un job que llama una vez a cada herramienta que usamos y comprueba las claves que leemos. Completa «Vigilar el MCP» (sección Calidad).
  **Hecho (2026-12-14):** `contrato.py` (sin dependencias) y `.github/workflows/contrato.yml` (miércoles 06:41 UTC y a mano, `contents: read`, sin push). La tabla `CONTRATO` tiene una entrada por forma de uso (57 entradas, 58 llamadas, ~10-15 s): comprueba antes con `tools/list` que la herramienta existe, que seguimos enviando solo argumentos que siguen en su esquema y que no hay obligatorios nuevos, y después las claves y los tipos que cada script lee (para bolsillo, afondo y `oficial.normalizar_parametros` pasa la respuesta por la función que ya la valida). Resultado por entrada: bien, roto (con la clave y el script), sin respuesta (2 reintentos) o no comprobable (lista vacía o sin datos). Sale con 1 si algo está roto o no responde nada; resumen en `$GITHUB_STEP_SUMMARY`. `test_contrato` (con mocks) falla si un script llama a una herramienta que no está en la tabla.

**Orden recomendado:** estacionalidad → estado de los datos (con la recogida del MCP y la tarea de titulares) y reintento del despliegue → metodología → BOE diario, parámetros oficiales y cambios de Gobierno en el feed → resumen semanal → buscador y feed por territorio → el bolsillo y «a fondo» → crecimiento de `data/`. El resto, después.

### Calidad (transversal)

- Tests en CI (GitHub Actions).
- **Vigilar el MCP**: guardar cada día la lista de tools y sus esquemas (`tools/list`) y avisar si cambian, antes de que algo se rompa en silencio.
