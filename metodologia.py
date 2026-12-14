#!/usr/bin/env python3
"""Metodología (site/metodologia.html): cómo se calcula y qué hace una IA y qué no. No pide nada a la red.

Las cifras (fechas, umbrales, límites) salen de las constantes de los propios scripts, para que la página no se desfase.
Si existe data/legislatura/linea-base.json, añade cuántos indicadores tienen línea base y de qué ediciones.
Uso: python3 metodologia.py   (antes de estado.py, que se ejecuta el último)
"""
import pathlib
from html import escape

import municipios
from feed import DIAS as DIAS_FEED
from legislatura import BASE_DIA, BASE_LIMITE, CORRELACION_MINIMA, UMBRAL_ESTACIONAL, leer
from oficial import BOE_DESDE, DIAS_RECIENTES, LIMITE as LIMITE_BOE, fecha_es
from titulares import MAX_CIFRAS_TITULAR
from verificar import TOLERANCIA

REPO = "https://github.com/skaidan/cunadeitor"
PAGE = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Metodología</title>
<style>body{{font-family:system-ui,sans-serif;max-width:60rem;margin:auto;padding:1rem;line-height:1.5}}
.aviso{{background:#f4f4f4;padding:.5rem 1rem;border-left:4px solid #666}}</style>
</head><body><nav><a href="./">Inicio</a> · <a href="legislatura/">Legislatura</a> · <a href="verificaciones/">Verificaciones</a> · <a href="promesas/">Promesas</a> · <a href="memoria/">Memoria</a> · <a href="titulares/">Titulares</a> · <a href="semanal/">Semanal</a> · <a href="buscar.html">Buscar</a> · <a href="boe.html">BOE</a> · <a href="parametros.html">Parámetros</a> · <a href="estado.html">Estado</a> · <a href="metodologia.html">Metodología</a></nav>
{body}
<footer><p>Datos: <a href="https://comovaespana.es/">¿Cómo va España?</a> (CC BY 4.0). Código: <a href="{repo}">{repo}</a></p></footer></body></html>
"""


def num(x):
    return f"{x:.1f}".replace(".", ",")


def miles(n):
    return f"{n:,}".replace(",", ".")


def pct(x):
    return f"{round(x * 100)} %"


def frase_base(base, sin_base):
    """Cuántos indicadores tienen línea base y de qué ediciones; vacío si todavía no existe el fichero."""
    if not base:
        return ""
    ediciones = sorted({b["edicion"] for b in base.values()})
    texto = (f" Hoy {miles(len(base))} indicadores tienen línea base, con ediciones del {escape(fecha_es(ediciones[0]))} "
             f"al {escape(fecha_es(ediciones[-1]))}.")
    if sin_base:
        texto += f" Otros {miles(len(sin_base))} no tienen línea base porque su historial archivado empieza después del {escape(fecha_es(BASE_LIMITE))} y quedan fuera de las valoraciones."
    return texto


def seccion_base(base, sin_base):
    return (f"<h2 id=\"linea-base\">1. Qué es la línea base</h2>"
            f"<p>Cuñadeitor compara lo que dicen los datos hoy con lo que decían en la edición archivada más cercana al {escape(fecha_es(BASE_DIA))}, día de las elecciones generales (el 29-N), hasta el {escape(fecha_es(BASE_LIMITE))} como máximo. "
            f"Cada bloque fija su «línea base» de una forma distinta, según lo que permite la fuente:</p><ul>"
            f"<li><strong>Indicadores.</strong> La edición archivada de cada indicador más cercana al 29-N. El archivo del MCP empieza el "
            f"{escape(fecha_es(BOE_DESDE))}, así que casi siempre es la primera edición disponible; solo se acepta una edición como máximo del "
            f"{escape(fecha_es(BASE_LIMITE))}. Los indicadores que no tienen historial hasta esa fecha quedan fuera: sin saber cómo estaban, no se pueden valorar."
            f"{frase_base(base, sin_base)}</li>"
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
            f"<li><strong>Titulares.</strong> Cada día se recogen titulares de prensa; un filtro deja los que llevan cifras (no fechas, horas ni marcadores). "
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
            f"<li>Un cambio puede deberse a una revisión del pasado y no a un dato nuevo.</li>"
            f"<li>Los indicadores cuyo historial archivado empieza después del límite de la línea base no la tienen y no se valoran. Las series con saltos anuales (pensiones, salario mínimo) "
            f"salen como estacionales.</li>"
            f"<li>La extracción y la verificación de titulares no corren en el proceso diario: las hace una sesión o una tarea programada aparte, y puede haber retraso, que se ve en la página de estado.</li>"
            f"<li>El BOE se consulta con un máximo de {LIMITE_BOE} disposiciones por llamada: si un día tiene más, la lista sale recortada y se avisa. "
            f"Solo se guarda la sección I y los nombramientos por real decreto; los últimos {DIAS_RECIENTES} días se muestran completos.</li>"
            f"<li>La web se actualiza una vez al día, por la mañana. Un dato publicado después aparecerá al día siguiente.</li></ul>")


def seccion_fuentes():
    return (f"<h2 id=\"fuentes\">7. Fuentes y licencia</h2>"
            f"<p>Los datos vienen de <a href=\"https://comovaespana.es/\">¿Cómo va España?</a> a través de su MCP "
            f"(<a href=\"https://comovaespana.es/mcp\">comovaespana.es/mcp</a>), que a su vez cita cada fuente oficial (INE, Eurostat, Banco de España, "
            f"BOE, Congreso y otras). Se reutilizan con la licencia <strong>CC BY 4.0</strong>: se puede copiar y reutilizar citando la fuente. "
            f"El código es público: <a href=\"{REPO}\">{REPO}</a>. Si encuentras un error, abre una incidencia allí.</p>")


def render(base, sin_base):
    indice = "".join(f"<li><a href=\"#{a}\">{t}</a></li>" for a, t in (
        ("linea-base", "Qué es la línea base"), ("valoracion", "Cómo se valora"), ("verificacion", "Verificación de declaraciones, titulares y promesas"),
        ("ia", "Qué hace una IA y qué no"), ("datos-guardados", "Qué guardamos y las revisiones"), ("limitaciones", "Limitaciones conocidas"),
        ("fuentes", "Fuentes y licencia")))
    body = ("<h1>Metodología</h1><p>Cómo se calculan las cifras de esta web y qué parte hace una IA.</p>"
            f"<ol>{indice}</ol>" + seccion_base(base, sin_base) + seccion_valoracion() + seccion_verificacion() + seccion_ia()
            + seccion_datos() + seccion_limitaciones() + seccion_fuentes())
    return PAGE.format(body=body, repo=escape(REPO))


def main(root=pathlib.Path(".")):
    leg = root / "data" / "legislatura"
    out = root / "site" / "metodologia.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(leer(leg / "linea-base.json"), leer(leg / "sin-linea-base.json")), encoding="utf-8")
    print(f"ok: {out}")


if __name__ == "__main__":
    main()
