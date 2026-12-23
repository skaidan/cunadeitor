import copy
import datetime
import hashlib
import json
import pathlib
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

import afondo as A
import buscador as B
import estado as E
import feed as F
import legislatura as L
import metodologia as M

HOY = datetime.date(2026, 12, 14)
NS = {"a": "http://www.w3.org/2005/Atom"}
FUENTE = {"nombre": "Fuente <b>", "url": "https://example.org/f"}
COMUN = {"enlace": "https://comovaespana.es/x/", "como_citar": "x"}


def par(p, e, pct):
    return {"presupuestado": p, "presupuestado_texto": "x", "ejecutado": e, "ejecutado_texto": "x", "ejecutado_pct": pct, "pagado": 1}


def inversion(pct_t=65.5, ejecutado=2118074000, mes=10):
    t, s = par(3232576000, ejecutado, pct_t), par(19682275000, 8080076000, 41.1)
    cerrado = lambda a: {"ano": a, "provisional": True, "ministerio_de_transportes": par(1000, 900, 90), "todo_el_estado": par(2000, 1000, 50)}
    return {"ano_en_curso": {"ano": 2026, "hasta_el_mes": mes, "ministerio_de_transportes": t, "todo_el_estado": s,
                             "a_la_misma_fecha_del_ano_anterior": {"ministerio_de_transportes": par(3455256000, 2089495000, 60.5), "todo_el_estado": par(16950593000, 6819739000, 40.2)}},
            "anos_cerrados": [cerrado(a) for a in range(2025, 2019, -1)], "como_leer": "Aviso de inversión. Dilo siempre así.", "fuente": FUENTE, **COMUN}


def embalses(agua_por_cuenca=100, fecha="2026-12-08", cuenca0="Tajo"):
    cuencas = [{"cuenca": cuenca0 if i == 0 else f"C{i}", "embalses": 2, "agua_hm3": agua_por_cuenca, "capacidad_hm3": 200, "porcentaje": agua_por_cuenca / 2} for i in range(16)]
    n, agua, cap = 32, 16 * agua_por_cuenca, 3200
    return {"espana": {"fecha": fecha, "embalses": n, "agua_hm3": agua, "capacidad_hm3": cap, "porcentaje": round(agua / cap * 100, 1)},
            "sequia_y_escasez": {"situacion_a": "2026-10-31", "informe": "2026-11", "superficie_en_emergencia_pct": 7.4, "superficie_en_alerta_pct": 4.8, "que_es": "Qué es la escasez.",
                                 "fuente": "Ministerio", "url_fuente": "https://example.org/s", "informe_pdf": "https://example.org/i.pdf"},
            "por_cuenca": cuencas, "como_leer": "Los más llenos...", "fuente": FUENTE, **COMUN}


def electricidad(mes="noviembre de 2026"):
    techs = [{"tecnologia": f"T{i}", "renovable": i % 2 == 0, "gwh": 100.0, "porcentaje": 6.25} for i in range(16)]
    return {"periodo": "de diciembre de 2025 a noviembre de 2026", "espana_ultimos_12_meses": {"gwh": 1600.0, "renovable_pct": 55.7, "por_tecnologia": techs},
            "espana_ultimo_mes": {"mes": mes, "gwh": 20.0, "renovable_pct": 54.0, "por_tecnologia": techs[:6]},
            "por_ano": {"columnas": ["ano", "gwh", "renovable_pct", "primera_tecnologia", "su_porcentaje"], "filas": [[2014 + i, 260000.5, 40.0, "Nuclear", 21.0] for i in range(12)]},
            "periodo_de_las_comunidades": "de septiembre de 2025 a agosto de 2026", "espana_en_el_periodo_de_las_comunidades": {"gwh": 1900.0, "renovable_pct": 56.3},
            "por_comunidad": [{"comunidad": f"Comunidad {i}", "gwh": 100.0, "renovable_pct": 50.0, "primera_tecnologia": "Eólica", "su_porcentaje": 30.0} for i in range(19)],
            "como_leer": "Es electricidad generada.", "fuente": FUENTE, "licencia": "Datos de Red Eléctrica: solo fines informativos y no comerciales.", **COMUN}


def precios(semana="2026-12-06", sube="Pepino"):
    mov = lambda s, v: [{"producto": f"{s}{i}" if i else sube if s == "S" else f"{s}{i}", "unidad": "€/100kg", "donde_se_mide": "en finca", "precio": 100.0, "hace_un_ano": 50.0,
                         "variacion_anual_pct": v} for i in range(10)]
    prods = [{"producto": f"P{i}", "unidad": "€/kg", "origen": 1.0, "mercas": 2.0, "origen_hace_un_ano": 0.9, "mercas_hace_un_ano": 1.8, "texto": "x"} for i in range(24)]
    prods.append({"producto": "Carne", "unidad": "€/kg", "origen": 5.0, "origen_hace_un_ano": 4.0, "texto": "x"})
    return {"origen_y_mercas": {"semana_que_acaba": "2026-11-08", "productos": prods},
            "precios_en_origen": {"semana_que_acaba": semana, "productos_con_precio": 98, "mas_suben_en_un_ano": mov("S", 77.4), "mas_bajan_en_un_ano": mov("B", -67.7)},
            "como_leer": "Origen no es tienda.", "que_es_mercas": "Mercas.", "fuentes": [FUENTE], **COMUN}


def consumo(periodo="noviembre de 2025 a octubre de 2026", gasto=1919.65):
    f = lambda g: {"gasto_por_persona_euros": g, "compra_por_persona": 583.7, "precio_medio_euros": 3.29}
    return {"periodo": periodo, "mes_hasta": "2026-10", "total": {"producto": "Alimentación", "unidad": "kg o litros", **f(gasto)},
            "categorias": [{"producto": f"Cat{i}", "unidad": "kg o litros", **f(10 + i)} for i in range(12)],
            "por_comunidad": [{"comunidad": f"Com{i}", "codigo": str(i), **f(1800 + i)} for i in range(17)], "como_leer": "Doce meses.", "fuente": FUENTE, **COMUN}


