import datetime
import inspect
import json
import pathlib
import re
import tempfile
import unittest

import bolsillo
import calendario as C
import cunadeitor
import pagina

D = datetime.date


def pub(fecha, que="IPC", hora="09:00", ids=("ipc-general",), **kw):
    return {"fecha": fecha, "hora": hora, "que_se_publica": que, "periodo": "noviembre de 2026", "organismo": "INE",
            "indicadores": [{"id": i, "nombre": i} for i in ids], "calendario_oficial": "https://example.org/cal", "la_web_lo_recoge": "a los pocos minutos de publicarse", **kw}


CTX = {"base": {"tasa-paro": {"seccion": "Empleo"}, "ipc-general": {"seccion": "Precios"}, "ipc-subyacente": {"seccion": "Precios"}, "pib-variacion-anual": {"seccion": "Economía"}},
       "balance": {"tasa-paro": {"comunidades": {"periodo": "2026"}, "provincias": {"periodo": "2026"}}, "ipc-general": {"comunidades": None, "provincias": None},
                   "pib-variacion-anual": {"comunidades": {"periodo": "2026"}, "provincias": None}}}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def copia(self, dia, pubs, **kw):
        d = self.root / "data" / dia
        d.mkdir(parents=True, exist_ok=True)
        (d / "proximas_publicaciones.json").write_text(json.dumps({"publicaciones": pubs, "calendarios_oficiales": [{"organismo": "INE", "url": "https://example.org/ine"}],
                                                                    "como_citar": "Cita del calendario.", **kw}), encoding="utf-8")

    def pagina(self, hoy):
        C.main(self.root, hoy)
        return (self.root / "site" / "calendario.html").read_text(encoding="utf-8")


class Semanas(unittest.TestCase):
    def test_agrupa_por_semana_iso_sin_lo_pasado(self):
        hoy = D(2026, 12, 15)  # martes
        ps = [pub("2026-12-14"), pub("2026-12-15"), pub("2026-12-20"), pub("2026-12-21"), pub("2026-12-27"), pub("2026-12-28"), pub("2027-01-05")]
        g = C.semanas(ps, hoy)
        self.assertEqual([t for t, _ in g], ["Esta semana (del 14-12 al 20-12)", "La semana que viene (del 21-12 al 27-12)", "Más adelante"])
        self.assertEqual([[p["fecha"] for p in x] for _, x in g], [["2026-12-15", "2026-12-20"], ["2026-12-21", "2026-12-27"], ["2026-12-28", "2027-01-05"]])

    def test_cambio_de_anio_semana_53_a_01(self):
        # 2026-W53 va del 28-12-2026 al 3-1-2027; la W01 de 2027 empieza el 4-1
        g = C.semanas([pub("2026-12-30"), pub("2027-01-02"), pub("2027-01-04")], D(2026, 12, 29))
        self.assertEqual([t for t, _ in g], ["Esta semana (del 28-12 al 3-1)", "La semana que viene (del 4-1 al 10-1)"])
        self.assertEqual([len(x) for _, x in g], [2, 1])

    def test_ordena_por_fecha_y_hora(self):
        g = C.semanas([pub("2026-12-16", hora="11:00"), pub("2026-12-16", hora="09:00"), pub("2026-12-15")], D(2026, 12, 15))
        self.assertEqual([(p["fecha"], p["hora"]) for p in g[0][1]], [("2026-12-15", "09:00"), ("2026-12-16", "09:00"), ("2026-12-16", "11:00")])


class PaginasDe(unittest.TestCase):
    def test_area(self):
        self.assertEqual(C.paginas_de("pib-variacion-anual", {**CTX, "balance": {}}), [("Informe de la legislatura: Economía", "legislatura/economia.html#pib-variacion-anual")])

    def test_territorial(self):
        self.assertEqual(C.paginas_de("tasa-paro", CTX), [("Informe de la legislatura: Empleo", "legislatura/empleo.html#tasa-paro"),
                                                         ("Balance por territorio (comunidades autónomas y provincias)", "legislatura/territorios/")])
        self.assertEqual(C.paginas_de("pib-variacion-anual", CTX)[1], ("Balance por territorio (comunidades autónomas)", "legislatura/territorios/"))

    def test_bolsillo(self):
        self.assertEqual(C.paginas_de("ipc-general", CTX), [("Informe de la legislatura: Precios", "legislatura/precios.html#ipc-general"), ("El bolsillo", "bolsillo.html")])
        self.assertEqual(C.paginas_de("euribor-12m", CTX), [("El bolsillo", "bolsillo.html")])  # sin línea base: solo el bolsillo
        self.assertEqual(C.paginas_de("salario-minimo", CTX), [("El bolsillo", "bolsillo.html")])

    def test_sin_pagina(self):
        self.assertEqual(C.paginas_de("ventas-industria", CTX), [])
        self.assertEqual(C.paginas_de("ipca-general", CTX), [])  # el IPCA no es el IPC del bolsillo

    def test_publicacion_sin_repetir_y_en_orden_fijo(self):
        p = pub("2026-12-15", ids=("ipc-general", "ipc-subyacente", "tasa-paro"))
        r = C.paginas_de_publicacion(p, CTX)
        self.assertEqual(r, [("Informe de la legislatura: Empleo", "legislatura/empleo.html#tasa-paro"), ("Informe de la legislatura: Precios", "legislatura/precios.html"),
                             ("Balance por territorio (comunidades autónomas y provincias)", "legislatura/territorios/"), ("El bolsillo", "bolsillo.html")])

    def test_a_fondo_no_se_enlaza(self):
        for i in ("electricidad-generada", "inversion-estado-ejecucion", "poblacion", "viviendas-vacias-pct"):
            self.assertFalse(any("fondo" in u for _, u in C.paginas_de(i, {"base": {i: {"seccion": "X"}}, "balance": {}})))


