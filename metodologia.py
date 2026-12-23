#!/usr/bin/env python3
"""Metodología (site/metodologia.html): cómo se calcula y qué hace una IA y qué no. No pide nada a la red.

Las cifras (fechas, umbrales, límites) salen de las constantes de los propios scripts, para que la página no se desfase.
Si existe data/legislatura/linea-base.json, añade cuántos indicadores tienen línea base y de qué ediciones.
Uso: python3 metodologia.py   (antes de estado.py, que se ejecuta el último)
"""
import pathlib
from html import escape

import municipios
from afondo import DIAS as DIAS_AFONDO, TEMAS
from contratos import RUTA_BASE as RUTA_CONTRATOS, fecha_es as fecha_corta_contratos
from presupuestos import RUTA_BASE as RUTA_PRESUPUESTOS, fecha_es as fecha_corta_presupuestos
from votaciones import AJUSTADA as AJUSTADA_VOT, RE_PERIODO, RUTA_XV, fecha_corta
from feed import DIAS as DIAS_FEED
from bolsillo import DESDE as DESDE_BOLSILLO, HIPOTECA, IMPORTE, PISO_M2, ingredientes, periodo_es, ultimos_indicadores
from legislatura import BASE_DIA, BASE_LIMITE, CORRELACION_MINIMA, UMBRAL_ESTACIONAL, leer
from oficial import BOE_DESDE, DIAS_RECIENTES, LIMITE as LIMITE_BOE, fecha_es
from titulares import CONSULTAS as CONSULTAS_TITULARES, MAX_CIFRAS_TITULAR, TEMAS as TEMAS_TITULARES
from verificar import TOLERANCIA
import pagina

REPO = "https://github.com/skaidan/cunadeitor"
PAGE = pagina.Plantilla(pagina.plantilla('', 'Metodología', 'Metodología', '<p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). Código: <a href="{repo}">{repo}</a> · <a href="erratas.html">Erratas</a></p>',
                                      css=''))


def num(x):
    return f"{x:.1f}".replace(".", ",")


def miles(n):
    return f"{n:,}".replace(",", ".")


def pct(x):
    return f"{round(x * 100)} %"


def frase_base(base, sin_base, sin_def=None):
    """Cuántos indicadores tienen línea base y de qué ediciones; vacío si todavía no existe el fichero."""
    if not base:
        return ""
    ediciones = sorted({b["edicion"] for b in base.values()})
    texto = (f" Hoy {miles(len(base))} indicadores tienen línea base, con ediciones del {escape(fecha_es(ediciones[0]))} "
             f"al {escape(fecha_es(ediciones[-1]))}.")
    if sin_def:
        texto += (f" {miles(len(sin_def))} indicadores tienen un historial que empieza después del {escape(fecha_corta(BASE_LIMITE))}: "
                  "se muestran con su dato actual, sin línea base ni valoración. Es una respuesta definitiva del MCP: se guardan en <code>data/legislatura/sin-base.json</code> "
                  "(solo se añaden ids, nunca se borran) y no se vuelven a pedir.")
    if sin_base:
        texto += f" Otros {miles(len(sin_base))} no se han podido pedir por un fallo pasajero del MCP y se reintentan en cada ejecución; quedan fuera de las valoraciones mientras tanto."
    return texto


def seccion_base(base, sin_base, sin_def=None):
    return (f"<h2 id=\"linea-base\">1. Qué es la línea base</h2>"
            f"<p>Cuñadeitor compara lo que dicen los datos hoy con lo que decían en la edición archivada más cercana al {escape(fecha_es(BASE_DIA))}, día de las elecciones generales (el 29-N), hasta el {escape(fecha_es(BASE_LIMITE))} como máximo. "
            f"Cada bloque fija su «línea base» de una forma distinta, según lo que permite la fuente:</p><ul>"
            f"<li><strong>Indicadores.</strong> La edición archivada de cada indicador más cercana al 29-N. El archivo del MCP empieza el "
            f"{escape(fecha_es(BOE_DESDE))}, así que casi siempre es la primera edición disponible; solo se acepta una edición como máximo del "
            f"{escape(fecha_es(BASE_LIMITE))}. Los indicadores que no tienen historial hasta esa fecha quedan fuera: sin saber cómo estaban, no se pueden valorar."
            f"{frase_base(base, sin_base, sin_def)}</li>"
            f"<li><strong>Comunidades, provincias y puestos entre los 27 países de la UE.</strong> No hay archivo por fecha: se pide una sola vez, "
            f"el primer día que se ejecuta, el valor del mismo periodo que tiene la línea base de ese indicador. Es el primer dato recogido y puede "
            f"incluir revisiones posteriores al 29-N. Para la UE, si Eurostat aún no tiene ese periodo, se prueba con los dos anteriores.</li>"
            f"<li><strong>Desgloses por sexo y edad, municipios y parámetros oficiales.</strong> Tampoco hay archivo: la línea base es el primer dato "
            f"recogido, con su fecha. En los municipios (los de {miles(municipios.UMBRAL)} habitantes o más y las capitales de provincia), el MCP solo "
            f"da el último dato.</li>"
            f"<li><strong>Barómetro del CIS.</strong> El último barómetro anterior al 29-N, fijado una vez; se compara con el más reciente.</li>"
            f"<li><strong>Política.</strong> El balance desde el inicio del Gobierno (toma de posesión del 17-11-2023) hasta el 28-11-2026 se pide una vez y es contexto, no línea base. "
            f"Lo posterior al 29-N (normas, votaciones, escaños, Gobierno) se guarda cada día.</li></ul>")