def zonas(extra=(), lista_a="2026-10-29", quitar=()):
    def mun(c, i):
        return {"codigo": f"{c}{i:03d}"[:5], "nombre": f"Mun <{i}>", "desde": "2024-03-16", "hasta": "2027-03-16", "vigente": True}
    cat = [mun("08", i) for i in range(5) if i not in quitar] + [mun("08", i) for i in extra]
    gal = [mun("15", i) for i in range(2)]
    return {"lista_a": lista_a, "municipios_vigentes": len(cat) + len(gal),
            "por_comunidad": [{"comunidad": "Cataluña", "municipios_n": len(cat), "municipios": cat}, {"comunidad": "Galicia", "municipios_n": 2, "municipios": gal}],
            "que_es": "Zonas tensionadas.", "fuente": FUENTE, **COMUN}


NOMBRES_PROV = [f"Prov{i}" for i in range(52)]


def viviendas():
    sin = [{"provincia": n, "viviendas": 1000, "sin_residentes": 300, "pct": 30.0} for n in NOMBRES_PROV]
    vac = [{"provincia": n, "viviendas": 1000, "vacias": 140, "pct": 14.0} for n in NOMBRES_PROV]
    return {"vacias": {"viviendas": 7280, "pct": 14.0, "texto": "x", "uso_esporadico": 4000, "que_es": "Vacía es...", "fuente": FUENTE, "por_provincias": vac},
            "fecha": "2021-01-01", "viviendas": 52000, "viviendas_habituales": 36400, "sin_residentes": 15600, "sin_residentes_pct": 30.0,
            "las_habituales_son": {"en_propiedad": 30000, "en_alquiler": 5000, "otras_formas": 1400}, "aviso": "Sin residentes no es vacía.", "por_provincias": sin,
            "fuente": FUENTE, **COMUN}


def poblacion(fecha="2026-Q1"):
    grupos = [[f"{5 * i}-{5 * i + 4}", 1000 + i, 900 + i] for i in range(18)] + [["90+", 500, 800]]
    total = sum(g[1] + g[2] for g in grupos)
    piramide = {"piramide": {"fecha": fecha, "columnas": ["edad", "hombres", "mujeres"], "grupos": grupos},
                "como_ha_cambiado": [{"fecha": "2002-Q1", "poblacion": 1000, "menores_de_15_pct": 14.5, "de_15_a_64_pct": 68.5, "de_65_o_mas_pct": 17, "de_80_o_mas_pct": 3.9},
                                     {"fecha": fecha, "poblacion": total, "menores_de_15_pct": 12.6, "de_15_a_64_pct": 66.4, "de_65_o_mas_pct": 21, "de_80_o_mas_pct": 6.3}],
                "fuente": FUENTE, **COMUN}
    regiones = [{"region": f"R{i}", "personas": 10} for i in range(8)]
    nac = {"fecha": fecha, "poblacion_total": total, "nacidos_en_el_extranjero": 80, "parte_de_la_poblacion": f"{round(80 / total * 100, 1)}".replace(".", ",") + " %",
           "por_regiones_del_mundo": regiones, "por_pais_de_nacimiento": [{"pais": f"P{i}", "personas": 3} for i in range(25)],
           "como_leer": "País de nacimiento, no nacionalidad.", "fuente": FUENTE, **COMUN}
    return piramide, nac


RESPUESTAS = {"ejecucion_de_la_inversion": inversion, "embalses": embalses, "generacion_electrica": electricidad, "precios_de_los_alimentos": precios,
              "consumo_de_alimentos": consumo, "zonas_tensionadas": zonas, "viviendas_sin_residentes": viviendas,
              "piramide_de_poblacion": lambda **k: poblacion(**k)[0], "nacidos_en_el_extranjero": lambda **k: poblacion(**k)[1]}


def falso(cambios=None, fallos=()):
    """call_tool simulado. cambios: {llamada: respuesta o función}; fallos: llamadas que lanzan. Registra las llamadas en .llamadas."""
    cambios = cambios or {}
    llamadas = []

    def call(nombre, args):
        t = args["tema"]
        llamadas.append(t)
        if t in fallos:
            raise RuntimeError(f"MCP caído en {t}")
        r = cambios.get(t, RESPUESTAS[t]())
        return copy.deepcopy(r() if callable(r) else r)
    call.llamadas = llamadas
    return call


def huella(root):
    return {str(p.relative_to(root)): hashlib.md5(p.read_bytes()).hexdigest() for p in sorted((root / "data").rglob("*")) if p.is_file()}