class AtadoAlCodigo(unittest.TestCase):
    def test_bolsillo_alimenta_lo_que_el_codigo_lee(self):
        # los ingredientes de la vivienda y el salario mínimo se leen por estos ids: si cambian en el código, cambia la constante
        ind = {i: {"valor": 1.5, "periodo": "2026-11", "serie": [["2026-11", 1184]]} for i in (*bolsillo.IDS_VIVIENDA, bolsillo.ID_SMI)}
        self.assertIsNotNone(bolsillo.ingredientes(ind))
        self.assertEqual(bolsillo.smi_en(ind, 2026, 11), 1184)
        for i in bolsillo.IDS_VIVIENDA:
            self.assertIsNone(bolsillo.ingredientes({k: v for k, v in ind.items() if k != i}))
            self.assertTrue(bolsillo.alimenta(i))
        self.assertTrue(bolsillo.alimenta(bolsillo.ID_SMI))

    def test_bolsillo_ipc_solo_con_guion(self):
        self.assertTrue(bolsillo.alimenta("ipc-grupo-vivienda"))
        self.assertFalse(bolsillo.alimenta("ipca-general"))
        self.assertFalse(bolsillo.alimenta("tasa-paro"))

    def test_el_bolsillo_usa_el_ipc_del_mcp_sin_id(self):
        src = inspect.getsource(bolsillo)
        for herramienta in ("inflacion_por_hogar", "mapa_de_la_inflacion", "lo_que_ha_subido_la_vida", "sueldo_frente_a_precios"):
            self.assertIn(herramienta, src)

    def test_urls_de_las_paginas_son_las_que_generan_los_scripts(self):
        import buscador
        self.assertEqual(C.LEG, buscador.LEG)
        self.assertIn((C.TERRITORIOS, "Comunidades autónomas y provincias"), [(u, c) for _, u, c in buscador.PAGINAS if u == C.TERRITORIOS])
        self.assertEqual(C.BOLSILLO, "bolsillo.html")
        self.assertIn(C.BOLSILLO, [u for _, u, _ in buscador.PAGINAS])


class Pagina(Base):
    def test_hoy_marcado_pasado_fuera_y_paginas(self):
        self.copia("2026-12-15", [pub("2026-12-14", "Antiguo"), pub("2026-12-15", "IPC"), pub("2026-12-17", "Paro registrado", ids=("tasa-paro",)), pub("2026-12-22", "Algo", ids=("zzz",)), pub("2027-01-05", "Lejos")])
        (self.root / "data" / "legislatura").mkdir(parents=True)
        (self.root / "data" / "legislatura" / "linea-base.json").write_text(json.dumps(CTX["base"]), encoding="utf-8")
        (self.root / "data" / "legislatura" / "territorios-balance-base.json").write_text(json.dumps(CTX["balance"]), encoding="utf-8")
        h = self.pagina(D(2026, 12, 15))
        self.assertNotIn("Antiguo", h)
        self.assertIn("<strong>Hoy</strong>, martes 15-12-2026", h)
        self.assertIn("jueves 17-12-2026", h)
        self.assertEqual(h.count("<h1"), 1)
        self.assertIn("Esta semana (del 14-12 al 20-12)", h)
        self.assertIn("Más adelante", h)
        self.assertIn('href="legislatura/empleo.html#tasa-paro"', h)
        self.assertIn('href="bolsillo.html"', h)
        self.assertIn("<td>—</td>", h)  # el indicador desconocido no tiene páginas
        self.assertIn('href="https://example.org/cal"', h)
        self.assertIn("Cita del calendario.", h)
        self.assertIn('href="metodologia.html#calendario"', h)
        self.assertIn('href="erratas.html"', h)
        self.assertNotIn("Calendario del", h)  # la copia es de hoy: sin aviso

    def test_la_nota_del_origen_sale_una_vez_y_solo_difiere_en_su_fila(self):
        self.copia("2026-12-15", [pub("2026-12-15"), pub("2026-12-16", "Otra"), pub("2026-12-17", "Rara", la_web_lo_recoge="al día siguiente")])
        h = self.pagina(D(2026, 12, 15))
        self.assertEqual(h.count("a los pocos minutos de publicarse"), 1)
        self.assertEqual(h.count("al día siguiente"), 1)
        self.assertLess(h.index("a los pocos minutos"), h.index("<h2"))  # en la introducción
        self.copia("2026-12-15", [pub("2026-12-15"), pub("2026-12-16", "Otra")])
        h = self.pagina(D(2026, 12, 15))
        self.assertEqual(h.count("La web de origen lo recoge"), 1)

    def test_aviso_de_copia_antigua(self):
        self.copia("2026-12-12", [pub("2026-12-16")])
        h = self.pagina(D(2026, 12, 15))
        self.assertIn("Calendario del 12-12-2026", h)
        self.assertIn("no la de hoy (15-12-2026)", h)

    def test_usa_la_ultima_copia(self):
        self.copia("2026-12-12", [pub("2026-12-16", "Vieja")])
        self.copia("2026-12-14", [pub("2026-12-16", "Nueva")])
        h = self.pagina(D(2026, 12, 15))
        self.assertIn("Nueva", h)
        self.assertNotIn("Vieja", h)

    def test_sin_copia(self):
        self.assertIn("Todavía no hay una copia del calendario", self.pagina(D(2026, 12, 15)))

    def test_copia_sin_nada_desde_hoy(self):
        self.copia("2026-12-15", [pub("2026-12-01")])
        self.assertIn("No hay publicaciones previstas desde hoy", self.pagina(D(2026, 12, 15)))

    def test_escape(self):
        self.copia("2026-12-15", [pub("2026-12-15", "<b>x</b>")])
        h = self.pagina(D(2026, 12, 15))
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", h)
        self.assertNotIn("<b>x</b>", h)

    def test_main_devuelve_0(self):
        self.assertEqual(C.main(self.root, D(2026, 12, 15)), 0)