def seccion_valoracion():
    return (f"<h2 id=\"valoracion\">2. Cómo se valora</h2>"
            f"<p>Cada indicador del catálogo lleva un campo <code>mejor_si</code> que dice si es mejor que suba, que baje o ninguna de las dos cosas (indicador neutral). Con la línea base y el último dato, "
            f"una regla fija en el código da una de estas valoraciones:</p><ul>"
            f"<li><strong>mejor</strong> o <strong>peor</strong>: el valor se ha movido en el sentido que el catálogo considera mejor o peor.</li>"
            f"<li><strong>sin cambio</strong>: el valor es el mismo tras redondearlo como se muestra (84,05 con un decimal es 84,1).</li>"
            f"<li><strong>sin dato nuevo</strong>: el periodo más reciente es el mismo que el de la línea base.</li>"
            f"<li><strong>sin valorar</strong>: falta algún valor, o el indicador es neutral y ha variado (si no varía, sale «sin cambio»).</li></ul>"
            f"<p>Hay indicadores neutrales porque subir o bajar no es en sí bueno ni malo (la población residente, por ejemplo, o el precio de la vivienda, "
            f"que ayuda a quien vende y perjudica a quien compra). Valorarlos sería dar una opinión; se muestran sin valoración.</p>"
            f"<p><strong>Series estacionales.</strong> Un indicador mensual o trimestral con al menos tres años de datos es estacional si la fuerza de su "
            f"patrón repetido es de {num(UMBRAL_ESTACIONAL)} o más (en una escala de 0 a 1) y ese patrón se repite de un año a otro (correlación de "
            f"{num(CORRELACION_MINIMA)} o más). Se calcula una vez, con la serie del primer día. Si su último dato es de un mes o trimestre distinto del "
            f"de la base, comparar los dos valores sería comparar calendarios: se compara el ritmo interanual (el cambio frente al mismo periodo un año "
            f"antes) de la base con el de ahora. Dice cómo ha cambiado el ritmo, no el nivel. En comunidades, provincias y municipios, un indicador "
            f"estacional en esa situación sale «sin valorar».</p>"
            f"<p class=\"aviso\">El dato dice qué pasó, no por qué ni quién lo causó. «Mejor» y «peor» no atribuyen el resultado a ningún gobierno, "
            f"partido ni medida.</p>")


def seccion_verificacion():
    return (f"<h2 id=\"verificacion\">3. Verificación de declaraciones, titulares y promesas</h2><ul>"
            f"<li><strong>Declaraciones.</strong> Cada cifra se coteja con el dato oficial publicado en la fecha en que se dijo, no con el de hoy. "
            f"Si no se puede comprobar en esa fecha, se muestra además, solo como orientación, si encaja con el dato actual (con un margen del "
            f"{pct(TOLERANCIA['exacta'])} si se dijo exacta y del {pct(TOLERANCIA['aproximada'])} si se dijo aproximada, en las cifras de nivel). "
            f"Las votaciones se comprueban contra las votaciones del Congreso y las leyes se leen en el BOE. El veredicto es sobre una cifra o un hecho, "
            f"no sobre si la persona miente. Las opiniones y las predicciones no se comprueban.</li>"
            f"<li><strong>Titulares.</strong> Cada día se recogen titulares de prensa por tema ({', '.join(TEMAS_TITULARES)}) y, además, buscando estas palabras sueltas: "
            f"{', '.join(escape(p) for p in CONSULTAS_TITULARES)}. Se buscan palabras y no temas porque el servidor clasifica casi todo como «actualidad» y se leen como mucho "
            f"25 noticias por petición (menos si la respuesta es demasiado grande). Un titular que sale por tema y por palabra cuenta una vez. Un filtro deja los que llevan cifras (no fechas, horas ni marcadores): reconoce también las cifras con palabras («un millón», «la mitad de», «uno de cada cuatro») y descarta los «puntos» de deporte y de bolsa y los marcadores como «1 – 0». "
            f"De cada titular se extraen como máximo {MAX_CIFRAS_TITULAR} cifras y se comprueban igual que las declaraciones, con la fecha de la recogida. "
            f"Solo es comprobable una cifra sobre España, una comunidad, una provincia o un municipio que corresponda a un indicador oficial; no lo son los "
            f"resultados deportivos, las cifras de una empresa o un suceso, las encuestas, las previsiones ni las opiniones.</li>"
            f"<li><strong>Promesas.</strong> Una promesa con indicador se calcula contra la línea base del 29-N. Una sobre una ley se acompaña de las normas "
            f"que encuentra la búsqueda como evidencia. Las demás llevan el veredicto que se escribe a mano o salen «pendiente de revisar».</li>"
            f"<li><strong>Veredictos fijados.</strong> El resultado de una declaración se guarda una sola vez y no se regenera: es el cotejo con los datos "
            f"de aquel día. Si hay un error, se corrige y se vuelve a calcular solo esa declaración.</li></ul>")


