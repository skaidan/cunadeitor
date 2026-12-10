"""Desgloses por sexo y edad de España frente a la media de la UE, con `consultar_eurostat`.

Lo usa legislatura.main: fija el primer dato recogido en data/legislatura/desgloses-base.json,
guarda cada día data/AAAA-MM-DD/desgloses.json y genera site/legislatura/desgloses.html.
Eurostat no tiene archivo por fecha de publicación: la «línea base» es lo primero que se recogió.
"""
import datetime
from html import escape

from cunadeitor import call_tool

SEXO = ["sex=T", "sex=M", "sex=F"]
DESGLOSES = [
    {"id": "paro-sexo-edad", "nombre": "Paro por sexo y edad (mensual, desestacionalizado)", "conjunto": "une_rt_m", "unidad": "% de la población activa",
     "filtros": ["sex=F", "sex=M", "sex=T", "age=Y_LT25", "age=Y25-74", "unit=PC_ACT", "s_adj=SA"], "grupo": ["sex", "age"]},
    {"id": "empleo-sexo", "nombre": "Tasa de empleo de 20 a 64 años por sexo", "conjunto": "lfsi_emp_a", "unidad": "% de la población",
     "filtros": ["indic_em=EMP_LFS", "unit=PC_POP", "age=Y20-64", *SEXO], "grupo": ["sex"]},
    {"id": "pobreza-edad", "nombre": "Riesgo de pobreza (umbral del 60 % de la mediana) por edad", "conjunto": "ilc_li02", "unidad": "%",
     "filtros": ["statinfo=MED_EI", "unit=PC", "rskpovth=B_60", "sex=T", "age=Y_LT18", "age=Y18-64", "age=Y_GE65"], "grupo": ["age"]},
    {"id": "brecha-salarial", "nombre": "Brecha salarial de género (total de la economía)", "conjunto": "earn_gr_gpgr2", "unidad": "%",
     "filtros": ["nace_r2=B-S"], "grupo": ["nace_r2"]},
    {"id": "abandono-sexo", "nombre": "Abandono escolar temprano (18 a 24 años) por sexo", "conjunto": "edat_lfse_14", "unidad": "%",
     "filtros": ["wstatus=POP", "age=Y18-24", "unit=PC", *SEXO], "grupo": ["sex"]},
    {"id": "ninis-sexo", "nombre": "Jóvenes de 15 a 29 años que ni estudian ni trabajan, por sexo", "conjunto": "edat_lfse_20", "unidad": "%",
     "filtros": ["wstatus=NEMP", "age=Y15-29", *SEXO], "grupo": ["sex"]},
    {"id": "esperanza-vida-sexo", "nombre": "Esperanza de vida al nacer por sexo", "conjunto": "demo_mlexpec", "unidad": "años",
     "filtros": ["age=Y_LT1", *SEXO], "grupo": ["sex"]},
]
POR_ID = {d["id"]: d for d in DESGLOSES}
ETIQUETAS = {"sex": {"T": "Total", "F": "Mujeres", "M": "Hombres"},
             "age": {"Y_LT25": "menores de 25", "Y25-74": "de 25 a 74 años", "Y_LT18": "menores de 18", "Y18-64": "de 18 a 64 años",
                     "Y_GE65": "65 y más años", "Y20-64": "de 20 a 64 años", "Y18-24": "de 18 a 24 años", "Y15-29": "de 15 a 29 años",
                     "Y_LT1": "al nacer"},
             "nace_r2": {"B-S": "total de la economía"}}


def codigo(valor):
    return valor.split(" ", 1)[0]  # Eurostat devuelve «CÓDIGO (etiqueta en inglés)»


def etiqueta(dims, grupo):
    partes = [ETIQUETAS.get(g, {}).get(c, c) for g in grupo for c in [codigo(dims[g])]]
    texto = ", ".join(partes)
    return texto[:1].upper() + texto[1:]