class Validacion(unittest.TestCase):
    def val(self, tema, **kw):
        t = A.POR_TEMA[tema]
        return t["validar"]({c: RESPUESTAS[c](**kw) if kw else RESPUESTAS[c]() for c in t["llamadas"]})

    def test_todas_las_respuestas_buenas_validan(self):
        for t in A.TEMAS:
            self.assertIn("textos", self.val(t["tema"]))

    def rota(self, tema, mutar):
        t = A.POR_TEMA[tema]
        rs = {c: RESPUESTAS[c]() for c in t["llamadas"]}
        mutar(rs)
        with self.assertRaises(A.RespuestaInvalida):
            t["validar"](rs)

    def test_nulos_y_tipos_malos_por_tema(self):
        def ponla(llamada, ruta, valor):
            def m(rs):
                d = rs[llamada]
                for p in ruta[:-1]:
                    d = d[p]
                d[ruta[-1]] = valor
            return m
        casos = [("inversion", "ejecucion_de_la_inversion", ["ano_en_curso", "ministerio_de_transportes", "ejecutado"], None),
                 ("inversion", "ejecucion_de_la_inversion", ["ano_en_curso", "todo_el_estado", "ejecutado_pct"], 99.0),  # no cuadra con ejecutado/presupuestado
                 ("embalses", "embalses", ["por_cuenca", 3, "agua_hm3"], None),
                 ("embalses", "embalses", ["espana", "porcentaje"], float("nan")),
                 ("electricidad", "generacion_electrica", ["por_comunidad", 0, "gwh"], "100"),
                 ("electricidad", "generacion_electrica", ["espana_ultimos_12_meses", "gwh"], 5.0),  # la suma de tecnologías no cuadra
                 ("alimentos-precios", "precios_de_los_alimentos", ["origen_y_mercas", "productos", 0, "origen"], None),
                 ("alimentos-precios", "precios_de_los_alimentos", ["precios_en_origen", "mas_bajan_en_un_ano", 0, "variacion_anual_pct"], 5.0),  # el signo no es el esperado
                 ("alimentos-consumo", "consumo_de_alimentos", ["total", "gasto_por_persona_euros"], None),
                 ("alimentos-consumo", "consumo_de_alimentos", ["por_comunidad", 2, "precio_medio_euros"], True),
                 ("zonas", "zonas_tensionadas", ["municipios_vigentes"], 999),
                 ("zonas", "zonas_tensionadas", ["por_comunidad", 0, "municipios", 0, "desde"], "ayer"),
                 ("viviendas", "viviendas_sin_residentes", ["sin_residentes"], None),
                 ("viviendas", "viviendas_sin_residentes", ["por_provincias", 4, "sin_residentes"], 5000),
                 ("poblacion", "piramide_de_poblacion", ["piramide", "grupos", 2, 1], None),
                 ("poblacion", "nacidos_en_el_extranjero", ["fecha"], "2025")]  # no es un trimestre
        for tema, llamada, ruta, valor in casos:
            with self.subTest(tema=tema, ruta=ruta):
                self.rota(tema, ponla(llamada, ruta, valor))

    def test_listas_cortas_o_repetidas_por_tema(self):
        def corta(llamada, ruta, n=1):
            def m(rs):
                d = rs[llamada]
                for p in ruta[:-1]:
                    d = d[p]
                del d[ruta[-1]][-n:]
            return m
        casos = [("inversion", "ejecucion_de_la_inversion", ["anos_cerrados"], 5), ("embalses", "embalses", ["por_cuenca"], 1),
                 ("electricidad", "generacion_electrica", ["por_comunidad"], 1), ("electricidad", "generacion_electrica", ["espana_ultimo_mes", "por_tecnologia"], 6),
                 ("alimentos-precios", "precios_de_los_alimentos", ["precios_en_origen", "mas_suben_en_un_ano"], 10),
                 ("alimentos-consumo", "consumo_de_alimentos", ["por_comunidad"], 1), ("viviendas", "viviendas_sin_residentes", ["por_provincias"], 1),
                 ("viviendas", "viviendas_sin_residentes", ["vacias", "por_provincias"], 1),
                 ("poblacion", "piramide_de_poblacion", ["piramide", "grupos"], 1), ("poblacion", "nacidos_en_el_extranjero", ["por_pais_de_nacimiento"], 16)]
        for tema, llamada, ruta, n in casos:
            with self.subTest(tema=tema, ruta=ruta):
                self.rota(tema, corta(llamada, ruta, n))

    def test_municipio_repetido_y_comunidad_sin_vigentes(self):
        def repetir(rs):
            ms = rs["zonas_tensionadas"]["por_comunidad"][0]["municipios"]
            ms[1] = dict(ms[0])
        self.rota("zonas", repetir)

    def test_provincia_repetida(self):
        def repetir(rs):
            rs["viviendas_sin_residentes"]["por_provincias"][1]["provincia"] = "Prov0"
        self.rota("viviendas", repetir)

    def test_producto_sin_ni_origen_ni_mercas(self):
        def vacio(rs):
            p = rs["precios_de_los_alimentos"]["origen_y_mercas"]["productos"][0]
            del p["origen"], p["mercas"]
        self.rota("alimentos-precios", vacio)

    def test_producto_que_solo_tiene_origen_es_valido(self):
        d = self.val("alimentos-precios")
        self.assertIn(None, next(p for p in d["mercas"] if p[0] == "Carne"))

    def test_aviso_sin_instrucciones_y_licencia(self):
        self.assertEqual(self.val("inversion")["textos"]["avisos"], ["Aviso de inversión."])
        self.assertIn("Red Eléctrica", self.val("electricidad")["textos"]["licencia"])