def seccion_ia():
    return ("<h2 id=\"ia\">4. Qué hace una IA y qué no</h2>"
            "<p>Una IA (Claude) hace tres cosas, siempre sobre texto:</p><ul>"
            "<li>Extrae las cifras de los titulares y de las declaraciones (la cita, el indicador, el valor, la unidad y el matiz).</li>"
            "<li>Redacta el veredicto y la explicación de las afirmaciones sobre leyes, leyendo antes lo que hay en el BOE.</li>"
            "<li>Redacta el veredicto de las promesas sobre una ley y de las que no se miden con un indicador.</li></ul>"
            "<p>No calcula los datos, ni el cotejo de cifras con los datos oficiales, ni las valoraciones de mejor, peor o sin cambio, ni los "
            "veredictos de votaciones ni de promesas con indicador: son reglas fijas en el código, que se pueden leer y repetir. Una cifra mal extraída "
            "puede dar un veredicto equivocado, y por eso la página de titulares avisa de que los extrae una IA.</p>")


def seccion_datos():
    return (f"<h2 id=\"datos-guardados\">5. Qué guardamos y las revisiones</h2>"
            f"<p>Todo se guarda en el repositorio (carpeta <code>data/</code>), así que cualquier cambio queda con su fecha:</p><ul>"
            f"<li>Cada día, una copia de los indicadores, los territorios, la UE, los desgloses, los municipios, la política y el resumen de España.</li>"
            f"<li>Una sola vez, la línea base de cada bloque, que no se reescribe.</li>"
            f"<li>El BOE de cada día desde el {escape(fecha_es(BOE_DESDE))}, y los parámetros oficiales solo cuando alguno cambia.</li>"
            f"<li>Los titulares, sus cifras extraídas y sus verificaciones.</li></ul>"
            f"<p><strong>Revisiones.</strong> Las fuentes corrigen a veces datos ya publicados. Cada copia diaria se compara con la anterior y, para los "
            f"indicadores principales, la serie actual con la de su edición base; la sección <a href=\"memoria/\">Memoria</a> lista los periodos cuyo valor "
            f"cambió, sin valorarlos. También guarda las previsiones frente a lo que pasó y las encuestas frente a las elecciones. "
            f"La fuente Atom (<a href=\"feed.xml\">feed.xml</a>) recoge las novedades de los últimos {DIAS_FEED} días, y cada semana completa tiene su "
            f"<a href=\"semanal/\">resumen semanal</a> con el cambio neto de los datos, calculado solo con lo guardado. Cada comunidad, provincia y municipio con página "
            f"tiene además su propio feed Atom (junto a su página), con los indicadores que cambian frente a su última aparición en ese territorio.</p>")


def seccion_limitaciones():
    return (f"<h2 id=\"limitaciones\">6. Limitaciones conocidas</h2><ul>"
            f"<li>Depende del MCP de ¿Cómo va España?: si su recogida no está al día, lo que aquí sale como nuevo puede no serlo. "
            f"La página de <a href=\"estado.html\">estado</a> lo avisa.</li>"
            f"<li>Las ediciones archivadas vienen redondeadas, y las bases de territorios, UE, desgloses y municipios son el primer dato recogido, "
            f"no el del 29-N.</li>"
            f"<li>Un cambio puede deberse a una revisión del pasado y no a un dato nuevo. En el informe nacional, si la serie actual da al periodo de la línea base "
            f"un valor distinto del fijado el 29-N (al redondear a los decimales del indicador), la ficha y la portada lo marcan y separan el cambio total en la parte "
            f"que viene de esa revisión (valor revisado menos valor de la base) y la del dato nuevo (valor actual menos valor revisado). Es «solo revisión» si el periodo "
            f"más reciente es el de la base, «sobre todo revisión» si la parte revisada pesa al menos lo que el dato nuevo y «en parte» en otro caso; "
            f"<code>datos.csv</code> lo recoge en <code>valor_base_revisado</code>, <code>parte_revision</code> y <code>tipo_revision</code>. La valoración no cambia: "
            f"sigue siendo el último dato frente al valor fijado. No se aplica a comunidades, provincias ni municipios, cuyas fuentes no traen serie. "
            f"Las revisiones se listan en <a href=\"memoria/revisiones.html\">Memoria</a>.</li>"
            f"<li>Las páginas «Comparar dos territorios» y «Comparar dos municipios» muestran los dos valores de cada indicador (con su periodo y, entre comunidades y provincias, su puesto) y salen de las mismas filas que el <code>datos.csv</code> de cada carpeta. No dicen cuál es mejor, y no mezclan municipios con comunidades porque tienen indicadores distintos.</li>"
            f"<li>En «Legislatura XVI» de la <a href=\"legislatura/\">portada de la legislatura</a>, la tabla de «Días hasta tener Gobierno» se ordena por fecha de las elecciones y no por el orden de la fuente, y las elecciones en curso salen marcadas. "
            f"El «marcador desde la toma de posesión» pone al lado el punto de partida de la fuente, nuestra línea base del 29-N y el último dato; mientras no haya toma de posesión es un punto de partida provisional, y ninguna de sus cifras se valora. "
            f"En cada página de comunidad, «Quién gobierna» sale de la herramienta <code>gobierno</code> del MCP (presidente, partido, tipo de gobierno y partidos); no guardamos su texto libre sobre cómo gobierna, se muestra como contexto sin relacionarlo con los datos de la página, y si la fuente no incluye una comunidad (Ceuta y Melilla pueden faltar) la página lo dice.</li>"
            f"<li>Los indicadores cuyo historial archivado empieza después del límite de la línea base no la tienen y no se valoran. Las series con saltos anuales (pensiones, salario mínimo) "
            f"salen como estacionales.</li>"
            f"<li>La extracción de titulares no corre en el proceso diario: la hace una sesión o una tarea programada aparte, y puede haber retraso, que se ve en la página de estado. La verificación sí la hace el workflow diario, con un paso aparte cuyos fallos se anotan en el estado. La página de titulares publica además por qué no se puede comprobar cada titular extraído sin cifras (deporte, sucesos, empresas, ayudas, decisiones, encuestas, extranjero, otra cifra sin indicador oficial o sin cifra), para ajustar el filtro.</li>"
            f"<li>El BOE se consulta con un máximo de {LIMITE_BOE} disposiciones por llamada: si un día tiene más, la lista sale recortada y se avisa. "
            f"Solo se guarda la sección I y los nombramientos por real decreto; los últimos {DIAS_RECIENTES} días se muestran completos.</li>"
            f"<li>La web se actualiza una vez al día, por la mañana. Un dato publicado después aparecerá al día siguiente.</li></ul>")