def recoger(d):
    """Una llamada a Eurostat: {recogido_el, periodo_ultimo, fuente, filas: [{grupo, es: [[p, v]], ue: [[p, v]]}]}."""
    r = call_tool("consultar_eurostat", {"conjunto": d["conjunto"], "filtros": d["filtros"], "paises": ["ES", "EU27_2020"], "ultimos": 24})
    filas = {}
    for s in r["series"]:
        fila = filas.setdefault(etiqueta(s["dimensiones"], d["grupo"]), {"es": [], "ue": []})
        fila["es" if codigo(s["dimensiones"]["geo"]) == "ES" else "ue"] = [[x["periodo"], x["valor"]] for x in s["datos"] if x["valor"] is not None]
    f = r["fuente"]
    return {"recogido_el": datetime.date.today().isoformat(), "periodo_ultimo": r["ultimo_periodo"],
            "fuente": {"organismo": f["organismo"], "conjunto": f["conjunto"], "titulo": f["titulo"], "enlace": f["enlace"]},
            "filas": [{"grupo": g, **v} for g, v in filas.items()]}


def num(x):
    return f"{x:.1f}".replace(".", ",") if abs(x) < 1000 else f"{x:,.0f}".replace(",", ".")


def ultimo(serie):
    return (serie[-1][0], serie[-1][1]) if serie else None


def render_desgloses(base, hoy, aviso):
    from legislatura import PAGE, sparkline  # import tardío: legislatura importa este módulo
    secciones = ""
    for d in DESGLOSES:
        b = base.get(d["id"])
        if not b:
            continue
        h = hoy.get(d["id"]) or b
        por_grupo = {f["grupo"]: f for f in b["filas"]}
        filas_ = ""
        for f in h["filas"]:
            antes = ultimo(por_grupo.get(f["grupo"], {}).get("es", []))
            ahora, ue = ultimo(f["es"]), ultimo(f["ue"])
            cel = lambda x: f"{num(x[1])} ({escape(x[0])})" if x else "sin dato"
            dif = f"{ahora[1] - ue[1]:+.1f}".replace(".", ",") if ahora and ue else "sin dato"
            ues = {p: v for p, v in f["ue"]}
            puntos = [[p, v, ues.get(p)] for p, v in f["es"]]
            filas_ += (f"<tr><td>{escape(f['grupo'])}</td><td>{cel(antes)}</td><td>{cel(ahora)}</td><td>{cel(ue)}</td><td>{dif}</td>"
                       f"<td>{sparkline(puntos, antes[0] if antes else None, f['grupo'], 1)}</td></tr>")
        fu = b["fuente"]
        secciones += (f"<h2>{escape(d['nombre'])}</h2><p>Unidad: {escape(d['unidad'])}. Fuente: <a href=\"{escape(fu['enlace'])}\">Eurostat, "
                      f"{escape(fu['conjunto'])}</a>. Último periodo: {escape(h['periodo_ultimo'])}.</p>"
                      f"<table><tr><th>Grupo</th><th>Línea base</th><th>Ahora</th><th>Media UE ahora</th><th>España menos UE</th><th>Evolución</th></tr>{filas_}</table>")
    recogido = min((b["recogido_el"] for b in base.values()), default="")
    body = (f"<h1>Desgloses por sexo y edad</h1><p class=\"aviso\">{escape(aviso)}</p>"
            f"<p>Línea base: primer dato recogido el {escape(recogido)} (Eurostat no tiene archivo por fecha de publicación). "
            f"Datos de Eurostat, sin revisar por ¿Cómo va España?. No se valora: es una descripción. "
            f"Gráficas: España (línea continua), media UE (discontinua) y línea base (vertical).</p>"
            f"{secciones or '<p>Todavía no hay datos.</p>'}")
    return PAGE.format(title="Desgloses por sexo y edad · Legislatura", body=body)