class Recogida(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def correr(self, dia, cambios=None, fallos=()):
        call = falso(cambios, fallos)
        with mock.patch.object(A, "call_tool", call):
            A.main(self.root, HOY + datetime.timedelta(days=dia))
        return call.llamadas

    def estado(self):
        return L.leer(self.root / "data" / "estado.json")["scripts"]["afondo"]

    def test_toca_dia_0_3_7_y_tras_un_fallo(self):
        ok = {"ultima_ejecucion": "2026-12-14", "ultima_sin_fallos": "2026-12-14", "n_fallos": 0}
        self.assertTrue(A.toca(None, HOY, True))
        self.assertTrue(A.toca(ok, HOY, False))  # sin datos
        self.assertFalse(A.toca(ok, HOY, True))
        self.assertFalse(A.toca(ok, HOY + datetime.timedelta(days=3), True))
        self.assertFalse(A.toca(ok, HOY + datetime.timedelta(days=6), True))
        self.assertTrue(A.toca(ok, HOY + datetime.timedelta(days=7), True))
        self.assertTrue(A.toca({**ok, "n_fallos": 1}, HOY + datetime.timedelta(days=1), True))

    def test_primera_ejecucion_pide_nueve_llamadas_y_fija_bases_sin_copias(self):
        ll = self.correr(0)
        self.assertEqual(len(ll), 9)
        self.assertEqual(len(list((self.root / "data" / "legislatura" / "fondo-base").glob("*.json"))), 8)
        self.assertFalse((self.root / "data" / "fondo").exists())
        self.assertEqual(set(self.estado()), {t["tema"] for t in A.TEMAS})

    def test_dia_3_no_llama_y_no_toca_data(self):
        self.correr(0)
        antes = huella(self.root)
        self.assertEqual(self.correr(3), [])
        self.assertEqual(huella(self.root), antes)
        self.assertTrue((self.root / "site" / "fondo" / "index.html").exists())

    def test_dia_7_llama_y_sin_cambios_no_hay_copia(self):
        self.correr(0)
        self.assertEqual(len(self.correr(7)), 9)
        self.assertFalse((self.root / "data" / "fondo").exists())
        self.assertEqual(self.estado()["embalses"]["ultima_sin_fallos"], "2026-12-21")

    def test_dia_7_con_cambio_guarda_copia_sin_textos_repetidos(self):
        self.correr(0)
        self.correr(7, {"embalses": lambda: embalses(agua_por_cuenca=90, fecha="2026-12-15")})
        copias = sorted((self.root / "data" / "fondo").rglob("*.json"))
        self.assertEqual([p.parent.name + "/" + p.name for p in copias], ["embalses/2026-12-21.json"])
        c = json.loads(copias[0].read_text(encoding="utf-8"))
        self.assertNotIn("textos", c)
        _, cs = A.cargar(self.root, "embalses")
        self.assertIn("textos", cs[-1][1])
        self.assertNotIn(" ", copias[0].read_text(encoding="utf-8")[:20])  # compacto

    def test_textos_distintos_si_se_guardan_en_la_copia(self):
        self.correr(0)
        r = embalses(agua_por_cuenca=90)
        r["sequia_y_escasez"]["que_es"] = "Otro aviso."
        self.correr(7, {"embalses": r})
        c = json.loads((self.root / "data" / "fondo" / "embalses" / "2026-12-21.json").read_text(encoding="utf-8"))
        self.assertEqual(c["textos"]["avisos"], ["Otro aviso."])

    def test_un_tema_caido_no_afecta_a_los_demas_y_main_no_falla(self):
        fallos = self.correr(0, fallos=("embalses",))
        self.assertEqual(len(fallos), 9)
        self.assertFalse((self.root / "data" / "legislatura" / "fondo-base" / "embalses.json").exists())  # la base no se fija
        self.assertEqual(len(list((self.root / "data" / "legislatura" / "fondo-base").glob("*.json"))), 7)
        self.assertEqual(self.estado()["embalses"]["n_fallos"], 1)
        self.assertEqual(self.estado()["zonas"]["n_fallos"], 0)
        self.assertIn("MCP caído", self.estado()["embalses"]["fallos"]["datos_a_fondo"])
        self.assertIn("Todavía no hay datos", (self.root / "site" / "fondo" / "embalses.html").read_text(encoding="utf-8"))
        # al día siguiente solo se reintenta el que falló
        self.assertEqual(self.correr(1), ["embalses"])
        self.assertTrue((self.root / "data" / "legislatura" / "fondo-base" / "embalses.json").exists())

    def test_dato_raro_conserva_la_copia_y_se_anota(self):
        self.correr(0)
        base = self.root / "data" / "legislatura" / "fondo-base" / "alimentos-consumo.json"
        antes = base.read_bytes()
        r = consumo()
        r["total"]["gasto_por_persona_euros"] = None
        self.correr(7, {"consumo_de_alimentos": r})
        self.assertEqual(base.read_bytes(), antes)
        self.assertFalse((self.root / "data" / "fondo" / "alimentos-consumo").exists())
        self.assertEqual(self.estado()["alimentos-consumo"]["n_fallos"], 1)
        self.assertEqual(self.estado()["alimentos-consumo"]["ultima_sin_fallos"], "2026-12-14")
        self.assertIn("Se muestra la última copia buena", (self.root / "site" / "fondo" / "consumo-alimentos.html").read_text(encoding="utf-8"))

    def test_segunda_ejecucion_del_dia_no_llama_y_deja_data_igual(self):
        self.correr(0)
        antes = huella(self.root)
        self.assertEqual(self.correr(0), [])
        self.assertEqual(huella(self.root), antes)


class Paginas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def correr(self, dia, cambios=None):
        with mock.patch.object(A, "call_tool", falso(cambios)):
            A.main(self.root, HOY + datetime.timedelta(days=dia))

    def pagina(self, slug):
        return (self.root / "site" / "fondo" / f"{slug}.html").read_text(encoding="utf-8")

    def test_nueve_paginas_con_navegacion_y_th_scope(self):
        self.correr(0)
        paginas = sorted(p.name for p in (self.root / "site" / "fondo").glob("*.html"))
        self.assertEqual(len(paginas), 9)
        for p in paginas:
            h = (self.root / "site" / "fondo" / p).read_text(encoding="utf-8")
            self.assertIn('<a href="../presupuestos.html">Presupuestos</a><a href="../contratos.html">Contratos</a><a href="../presidentes.html">Presidentes</a><a href="../europeo.html">Europa</a><a href="../luz.html">Luz</a><a href="../fondo/" aria-current="page">A fondo</a>', h)
            self.assertNotIn("<th>", h)
            self.assertIn("Datos de ¿Cómo va España?" if p != "electricidad.html" else "Red Eléctrica", h)

    def test_inversion_a_la_misma_fecha_y_sin_comparar_con_cerrados(self):
        self.correr(0)
        h = self.pagina("inversion")
        self.assertIn("2026, hasta octubre, frente a la misma fecha de 2025", h)
        self.assertIn("60,5 %", h)  # 2025 a la misma fecha
        self.assertIn("(provisional)", h)
        self.assertIn("No se compara un año cerrado con 2026", h)

    def test_mismo_periodo_dice_todavia_no_hay_dato_nuevo_y_otro_muestra_los_dos(self):
        self.correr(0)
        self.assertIn("Todavía no hay un dato nuevo", self.pagina("embalses"))
        self.correr(7, {"embalses": lambda: embalses(agua_por_cuenca=90, fecha="2026-12-15")})
        h = self.pagina("embalses")
        self.assertNotIn("Todavía no hay un dato nuevo", h)
        self.assertIn("50,0 % (8-12-2026)", h)
        self.assertIn("45,0 % (15-12-2026)", h)
        self.assertIn("estacional", h)

    def test_electricidad_periodos_y_licencia(self):
        self.correr(0)
        h = self.pagina("electricidad")
        self.assertIn("no comerciales", h)
        self.assertIn("septiembre de 2025 a agosto de 2026", h)
        self.assertIn("Solo las 6 tecnologías", h)

    def test_precios_sin_margenes_y_con_ambas_semanas(self):
        self.correr(0)
        h = self.pagina("precios-alimentos")
        self.assertIn("no se calculan márgenes", h)
        self.assertIn("8-11-2026", h)
        self.assertIn("6-12-2026", h)
        self.assertIn("sin dato", h)  # la carne no tiene precio en Mercas

    def test_zonas_entran_y_salen_frente_a_la_copia_anterior_y_a_la_base(self):
        self.correr(0)
        self.correr(7, {"zonas_tensionadas": zonas(extra=(7,), quitar=(0,), lista_a="2026-12-10")})
        self.correr(14, {"zonas_tensionadas": zonas(extra=(7, 8), quitar=(0,), lista_a="2026-12-20")})
        h = self.pagina("zonas-tensionadas")
        self.assertIn("Frente a la base (lista hasta la resolución del 29-10-2026): Entran 2: Mun &lt;7&gt; (Cataluña), Mun &lt;8&gt; (Cataluña); Salen 1: Mun &lt;0&gt; (Cataluña).", h)
        self.assertIn("Frente a la copia anterior (lista hasta la resolución del 10-12-2026): Entran 1: Mun &lt;8&gt; (Cataluña).", h)
        self.assertIn("<details>", h)
        self.assertNotIn("Mun <", h)  # escape

    def test_detalle_zonas_sin_cambios(self):
        d = A.POR_TEMA["zonas"]["validar"]({"zonas_tensionadas": zonas()})
        self.assertEqual(A.detalle_zonas(d, d), [])

    def test_viviendas_explica_las_dos_cifras(self):
        self.correr(0)
        h = self.pagina("viviendas-sin-residentes")
        self.assertIn("«Sin residentes» no es «vacía»", h)
        self.assertIn("30,0 %", h)
        self.assertIn("14,0 %", h)

    def test_poblacion_svg_accesible_y_pais_de_nacimiento(self):
        self.correr(0)
        h = self.pagina("poblacion")
        self.assertIn('role="img" aria-labelledby="piramide-t piramide-d"', h)
        self.assertIn('<title id="piramide-t">Pirámide de población de España, primer trimestre de 2026</title>', h)
        self.assertIn('<desc id="piramide-d">', h)
        self.assertEqual(h.count("<rect") - 2, 38)  # 19 grupos × 2 lados (menos las dos muestras de la leyenda)
        self.assertIn("no la nacionalidad", h)

    def test_escape_de_html_en_nombres_y_fuentes(self):
        self.correr(0, {"embalses": embalses(cuenca0="<script>alert(1)</script>")})
        h = self.pagina("embalses")
        self.assertNotIn("<script>", h)
        self.assertIn("&lt;script&gt;", h)
        self.assertIn("Fuente &lt;b&gt;", h)

    def test_indice_con_los_ocho_temas(self):
        self.correr(0)
        h = self.pagina("index")
        for t in A.TEMAS:
            self.assertIn(f'href="{t["slug"]}.html"', h)

    def test_buscador_metodologia_y_estado(self):
        urls = {e["u"] for e in B.construir(self.root)}
        self.assertTrue({"fondo/"} | {f"fondo/{t['slug']}.html" for t in A.TEMAS} <= urls)
        self.assertEqual(len([u for u in urls if u.startswith("fondo/")]), 9)
        self.assertIn('id="afondo"', M.seccion_afondo())
        self.assertIn("17. Fuentes y licencia", M.seccion_fuentes())

    def test_estado_semanal_solo_avisa_pasados_ocho_dias(self):
        def marca(hoy, ult):
            scripts = {"afondo": {"embalses": {"ultima_ejecucion": ult, "ultima_sin_fallos": ult, "n_fallos": 0, "fallos": {}}}}
            return E.render_bloques(scripts, hoy)
        self.assertNotIn("sin ejecutar", marca(HOY + datetime.timedelta(days=8), "2026-12-14"))
        self.assertIn("sin ejecutar desde hace más de 8 días", marca(HOY + datetime.timedelta(days=9), "2026-12-14"))
        self.assertEqual(set(E.BLOQUES["afondo"]), {t["tema"] for t in A.TEMAS})


class Feed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        for dia, cambios in ((0, None), (7, {"embalses": lambda: embalses(agua_por_cuenca=90, fecha="2026-12-15"),
                                              "zonas_tensionadas": zonas(extra=(7,), quitar=(0,), lista_a="2026-12-10")}),
                             (14, {"embalses": lambda: embalses(agua_por_cuenca=80, fecha="2026-12-22"), "zonas_tensionadas": zonas(extra=(7,), quitar=(0,), lista_a="2026-12-10")})):
            with mock.patch.object(A, "call_tool", falso(cambios)):
                A.main(self.root, HOY + datetime.timedelta(days=dia))

    def test_una_entrada_por_tema_y_dia_con_antes_y_ahora(self):
        es = F.entradas_afondo(self.root)
        embal = [e for e in es if e["id"].split("/afondo/")[1].endswith("/embalses")]
        self.assertEqual([e["fecha"] for e in embal], ["2026-12-21", "2026-12-28"])
        self.assertIn("50,0 % (8-12-2026) → 45,0 % (15-12-2026)", embal[0]["html"])
        self.assertIn("45,0 % (15-12-2026) → 40,0 % (22-12-2026)", embal[1]["html"])
        self.assertEqual(embal[0]["id"], f"{F.TAG}/afondo/2026-12-21/embalses")
        self.assertEqual(embal[0]["enlace"], f"{F.BASE_URL}fondo/embalses.html")

    def test_zonas_cuenta_los_que_entran_y_salen_y_un_dia_sin_cambio_no_da_entrada(self):
        zs = [e for e in F.entradas_afondo(self.root) if e["id"].endswith("/zonas")]
        self.assertEqual([e["fecha"] for e in zs], ["2026-12-21"])  # la copia del 28 no cambia nada
        self.assertIn("Entran 1: Mun &lt;7&gt; (Cataluña)", zs[0]["html"].replace("&amp;lt;", "&lt;").replace("&amp;gt;", "&gt;"))
        self.assertIn("Salen 1", zs[0]["html"])

    def test_ids_estables_y_atom_valido(self):
        ids = [e["id"] for e in F.entradas_afondo(self.root)]
        self.assertEqual(ids, [e["id"] for e in F.entradas_afondo(self.root)])
        self.assertEqual(len(ids), len(set(ids)))
        xml = F.render(F.entradas_afondo(self.root), HOY)
        self.assertEqual(len(ET.fromstring(xml).findall("a:entry", NS)), len(ids))

    def test_semanal_incluye_la_seccion(self):
        self.assertIn("afondo", [k for k, _ in F.SECCIONES])
        ctx = F.contexto(self.root)
        self.assertEqual(len(ctx["afondo"]), len(F.entradas_afondo(self.root)))


class Revision(unittest.TestCase):
    """Correcciones de la revisión: dato nuevo, textos, validación relajada y reintentos."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def correr(self, dia, cambios=None, fallos=()):
        call = falso(cambios, fallos)
        with mock.patch.object(A, "call_tool", call):
            A.main(self.root, HOY + datetime.timedelta(days=dia))
        return call.llamadas

    def pagina(self, slug):
        return (self.root / "site" / "fondo" / f"{slug}.html").read_text(encoding="utf-8")

    def val(self, tema, mutar=None, **kw):
        t = A.POR_TEMA[tema]
        rs = {c: RESPUESTAS[c](**kw) for c in t["llamadas"]}
        if mutar:
            mutar(rs)
        return t["validar"](rs)

    # 1. dato nuevo
    def test_mismo_periodo_con_otro_valor_es_cifra_revisada_y_no_dato_nuevo_ausente(self):
        self.correr(0)
        self.correr(7, {"embalses": lambda: embalses(agua_por_cuenca=90)})  # misma fecha, otro valor
        h = self.pagina("embalses")
        self.assertNotIn("Todavía no hay un dato nuevo", h)
        self.assertIn("(cifra revisada del mismo periodo)", h)

    def test_zonas_con_cambios_nunca_dice_que_no_hay_dato_nuevo(self):
        self.correr(0)
        self.correr(7, {"zonas_tensionadas": zonas(extra=(7,))})  # misma lista_a
        h = self.pagina("zonas-tensionadas")
        self.assertNotIn("Todavía no hay un dato nuevo", h)
        self.assertIn("Entran 1", h)

    def test_datos_iguales_dicen_todavia_no_hay_dato_nuevo(self):
        self.correr(0)
        self.correr(7)
        self.assertIn("Todavía no hay un dato nuevo", self.pagina("embalses"))

    def test_periodo_nuevo_en_una_fila_y_fila_que_ya_no_esta(self):
        self.correr(0)
        r = consumo(periodo="diciembre de 2025 a noviembre de 2026")
        r["por_comunidad"][3]["comunidad"] = "Nueva"
        r["categorias"] = r["categorias"][:-1]
        self.correr(7, {"consumo_de_alimentos": r})
        h = self.pagina("consumo-alimentos")
        self.assertNotIn("Todavía no hay un dato nuevo", h)
        self.assertIn("ya no está", h)
        self.assertIn("no estaba", h)

    # 2. viviendas
    def test_viviendas_porcentajes_sobre_el_total_y_dos_tablas_del_ine(self):
        self.correr(0)
        h = self.pagina("viviendas-sin-residentes")
        self.assertNotIn("De ellas", h)
        self.assertIn("% sobre el total de viviendas (52.000)", h)
        self.assertIn("salen de dos tablas distintas del INE", h)
        self.assertIn("La diferencia (4.320) no se explica con los datos que recibimos", h)
        self.assertNotIn("Juntan", h)
        self.assertNotIn("junta las", h)

    # 3 y 4. textos
    def test_ninguna_pagina_lleva_nombres_de_campo_ni_acentos_graves(self):
        import re
        self.correr(0)
        for p in (self.root / "site" / "fondo").glob("*.html"):
            h = p.read_text(encoding="utf-8")
            visible = re.sub(r"<style.*?</style>|<svg.*?</svg>", " ", h, flags=re.S)
            visible = re.sub(r"<[^>]+>", " ", visible)
            self.assertNotIn("`", visible, p.name)
            self.assertEqual(re.findall(r"\b[a-z]+_[a-z0-9_]+\b", visible), [], p.name)

    def test_cada_aviso_sale_una_sola_vez(self):
        self.correr(0)
        for t in A.TEMAS:
            h = self.pagina(t["slug"])
            base, _ = A.cargar(self.root, t["tema"])
            for a in base["datos"]["textos"]["avisos"]:
                self.assertEqual(h.count(a), 1, (t["tema"], a))
        self.assertEqual(self.pagina("poblacion").count("no la nacionalidad"), 1)
        e = self.pagina("electricidad")
        self.assertEqual(e.count("solo fines informativos y no comerciales"), 1)
        self.assertEqual(e.count("Red Eléctrica: solo"), 1)

    def test_electricidad_cita_con_ultimo_mes_y_fecha_de_recogida(self):
        self.correr(0)
        h = self.pagina("electricidad")
        self.assertIn("Último mes del dato: noviembre de 2026. Recogido el 14-12-2026 a través de ¿Cómo va España?", h)

    def test_fuente_sin_repetir_el_ministerio(self):
        self.correr(0, {"embalses": {**embalses(), "fuente": {"nombre": "Ministerio X, Boletín", "url": "https://example.org/b"},
                                     "sequia_y_escasez": {**embalses()["sequia_y_escasez"], "fuente": "Ministerio X, informe mensual"}}})
        h = self.pagina("embalses")
        self.assertEqual(h.count("Ministerio X"), 1)
        self.assertIn(">informe mensual</a>", h)

    def test_metodologia_dice_que_red_electrica_no_va_con_cc_by(self):
        m = M.seccion_afondo() + M.seccion_fuentes()
        self.assertIn("no van con la licencia CC BY 4.0", m)
        self.assertIn("mezcla la estación del año y la tendencia", m)
        self.correr(0)
        self.assertIn("Red Eléctrica", A.cargar(self.root, "electricidad")[0]["datos"]["textos"]["licencia"])

    # 5. validación relajada
    def test_minimos_razonables_en_lugar_de_recuentos_exactos(self):
        def recortar(rs):
            e = rs["generacion_electrica"]
            e["espana_ultimos_12_meses"]["por_tecnologia"] = e["espana_ultimos_12_meses"]["por_tecnologia"][:12]
            e["espana_ultimos_12_meses"]["gwh"] = 1200.0
            e["por_comunidad"] = e["por_comunidad"][:17]
            e["espana_en_el_periodo_de_las_comunidades"]["gwh"] = 1700.0
        d = self.val("electricidad", recortar)
        self.assertEqual((len(d["doce"][2]), len(d["comunidades"])), (12, 17))

        def menos_cuencas(rs):
            r = rs["embalses"]
            r["por_cuenca"] = r["por_cuenca"][:12]
            r["espana"].update({"embalses": 24, "agua_hm3": 1200, "capacidad_hm3": 2400, "porcentaje": 50.0})
        self.assertEqual(len(self.val("embalses", menos_cuencas)["cuencas"]), 12)

        def pocos(rs):
            p = rs["precios_de_los_alimentos"]["precios_en_origen"]
            p["mas_suben_en_un_ano"], p["mas_bajan_en_un_ano"] = p["mas_suben_en_un_ano"][:1], p["mas_bajan_en_un_ano"][:3]
        d = self.val("alimentos-precios", pocos)
        self.assertEqual((len(d["suben"]), len(d["bajan"])), (1, 3))

        def paises(rs):
            n = rs["nacidos_en_el_extranjero"]
            n["por_pais_de_nacimiento"] = n["por_pais_de_nacimiento"][:10]
            n["por_regiones_del_mundo"] = n["por_regiones_del_mundo"][:5]
            n["nacidos_en_el_extranjero"] = 50
            n["parte_de_la_poblacion"] = f"{round(50 / n['poblacion_total'] * 100, 1)}".replace(".", ",") + " %"
        d = self.val("poblacion", paises)
        self.assertEqual((len(d["nacidos"]["paises"]), len(d["nacidos"]["regiones"])), (10, 5))

    def test_zonas_comunidad_vacia_y_sin_fecha_de_fin(self):
        def m(rs):
            r = rs["zonas_tensionadas"]
            r["por_comunidad"].append({"comunidad": "Vacía", "municipios_n": 0, "municipios": []})
            r["por_comunidad"][1]["municipios"][0]["hasta"] = None
        d = self.val("zonas", m)
        self.assertEqual(d["comunidades"][-1], ["Vacía", []])
        self.assertIsNone(d["comunidades"][1][1][0][3])
        with mock.patch.object(A, "call_tool", falso({"zonas_tensionadas": lambda: _zonas_sin_fin()})):
            A.main(self.root, HOY)
        self.assertIn("sin fecha de fin", self.pagina("zonas-tensionadas"))

    def test_poblacion_de_trimestres_distintos_muestra_cada_periodo(self):
        def m(rs):
            rs["nacidos_en_el_extranjero"]["fecha"] = "2025-Q4"
        d = self.val("poblacion", m)
        self.assertEqual((d["fecha"], d["nacidos"]["fecha"]), ("2026-Q1", "2025-Q4"))
        r = A.resumir_poblacion(d)
        self.assertEqual((r[0][2], r[1][2]), ("primer trimestre de 2026", "cuarto trimestre de 2025"))
        pir, nac = poblacion()
        nac["fecha"] = "2025-Q4"
        with mock.patch.object(A, "call_tool", falso({"nacidos_en_el_extranjero": nac})):
            A.main(self.root, HOY)
        h = self.pagina("poblacion")
        self.assertIn("Nacidos en el extranjero, cuarto trimestre de 2025", h)
        self.assertIn("Pirámide de población, primer trimestre de 2026", h)

    def test_inversion_con_el_ano_en_curso_entre_los_cerrados_no_lo_duplica(self):
        def m(rs):
            r = rs["ejecucion_de_la_inversion"]
            r["anos_cerrados"].insert(0, {"ano": 2026, "provisional": True, "ministerio_de_transportes": par(1000, 500, 50), "todo_el_estado": par(2000, 1000, 50)})
        d = self.val("inversion", m)
        self.assertNotIn(2026, [c[0] for c in d["cerrados"]])

    def test_grupos_de_edad_no_contiguos_son_fallo(self):
        def m(rs):
            rs["piramide_de_poblacion"]["piramide"]["grupos"][3][0] = "20-24"
        with self.assertRaises(A.RespuestaInvalida):
            self.val("poblacion", m)

    # 6. reintentos
    def test_un_tema_que_falla_se_reintenta_una_vez_al_dia(self):
        self.assertEqual(len(self.correr(0, fallos=("embalses",))), 9)
        self.assertEqual(self.correr(0, fallos=("embalses",)), [])  # otro push el mismo día
        self.assertEqual(self.correr(1, fallos=("embalses",)), ["embalses"])
        self.assertEqual(self.correr(1, fallos=("embalses",)), [])

    def test_poblacion_no_repite_la_llamada_que_ya_funciono(self):
        self.assertEqual(self.correr(0, fallos=("nacidos_en_el_extranjero",))[-2:], ["piramide_de_poblacion", "nacidos_en_el_extranjero"])
        self.assertTrue((self.root / "data" / "fondo" / "poblacion" / "pendiente.json").exists())
        ll = self.correr(1)
        self.assertEqual(ll, ["nacidos_en_el_extranjero"])
        self.assertFalse((self.root / "data" / "fondo" / "poblacion" / "pendiente.json").exists())
        self.assertTrue((self.root / "data" / "legislatura" / "fondo-base" / "poblacion.json").exists())

    def test_pendiente_caduca_por_parte_y_se_tolera_ilegible(self):
        pend = self.root / "data" / "fondo" / "poblacion" / "pendiente.json"
        self.assertEqual(self.correr(0, fallos=("nacidos_en_el_extranjero",))[-2:], ["piramide_de_poblacion", "nacidos_en_el_extranjero"])
        self.assertEqual(self.correr(5, fallos=("nacidos_en_el_extranjero",)), ["nacidos_en_el_extranjero"])  # D+5: solo nacidos
        self.assertEqual(json.loads(pend.read_text(encoding="utf-8"))["partes"]["piramide_de_poblacion"]["dia"], "2026-12-14")  # no se renueva
        self.assertEqual(self.correr(8, fallos=("nacidos_en_el_extranjero",))[-2:], ["piramide_de_poblacion", "nacidos_en_el_extranjero"])  # D+8: caducada (y toca la recogida semanal de los demás)
        self.assertEqual(json.loads(pend.read_text(encoding="utf-8"))["partes"]["piramide_de_poblacion"]["dia"], "2026-12-22")
        pend.write_text("{no es json", encoding="utf-8")
        self.assertEqual(self.correr(9, fallos=("nacidos_en_el_extranjero",)), ["piramide_de_poblacion", "nacidos_en_el_extranjero"])
        pend.write_text('{"dia": "2026-12-22", "partes": {"piramide_de_poblacion": [1]}}', encoding="utf-8")  # formato antiguo
        self.assertEqual(self.correr(10, fallos=("nacidos_en_el_extranjero",)), ["piramide_de_poblacion", "nacidos_en_el_extranjero"])
        pend.write_text("[1, 2]", encoding="utf-8")  # una lista JSON en vez de un objeto
        self.assertEqual(self.correr(11, fallos=("nacidos_en_el_extranjero",)), ["piramide_de_poblacion", "nacidos_en_el_extranjero"])

    def test_poblacion_dice_habitantes_con_el_periodo_entre_parentesis(self):
        self.correr(0)
        self.assertIn("habitantes (primer trimestre de 2026)", self.pagina("poblacion"))

    # 8. textos menores
    def test_informe_de_sequia_con_mes_en_letra(self):
        self.correr(0)
        self.assertIn("informe de noviembre de 2026", self.pagina("embalses"))

    def test_zonas_dice_lista_hasta_la_resolucion_en_toda_la_pagina(self):
        self.correr(0)
        h = self.pagina("zonas-tensionadas")
        self.assertNotIn("lista del 29", h)
        self.assertIn("lista hasta la resolución del 29-10-2026", h)

    def test_inversion_cerrados_nombra_el_equivalente_del_ministerio(self):
        self.correr(0)
        self.assertIn("Ministerio de Transportes (o su equivalente de ese año)", self.pagina("inversion"))


def _zonas_sin_fin():
    r = zonas()
    del r["por_comunidad"][1]["municipios"][0]["hasta"]
    return r


class FeedInversion(unittest.TestCase):
    def test_inversion_nombra_todo_el_estado_si_cambia(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            for dia, r in ((0, None), (7, inversion(pct_t=65.5))):
                cambios = None
                if dia:
                    x = inversion()
                    x["ano_en_curso"]["todo_el_estado"] = par(19682275000, 9000000000, 45.7)
                    cambios = {"ejecucion_de_la_inversion": x}
                with mock.patch.object(A, "call_tool", falso(cambios)):
                    A.main(root, HOY + datetime.timedelta(days=dia))
            es = [e for e in F.entradas_afondo(root) if e["id"].endswith("/inversion")]
            self.assertEqual(len(es), 1)
            self.assertIn("Todo el Estado: ejecutado sobre presupuestado: 41,1 % (2026, hasta octubre) → 45,7 %", es[0]["html"])
            self.assertNotIn("Transportes", es[0]["html"])  # no cambió


if __name__ == "__main__":
    unittest.main()