def seccion_bolsillo(ing=None):
    """ing: ingredientes del último indicadores.json guardado (para decir sus periodos); None si no hay."""
    sueldo = escape(periodo_es(ing["sueldo"]["periodo"])) if ing else "un periodo anterior al del IPC"
    mezcla = (f"El piso mezcla el precio del {escape(periodo_es(ing['precio']['periodo']))} con el salario medio de {sueldo}." if ing
              else "El piso mezcla el precio de un periodo con el salario medio de otro anterior.")

    return (f"<h2 id=\"bolsillo\">7. El bolsillo</h2>"
            f"<p>La página <a href=\"bolsillo.html\">El bolsillo</a> reúne cuatro bloques. No valora nada y son ejemplos, no recomendaciones ni estadísticas oficiales.</p><ul>"
            f"<li><strong>Inflación por tipo de hogar.</strong> Cálculo propio de ¿Cómo va España?: los índices del IPC por subgrupos (INE) ponderados con lo que gasta "
            f"cada tipo de hogar según la Encuesta de Presupuestos Familiares (INE), con el IPC oficial al lado. La base es el primer dato recogido, fijado una vez en "
            f"<code>data/legislatura/bolsillo-base.json</code>: el MCP no archiva este cálculo, así que no es el valor del 29-N. Mientras el mes sea el mismo que el de la base, "
            f"la página dice que todavía no hay un mes nuevo. La calculadora «Tu inflación» puede dar otra cifra para el mismo hogar porque aplica la subida de 13 grupos enteros del IPC y este cálculo usa 45 subgrupos; no es un error de ninguna de las dos. La inflación por comunidad es el IPC oficial de cada comunidad, no un cálculo por hogar. "
            f"No se mezclan.</li>"
            f"<li><strong>Lo que ha subido la vida.</strong> {miles(IMPORTE)} € desde {' y desde '.join(str(d) for d in DESDE_BOLSILLO)} hasta el último IPC (el mismo mes del año de partida y "
            f"de llegada), con la calculadora del MCP, que solo da el cálculo de hoy; si el último IPC es un avance del INE, se avisa.</li>"
            f"<li><strong>Salario mínimo frente a precios.</strong> El salario mínimo mensual (14 pagas) del mes de partida y del de llegada sale de la serie guardada, y el poder de compra "
            f"lo da la calculadora. No se usa el salario medio: su último dato guardado es de {sueldo} y el IPC llega a un mes posterior, así que compararía periodos distintos.</li>"
            f"<li><strong>Vivienda.</strong> Cuota de una hipoteca de ejemplo ({miles(HIPOTECA['capital'])} € a {HIPOTECA['anos']} años, euríbor a 12 meses de la media mensual más "
            f"{HIPOTECA['diferencial']:.0f} punto, préstamo francés sin comisiones ni seguros) y años de salario medio para un piso de {PISO_M2} m², calculados aquí con los "
            f"indicadores guardados, en la base del 29-N y ahora. El «ahora» se coteja con la calculadora (la del piso con sus propios precio y sueldo, para probar también los ingredientes) y, si difiere más del redondeo, "
            f"se conserva el último «ahora» cotejado, con su fecha, y si nunca hubo uno, no se publica. {mezcla}</li></ul>"
            f"<p>Un fallo del MCP no pone el job en rojo: la página usa la última copia buena y dice de cuándo es. La copia diaria solo se guarda si algo cambia.</p>")


def seccion_afondo():
    temas = ", ".join(escape(t["titulo"].lower()) for t in TEMAS)
    return (f"<h2 id=\"afondo\">8. A fondo</h2>"
            f"<p>Las páginas de <a href=\"fondo/\">A fondo</a> ({temas}) usan <code>datos_a_fondo</code> del MCP. No valoran nada ni explican causas.</p><ul>"
            f"<li><strong>Cuándo se piden.</strong> Cada tema se pide cuando han pasado {DIAS_AFONDO} días o más desde su última recogida correcta o cuando la última falló; un despliegue normal no llama al MCP. "
            f"El dato lleva su propio periodo, que se muestra en cada página; las cifras de un tema pueden ser de periodos distintos y la página lo dice.</li>"
            f"<li><strong>Línea base.</strong> El primer dato recogido de cada tema, fijado una vez en <code>data/legislatura/fondo-base/&lt;tema&gt;.json</code>: no es el valor del 29-N. "
            f"Cada página compara la base con el dato actual, con el periodo de cada uno, y si es el mismo dice que todavía no hay un dato nuevo. "
            f"En los embalses, el agua embalsada es estacional: la comparación con la base mezcla la estación del año y la tendencia, y por sí sola no dice si hay una o la otra.</li>"
            f"<li><strong>Qué se guarda.</strong> Solo lo que se muestra o se compara, en <code>data/fondo/&lt;tema&gt;/AAAA-MM-DD.json</code>, y solo si el contenido cambia. "
            f"Antes de guardar se valida con rigor (tipos, números finitos, listas completas, claves únicas y sumas); si un dato no cuadra es un fallo anotado en la página de estado, "
            f"se conserva la copia anterior, no se fija la base y el resto de los temas sigue.</li>"
            f"<li><strong>Avisos y licencia.</strong> Los avisos para el lector son los de la respuesta del MCP, sin las instrucciones para quien redacta. "
            f"Los datos de generación eléctrica son de Red Eléctrica y <strong>no van con la licencia CC BY 4.0</strong>, sino con las condiciones de su aviso legal: uso informativo y no comercial, citándola como fuente, sin alterar su sentido y con la fecha de la última actualización (la página muestra el último mes del dato y la fecha de recogida). "
            f"El texto de esa licencia se guarda con los datos, en el campo <code>textos.licencia</code> de <code>data/legislatura/fondo-base/electricidad.json</code>.</li></ul>")


