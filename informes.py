#!/usr/bin/env python3
"""Informes de organismos oficiales (Banco de España, BCE, OCDE, FMI, Comisión Europea, AIReF y CNMC): próximos y publicados. Sin página propia: los muestran calendario.py y feed.py.

Pide una vez al día `informes_de_organismos` (120 días) y guarda:
- data/informes/AAAA-MM-DD.json: `proximos` y `ultimos_publicados` ya filtrados (solo ORGANISMOS), con `como_citar`; solo si cambia frente a la última copia.
- data/informes/publicados.json: acumulado {enlace del informe: {organismo, informe, visto, datos_relacionados}}. Solo se añaden enlaces nuevos y conservan su primer `visto`,
  así el feed y el semanal los siguen teniendo aunque desaparezcan de `ultimos_publicados`.
No se guarda nada hecho con IA (`articulos`, `articulo`): solo se enlaza el informe oficial. Fuera también OCU (fuente no oficial) y Funcas (privada).
Un organismo que no está ni en ORGANISMOS ni en EXCLUIDOS se descarta y se anota como aviso en data/estado.json para que lo veamos.
Un fallo se anota (script «informes») y no pone el job en rojo. Uso: python3 informes.py   (antes de calendario.py)
"""
import datetime
import pathlib
import re
from zoneinfo import ZoneInfo

from cunadeitor import call_tool
from legislatura import anotar, guardar, leer, motivo

DIAS = 120
# nombres tal como llegan en la respuesta
ORGANISMOS = ("Banco de España", "Banco Central Europeo", "BCE", "OCDE", "FMI", "Comisión Europea", "AIReF", "CNMC")
EXCLUIDOS = ("OCU", "Funcas")  # OCU es una fuente no oficial (lo dice la propia herramienta) y Funcas es privada
MADRID = ZoneInfo("Europe/Madrid")
RE_INDICADOR = re.compile(r"/indicador/([^/?#]+)/?")
CAMPOS_PROXIMO = ("fecha", "fecha_texto", "hora", "organismo", "informe", "fecha_por_confirmar", "enlace_del_organismo", "datos_relacionados")
CAMPOS_PUBLICADO = ("organismo", "informe", "visto", "enlace", "datos_relacionados")


class RespuestaInvalida(RuntimeError):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise RespuestaInvalida(mensaje)


def texto(x):
    return isinstance(x, str) and bool(x.strip())


def id_indicador(url):
    """https://comovaespana.es/indicador/tasa-paro/ -> tasa-paro; None si no es de un indicador."""
    m = RE_INDICADOR.search(url or "")
    return m.group(1) if m else None


def fecha_madrid(visto):
    """Día en Madrid de una hora ISO en UTC («2026-12-22T23:30:00Z» es el 23). Sin hora, el propio día."""
    d = datetime.datetime.fromisoformat(visto.replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=datetime.timezone.utc)
    return d.astimezone(MADRID).date().isoformat()


def organismo_ok(x, desconocidos):
    """True si es oficial; los excluidos se descartan en silencio y los desconocidos se anotan."""
    nombre = x.get("organismo")
    if nombre in ORGANISMOS:
        return True
    if nombre not in EXCLUIDOS:
        desconocidos[str(nombre)] = "organismo que no está en ORGANISMOS ni en EXCLUIDOS: se descarta"
    return False


def validar_lista(r, clave, campos_texto):
    exigir(isinstance(r.get(clave), list), f"falta la lista «{clave}»")
    for x in r[clave]:
        exigir(isinstance(x, dict) and all(texto(x.get(c)) for c in campos_texto), f"un elemento de «{clave}» no trae {', '.join(campos_texto)}")
        exigir(isinstance(x.get("datos_relacionados", []), list), f"«datos_relacionados» de «{clave}» no es una lista")


def filtrar(r):
    """(datos a guardar, organismos desconocidos). Lanza si la respuesta no tiene la forma esperada."""
    exigir(isinstance(r, dict), "la respuesta no es un objeto")
    validar_lista(r, "proximos", ("fecha", "organismo", "informe"))
    validar_lista(r, "ultimos_publicados", ("organismo", "informe", "visto", "enlace"))
    desconocidos = {}
    proximos = [{c: x[c] for c in CAMPOS_PROXIMO if c in x} for x in r["proximos"] if organismo_ok(x, desconocidos)]
    publicados = [{c: x[c] for c in CAMPOS_PUBLICADO if c in x} for x in r["ultimos_publicados"] if organismo_ok(x, desconocidos)]
    return {"proximos": proximos, "ultimos_publicados": publicados, "como_citar": r.get("como_citar")}, desconocidos


def ultima_copia(root):
    ps = sorted((root / "data" / "informes").glob("????-??-??.json"))
    return (ps[-1].stem, leer(ps[-1])) if ps else None


def acumular(root, publicados):
    """Añade al acumulado los enlaces nuevos (con su primer `visto`). Devuelve cuántos."""
    path = root / "data" / "informes" / "publicados.json"
    acum = leer(path)
    nuevos = 0
    for x in publicados:
        if x["enlace"] not in acum:
            acum[x["enlace"]] = {"organismo": x["organismo"], "informe": x["informe"], "visto": x["visto"], "datos_relacionados": x.get("datos_relacionados", [])}
            nuevos += 1
    if nuevos:
        guardar(path, acum)
    return nuevos


def cargar_publicados(root):
    """[(enlace, datos)] del acumulado, del visto más reciente al más antiguo."""
    return sorted(leer(root / "data" / "informes" / "publicados.json").items(), key=lambda t: t[1]["visto"], reverse=True)


def main(root=pathlib.Path("."), hoy=None):
    hoy = hoy or datetime.date.today()
    f_rec, f_org = {}, {}
    guardada, nuevos = False, 0
    try:
        datos, desconocidos = filtrar(call_tool("informes_de_organismos", {"dias": DIAS}))
        f_org.update(desconocidos)
        ultima = ultima_copia(root)
        if not ultima or ultima[1] != datos:
            guardar(root / "data" / "informes" / f"{hoy.isoformat()}.json", datos)
            guardada = True
        nuevos = acumular(root, datos["ultimos_publicados"])
    except Exception as e:
        f_rec["informes_de_organismos"] = motivo(e)
        print("fallo informes_de_organismos", f_rec["informes_de_organismos"])
    anotar(root, "informes", {"recogida": f_rec, "organismos": f_org}, hoy)
    print(f"ok {hoy.isoformat()}: copia {'guardada' if guardada else 'sin cambios'}, {nuevos} informes nuevos, {len(f_rec) + len(f_org)} fallos o avisos")
    return 0  # un fallo se ve en estado.html; no pone el job en rojo


if __name__ == "__main__":
    raise SystemExit(main())