class Portada(unittest.TestCase):
    def test_bloque_con_lo_que_queda_de_la_semana(self):
        proximas = {"publicaciones": [pub("2026-12-14", "Pasada"), pub("2026-12-15", "IPC"), pub("2026-12-20", "Domingo"), pub("2026-12-21", "Otra semana")]}
        h = cunadeitor.bloque_semana(proximas, D(2026, 12, 15))
        self.assertIn("Esta semana se publica", h)
        self.assertIn("15-12-2026 09:00 · IPC (INE)", h)
        self.assertIn("Domingo", h)
        self.assertNotIn("Pasada", h)
        self.assertNotIn("Otra semana", h)
        self.assertIn('<a href="calendario.html">', h)
        self.assertIn('href="../calendario.html"', cunadeitor.bloque_semana(proximas, D(2026, 12, 15), "../"))

    def test_sin_copia_no_sale_nada(self):
        self.assertEqual(cunadeitor.bloque_semana({}, D(2026, 12, 15)), "")
        self.assertEqual(cunadeitor.bloque_semana({"publicaciones": []}, D(2026, 12, 15)), "")
        self.assertEqual(cunadeitor.bloque_semana(None, D(2026, 12, 15)), "")

    def test_nada_que_quede_esta_semana(self):
        h = cunadeitor.bloque_semana({"publicaciones": [pub("2026-12-21")]}, D(2026, 12, 20))
        self.assertIn("No quedan publicaciones previstas esta semana", h)

    def test_portada_y_pagina_listan_lo_mismo_la_misma_semana(self):
        ps = [pub("2026-12-13", "Pasada"), pub("2026-12-15", "A"), pub("2026-12-15", "B", hora="10:00"), pub("2026-12-20", "Domingo"), pub("2026-12-21", "Lunes siguiente"),
              pub("2027-01-03", "Cruce"), pub("2027-01-04", "Otro año")]
        for hoy in (D(2026, 12, 15), D(2026, 12, 20), D(2026, 12, 21), D(2026, 12, 30), D(2027, 1, 3)):
            semana = C.semanas(ps, hoy)
            esperadas = [(p["fecha"], p["que_se_publica"]) for t, g in semana if t.startswith("Esta semana") for p in g]
            h = cunadeitor.bloque_semana({"publicaciones": ps}, hoy)
            en_portada = [(f, q) for f, q in ((x["fecha"], x["que_se_publica"]) for x in ps) if re.search(re.escape(f"{'-'.join(reversed(f.split('-')))} ") + r"\d\d:\d\d · " + re.escape(q) + r" \(", h)]
            self.assertEqual(sorted(en_portada), sorted(esperadas), hoy)
        self.assertEqual(pagina.semana_de(D(2027, 1, 3)), (D(2026, 12, 28), D(2027, 1, 3)))

    def test_la_portada_lo_lleva(self):
        datos = {"resumen_de_espana": {"cifras_principales": []}, "ultimos_datos": {"publicaciones": []}, "proximas_publicaciones": {"publicaciones": [pub("2026-12-15", "IPC")]}}
        self.assertIn("Esta semana se publica", cunadeitor.render("2026-12-15", datos))
        datos["proximas_publicaciones"] = {}
        self.assertNotIn("Esta semana se publica", cunadeitor.render("2026-12-15", datos))


if __name__ == "__main__":
    unittest.main()