def seccion_votaciones(cierre=None):
    periodo = (f"{' a '.join(fecha_corta(d) for d in RE_PERIODO.fullmatch(cierre['periodo']).groups())}" if cierre and cierre.get('periodo') else "aún sin fijar")
    return (f"<h2 id=\"votaciones\">9. Votaciones del Pleno</h2>"
            f"<p>La página de <a href=\"votaciones.html\">votaciones por grupo</a> usa <code>buscar_votaciones</code> y <code>congreso_de_los_diputados</code> del MCP (datos de Escaño Abierto a partir de los datos abiertos del Congreso). "
            f"Solo cuenta; no valora ni atribuye intenciones.</p><ul>"
            f"<li><strong>Cómo se lee el voto de un grupo.</strong> Es «sí», «no» o «abstención» cuando al menos el 80 % de sus diputados que votaron lo hicieron igual; «dividido» indica que no llegaron a ese acuerdo. "
            f"Es la regla de la fuente, no nuestra.</li>"
            f"<li><strong>Derrota.</strong> Una votación en que el grupo votó sí y salió rechazada, o votó no y salió aprobada. Se muestran las dos cifras por separado. Quedan fuera las abstenciones, los votos divididos y el Grupo Mixto, que no tiene derrotas ni porcentaje del lado del resultado porque reúne a partidos distintos.</li>"
            f"<li><strong>Votación ajustada.</strong> La que se decide por {AJUSTADA_VOT} votos o menos de diferencia entre síes y noes.</li>"
            f"<li><strong>Coincidencia entre grupos.</strong> Porcentaje de votaciones en que dos grupos votaron lo mismo, solo cuando ambos votaron sí, no o abstención.</li>"
            f"<li><strong>Cierre de la XV.</strong> Periodo con datos de la fuente: {periodo} (las Cortes se disolvieron el 6-10-2026). El resumen por grupo es el de la fuente, tal cual; las derrotas y las ajustadas perdidas son recuentos nuestros con los filtros de <code>buscar_votaciones</code>, calculados una vez al cerrarse la legislatura y fijados en <code>data/legislatura/votaciones-xv.json</code>.</li>"
            f"<li><strong>XVI.</strong> Se guarda un fichero por día de Pleno en <code>data/votaciones/</code> y el balance se calcula con ellos. Mientras la XVI no tenga votaciones, la página lo dice y no se guarda nada. «Con el Gobierno» queda pendiente hasta que haya un Gobierno investido.</li></ul>")


def seccion_presupuestos(base=None):
    dia = fecha_corta_presupuestos(base["recogido"]) if base and base.get("recogido") else "aún sin fijar"
    return ("<h2 id=\"presupuestos\">10. Presupuestos</h2>"
            "<p>La página de <a href=\"presupuestos.html\">presupuestos</a> usa <code>presupuestos_del_estado</code> del MCP (Secretaría de Estado de Presupuestos y Gastos, Ministerio de Hacienda), por políticas de gasto y por ministerios. "
            "Solo importes: no valora ni opina.</p><ul>"
            f"<li><strong>La base.</strong> No se puede pedir «como estaba el 29-N»: la base es el primer día que se recogió, el {escape(dia)}, y se fija una vez en <code>data/legislatura/presupuestos-base.json</code>. "
            "Cada día se guarda una copia en <code>data/presupuestos/</code> solo si cambia algo que se muestra (ejercicio, situación, totales, políticas, ministerios u otros ejercicios), no por enlaces o textos de ayuda.</li>"
            "<li><strong>Aprobados y prorrogados.</strong> Los presupuestos aprobados incluyen la Seguridad Social y los prorrogados no, así que entre ejercicios solo se compara el total sin la Seguridad Social, "
            "nunca el total, y por políticas o ministerios solo si los dos incluyen, o los dos no incluyen, la Seguridad Social. Si no, la página muestra solo lo actual y lo explica.</li>"
            "<li><strong>Feed y semanal.</strong> Solo un cambio de ejercicio o de situación (por ejemplo, unos presupuestos nuevos aprobados) genera una entrada; un cambio de importe, no.</li></ul>")


def seccion_contratos(base=None):
    dia = fecha_corta_contratos(base["recogido"]) if base and base.get("recogido") else "aún sin fijar"
    return ("<h2 id=\"contratos\">11. Contratos</h2>"
            "<p>La página de <a href=\"contratos.html\">contratos</a> usa <code>contratos_y_subvenciones</code> del MCP (Plataforma de Contratación del Sector Público y Base de Datos Nacional de Subvenciones). "
            "Solo importes y enlaces oficiales: no valora ni señala a ninguna empresa o beneficiario.</p><ul>"
            "<li><strong>Ventana móvil.</strong> La contratación se da por los últimos 12 meses, una ventana que avanza cada mes. Se guarda una foto por ventana en <code>data/contratos/AAAA-MM.json</code> "
            "(AAAA-MM es el último mes del periodo); si la ventana es la misma, la foto solo se reescribe si cambia lo que se muestra, y una ventana nueva crea un fichero nuevo sin tocar los anteriores. "
            "Cada vista guardada lleva el día en que se recogió. Una vista que falla se anota en el estado: en la misma ventana se conserva la ya guardada (la página dice cuándo se recogió) y en una ventana nueva la foto se guarda sin ella y nunca se copia de otra ventana.</li>"
            f"<li><strong>La base.</strong> No se puede pedir «como estaba el 29-N»: la base es la primera foto, recogida el {escape(dia)}, y se fija una vez en <code>data/legislatura/contratos-base.json</code>. "
            "La comparación entre ventanas es frente a esa primera foto.</li>"
            "<li><strong>Importes.</strong> Los importes de contratos no llevan IVA, tal como los da la fuente, y las adjudicaciones y los contratos menores se cuentan aparte.</li>"
            "<li><strong>Feed y semanal.</strong> Una ventana nueva genera una entrada con su número de adjudicaciones y su importe.</li></ul>")


def seccion_presidentes():
    return ("<h2 id=\"presidentes\">12. Presidentes</h2>"
            "<p>La página de <a href=\"presidentes.html\">presidentes</a> usa <code>comparar_presidentes</code> del MCP: cómo se movió cada indicador principal en cada mandato, con las reglas de la fuente "
            "(<a href=\"https://comovaespana.es/metodologia/#balance\">método</a>), que se copian tal cual en la página.</p><ul>"
            "<li><strong>Aviso.</strong> «El contexto de cada mandato es muy diferente: cada presidente recibió un país distinto y le tocó un mundo distinto. Estos datos enseñan qué pasó, no por qué, "
            "y no sirven para decidir quién gobernó mejor.»</li>"
            "<li><strong>Contexto.</strong> El contexto de cada mandato es el texto de ¿Cómo va España?, sin cambios.</li>"
            "<li><strong>Sin valorar.</strong> La página no ordena por resultado, no colorea las subidas o bajadas y no resalta a ningún presidente: va siempre en orden cronológico. "
            "No guardamos la valoración «mejor si» de la fuente.</li>"
            "<li><strong>Datos guardados.</strong> Cada día se pide la tabla y el detalle de cada indicador; solo se guarda una copia en <code>data/presidentes/</code> si cambia algo que se muestra. "
            "Si un indicador falla se usa su último detalle guardado. No hay base fijada.</li>"
            "<li><strong>Feed.</strong> Solo un cambio en la lista de presidentes o de mandatos genera una entrada; un cambio de cifra, no. El semanal no lo recoge.</li></ul>")


def seccion_europeo():
    return ("<h2 id=\"europeo\">13. Parlamento Europeo</h2>"
            "<p>La página de <a href=\"europeo.html\">Parlamento Europeo</a> usa <code>parlamento_europeo</code> del MCP (datos abiertos del Parlamento Europeo): qué votó cada partido español en las votaciones finales del Pleno.</p><ul>"
            "<li><strong>La regla de la fuente.</strong> El voto de un partido es «sí», «no» o «abstención» cuando al menos el 80 % de sus eurodiputados que votaron lo hicieron igual; si no llegaron a ese acuerdo, es «dividido»; "
            "y «no votó» si ninguno votó. La página copia ese texto tal cual.</li>"
            "<li><strong>Solo votaciones finales.</strong> Solo se cuentan las votaciones nominales finales de cada punto (el conjunto del texto, el acuerdo provisional con el Consejo, la votación única o la resolución legislativa), no las enmiendas.</li>"
            "<li><strong>Recogida.</strong> Las votaciones se piden por meses la primera vez y después desde el último día guardado. Si lo guardado no suma las votaciones finales de la fuente, se repite la recogida completa una sola vez por cada cifra distinta de la fuente (<code>data/europeo/revision.json</code>); si sigue sin sumar, se anota la diferencia en el estado.</li>"
            "<li><strong>Nuestro recuento.</strong> Con las votaciones que guardamos (un fichero por día de Pleno en <code>data/europeo/votaciones/</code>) contamos los síes, noes, abstenciones y divididos de cada partido, "
            "y cuántas veces votó lo mismo que el resultado final. Si sale distinto del porcentaje de la fuente, la página muestra los dos y lo dice.</li>"
            "<li><strong>Sin tasas individuales.</strong> La fuente da el porcentaje de votaciones de cada eurodiputado; no lo guardamos ni lo publicamos: la página cuenta por partido y no ordena por resultado.</li>"
            "<li><strong>Feed y semanal.</strong> Cada día de Pleno genera una entrada con su número de votaciones finales; el feed solo recoge los últimos 30 días, así que la primera recogida masiva no lo inunda. El resumen semanal, en cambio, muestra los Plenos de cada semana, también los anteriores a la primera recogida.</li></ul>")


def seccion_luz():
    return ("<h2 id=\"luz\">14. Luz</h2>"
            "<p>La página de <a href=\"luz.html\">luz</a> usa <code>en_directo</code> del MCP con <code>precio_luz_pvpc</code> y <code>precio_luz_mayorista</code>, "
            "un día cada vez y siempre con fecha (sin ella, el mayorista devuelve el de mañana si ya está publicado).</p><ul>"
            "<li><strong>Qué es cada precio.</strong> El PVPC es la tarifa regulada peninsular de los hogares y se muestra su precio medio del día con todos los términos que da la fuente. "
            "El mayorista es el precio del mercado (OMIE); no es la factura.</li>"
            "<li><strong>Qué se guarda.</strong> Un fichero por día, desde el 29-11-2026 hasta hoy, en <code>data/luz/</code>, con la media, la hora más barata, la más cara y el precio de cada hora (pares hora y valor, "
            "porque el día del cambio de hora tiene 23 o 25). Solo se piden los días que faltan o a los que les falta una de las dos partes; un día completo no se reescribe. "
            "Una respuesta con otra fecha, con números no finitos, con menos de 23 o más de 25 horas o con una media fuera del rango de las horas se descarta y se anota en la página de estado.</li>"
            "<li><strong>Cómo se lee.</strong> La página compara el último día con el 29-11-2026 en cifras, sin decir si es mejor o peor: el precio de un día depende del tiempo, la demanda y el gas, no solo de la política. "
            "Las gráficas son las medias diarias y las horas del último día; la tabla tiene los mismos datos.</li></ul>")


def seccion_elecciones():
    return ("<h2 id=\"elecciones\">15. Elecciones por territorio</h2>"
            "<p>Cada página de comunidad, provincia y municipio lleva el resultado de las elecciones generales del 29-11-2026 en ese territorio, con el cambio frente a 2023. "
            "Sale de <code>resultados_elecciones</code> del MCP (Ministerio del Interior, a través de ¿Cómo va España?) y es contexto: no se cruza con los indicadores de la página ni se dice quién gana o pierde.</p><ul>"
            "<li><strong>Qué se pide.</strong> Siempre con el tipo de lugar (comunidad, provincia o municipio), porque un nombre como «Madrid» o «Sevilla» sin tipo es ambiguo, y a los municipios por su código INE. "
            "Antes de guardar se comprueba que el lugar que devuelve la fuente es el pedido (tipo y nombre o código, con un mapeo explícito de nombres como «Illes Balears» o «Principado de Asturias») y que la elección es la del 29-11-2026; si no casa, es un fallo y no se guarda.</li>"
            "<li><strong>Escrutinio.</strong> Cada resultado guarda el escrutinio con que se pidió (provisional o definitivo). Cada día se pide el resultado nacional y, si su escrutinio cambia, se vuelven a pedir los territorios, como mucho 60 por ejecución, así que el cambio llega a todas las páginas en unos días.</li>"
            "<li><strong>Qué se muestra.</strong> La participación, su cambio en puntos frente a 2023 y, por candidatura, votos, porcentaje, cambio en puntos y porcentaje en España, en el orden de la fuente. Sin escaños: una provincia o un municipio no reparten escaños en el Congreso.</li></ul>")


def seccion_calendario():
    return ("<h2 id=\"calendario\">16. Calendario</h2>"
            "<p>La página de <a href=\"calendario.html\">calendario</a> usa la última copia de <code>proximas_publicaciones</code> del MCP, que guardamos cada día y que cubre los 14 días siguientes. "
            "Sin red: no pide nada. Agrupa por semana ISO (lunes a domingo) desde hoy; lo de días pasados no sale, y si la última copia no es de hoy la página lo dice.</p><ul>"
            "<li><strong>Páginas que cambiarán.</strong> Se ligan por el id de cada indicador de la publicación, sin suponer nada más: el área del informe de la legislatura si el indicador tiene línea base, "
            "el balance por territorio si está en <code>territorios-balance-base.json</code> y el bolsillo si lo alimenta (los ingredientes de vivienda, el salario mínimo y los indicadores <code>ipc-</code>, "
            "porque la inflación por hogar y los cálculos de «lo que ha subido la vida» y «sueldo frente a precios» los hace el MCP con el IPC). Un indicador que no está en ninguna página nuestra sale con «—». "
            "«A fondo» no se enlaza: sus temas se piden cada semana y no hay una relación por indicador.</li>"
            "<li><strong>Informes de organismos.</strong> Se pide una vez al día <code>informes_de_organismos</code> (próximos 120 días y últimos publicados) y solo entran el Banco de España, el Banco Central Europeo, la OCDE, el FMI, la Comisión Europea, la AIReF y la CNMC. "
            "Quedan fuera la OCU, que la propia herramienta llama fuente no oficial, y Funcas, que es privada; un organismo desconocido se descarta y se avisa en la página de estado. "
            "Tampoco mostramos los resúmenes de la herramienta: están hechos con IA, así que solo enlazamos el informe oficial. Si el organismo solo ha anunciado el mes, sale el mes; si la fecha no está confirmada, se indica «por confirmar». "
            "Lo publicado se acumula en <code>data/informes/publicados.json</code> (con la primera vez que se vio) y se muestra en Madrid.</li>"
            "<li><strong>Retrasos.</strong> Un dato puede retrasarse: la página cambia cuando la web de origen lo recoge y se vuelve a generar, no a la hora de la publicación.</li></ul>")


def seccion_accesibilidad():
    return ("<h2 id=\"accesibilidad\">17. Accesibilidad</h2>"
            "<p>Lo que se ha comprobado:</p><ul>"
            "<li>Que ninguna página se sale de la pantalla a 375 píxeles de ancho: el 15-12-2026 se midieron en Edge las 280 páginas generadas con los datos del 14-12-2026 "
            "y ninguna se sale. Es una medición hecha a mano con el navegador, no un test automático. Las tablas anchas se desplazan dentro de su caja.</li>"
            "<li>Que cada página tiene un solo título principal, que los encabezados no se saltan niveles, que el contenido va dentro de un único <code>&lt;main&gt;</code>, "
            "que hay un enlace «Saltar al contenido» y que las tablas marcan sus cabeceras de columna y de fila (los tests lo repasan en todas las páginas).</li>"
            "<li>Que los colores del texto y de las líneas de las gráficas tienen un contraste mínimo de 4,5 a 1 en el texto y de 3 a 1 en las líneas (se calcula en un test), "
            "y que la valoración («mejor», «peor», «sin cambio») siempre va escrita, no solo en color.</li>"
            "<li>Que los enlaces y los campos tienen un contorno visible al recibir el foco del teclado y que el menú se parte en varias líneas con botones de al menos 24 píxeles de alto. "
            "Esto se ha comprobado en el estilo. El salto al contenido se probó con el teclado en la portada, el informe de la legislatura y el buscador; "
            "el resto de las páginas no se ha recorrido con el teclado.</li>"
            "<li>Que las gráficas llevan una descripción en texto.</li></ul>"
            "<p>Lo que no se ha comprobado: no se ha probado con lectores de pantalla ni con otras tecnologías de apoyo, y no hay una auditoría externa. "
            "No afirmamos que la web cumpla ninguna norma de accesibilidad. Si encuentras una barrera, avísanos abriendo una incidencia en "
            f"<a href=\"{REPO}/issues\">{REPO}/issues</a>.</p>")


def seccion_fuentes():
    return (f"<h2 id=\"fuentes\">18. Fuentes y licencia</h2>"
            f"<p>Los datos vienen de <a href=\"https://comovaespana.es/\">¿Cómo va España?</a> a través de su MCP "
            f"(<a href=\"https://comovaespana.es/mcp\">comovaespana.es/mcp</a>), que a su vez cita cada fuente oficial (INE, Eurostat, Banco de España, "
            f"BOE, Congreso y otras). Se reutilizan con la licencia <strong>CC BY 4.0</strong>: se puede copiar y reutilizar citando la fuente. "
            f"La excepción son los datos de generación eléctrica de Red Eléctrica, que van con sus propias condiciones (informativo y no comercial, citándola; véase «A fondo»). "
            f"El código es público: <a href=\"{REPO}\">{REPO}</a>. Si encuentras un error, abre una incidencia allí. Los errores que se llegaron a publicar y ya están corregidos están en la <a href=\"erratas.html\">fe de erratas</a>.</p>")


def render(base, sin_base, ing=None, cierre_votaciones=None, sin_def=None, base_presupuestos=None, base_contratos=None):
    indice = "".join(f"<li><a href=\"#{a}\">{t}</a></li>" for a, t in (
        ("linea-base", "Qué es la línea base"), ("valoracion", "Cómo se valora"), ("verificacion", "Verificación de declaraciones, titulares y promesas"),
        ("ia", "Qué hace una IA y qué no"), ("datos-guardados", "Qué guardamos y las revisiones"), ("limitaciones", "Limitaciones conocidas"),
        ("bolsillo", "El bolsillo"), ("afondo", "A fondo"), ("votaciones", "Votaciones del Pleno"), ("presupuestos", "Presupuestos"), ("contratos", "Contratos"), ("presidentes", "Presidentes"), ("europeo", "Parlamento Europeo"), ("luz", "Luz"), ("elecciones", "Elecciones por territorio"), ("calendario", "Calendario"), ("accesibilidad", "Accesibilidad"), ("fuentes", "Fuentes y licencia")))
    body = ("<h1>Metodología</h1><p>Cómo se calculan las cifras de esta web y qué parte hace una IA.</p>"
            f"<ol>{indice}</ol>" + seccion_base(base, sin_base, sin_def) + seccion_valoracion() + seccion_verificacion() + seccion_ia()
            + seccion_datos() + seccion_limitaciones() + seccion_bolsillo(ing) + seccion_afondo() + seccion_votaciones(cierre_votaciones) + seccion_presupuestos(base_presupuestos) + seccion_contratos(base_contratos) + seccion_presidentes() + seccion_europeo() + seccion_luz() + seccion_elecciones() + seccion_calendario() + seccion_accesibilidad() + seccion_fuentes())
    return PAGE.format(body=body, repo=escape(REPO))


def main(root=pathlib.Path(".")):
    leg = root / "data" / "legislatura"
    out = root / "site" / "metodologia.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(leer(leg / "linea-base.json"), leer(leg / "sin-linea-base.json"), ingredientes(ultimos_indicadores(root)), leer(root.joinpath(*RUTA_XV)), leer(leg / "sin-base.json"), leer(root.joinpath(*RUTA_PRESUPUESTOS)), leer(root.joinpath(*RUTA_CONTRATOS))), encoding="utf-8")
    print(f"ok: {out}")


if __name__ == "__main__":
    main()
