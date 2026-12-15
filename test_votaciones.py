import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import feed
import semanal
import votaciones as V

GRUPOS = ["PP", "PSOE", "MIXTO"]


def vot(id_, fecha, resultado="aprobada", dif=20, **grupos):
    voto = {"PP": "sí", "PSOE": "no", "MIXTO": "dividido", **grupos}
    return {"id": id_, "fecha": fecha, "tipo": "ley", "asunto": f"Asunto {id_}", "resultado": resultado, "votos": {"si": 180, "no": 160, "abstenciones": 1},
            "diferencia_entre_si_y_no": dif, "voto_de_cada_grupo": voto, "documento_oficial": f"https://example.org/{id_}", "legislatura": "XVI"}


def resumen():
    g = lambda n, **kw: {"grupo": n, "nombre": f"Grupo {n}", "escanos": 100, "votaciones": 10, "si": 5, "no": 3, "abstencion": 2, "voto_dividido": 0,
                         "ausente": 0, "sin_datos": 0, "del_lado_del_resultado_pct": 60.0, "asistencia_pct": 99.0, **kw}
    mixto = g("MIXTO")
    del mixto["del_lado_del_resultado_pct"]
    return {"legislatura": "XV", "periodo": "2023-09-19 a 2026-10-02", "total": 10, "aprobadas": 6, "rechazadas": 4, "grupos": [g("PP"), g("PSOE"), mixto],
            "coincidencia_entre_grupos_pct": {"PP": {"PSOE": 40.0}, "PSOE": {"PP": 40.0}}, "como_leer_la_coincidencia": "Coincidencia.",
            "como_leer_el_voto": "El voto es sí, no o abstención.", "fuente": {"nombre": "Escaño Abierto", "url": "https://example.org/ea"}, "licencia": "CC BY 4.0"}


class Mcp:
    """call_tool simulado: la XV responde según el filtro; la XVI según `xvi` (lista de votaciones) y `limite_real`."""
    def __init__(self, xvi=(), xv_ok=True, limite_real=None, legislatura_xv="XV", falla_dia=None):
        self.xvi, self.xv_ok, self.limite_real, self.legislatura_xv, self.falla_dia = list(xvi), xv_ok, limite_real, legislatura_xv, falla_dia
        self.llamadas = []

    def __call__(self, nombre, args=None):
        self.llamadas.append((nombre, args))
        if nombre == "congreso_de_los_diputados":
            if not self.xv_ok:
                raise RuntimeError("MCP caído")
            return {"votaciones_del_pleno": {**resumen(), "legislatura": self.legislatura_xv}}
        if args.get("hasta") == "2026-10-02":  # XV
            return {"legislatura": self.legislatura_xv, "encontradas": 7 if args.get("ajustadas") and "grupo" not in args else (3 if args.get("voto") == "si" else 2),
                    "votaciones": [], "fuente": {"nombre": "F", "url": "https://example.org/f"}, "licencia": "CC BY 4.0", "datos_oficiales": "https://example.org/oficial", "como_citar": "C"}
        sel = [v for v in self.xvi if args["desde"] <= v["fecha"] <= args.get("hasta", "9999")]
        if self.falla_dia and args.get("desde") == self.falla_dia == args.get("hasta"):
            raise RuntimeError("MCP caído ese día")
        if not sel:
            return {"legislatura": "XV", "encontradas": 0, "votaciones": []}
        lim = self.limite_real or args["limite"]
        return {"legislatura": "XVI", "encontradas": len(sel), "votaciones": sel[:lim]}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, mcp, hoy=datetime.date(2026, 12, 15)):
        with mock.patch.object(V, "call_tool", mcp), mock.patch("builtins.print"):
            return V.main(self.root, hoy)

    def estado(self):
        p = self.root / "data" / "estado.json"
        if not p.exists():
            return {"n_fallos": 0, "fallos": {}}
        b = json.loads(p.read_text(encoding="utf-8"))["scripts"]["votaciones"]
        return {"n_fallos": sum(x["n_fallos"] for x in b.values()), "fallos": {k: v for x in b.values() for k, v in x["fallos"].items()}}

    def dias(self):
        return sorted(p.stem for p in (self.root / "data" / "votaciones").glob("*.json")) if (self.root / "data" / "votaciones").exists() else []

    def pagina(self):
        return (self.root / "site" / "votaciones.html").read_text(encoding="utf-8")


class CierreXV(Base):
    def test_se_fija_una_vez_con_los_recuentos(self):
        mcp = Mcp()
        self.assertEqual(self.correr(mcp), 0)
        d = json.loads(self.root.joinpath(*V.RUTA_XV).read_text(encoding="utf-8"))
        self.assertEqual(set(d["grupos"]), {"PP", "PSOE"})  # sin el Mixto
        self.assertEqual(d["grupos"]["PP"]["derrotas"], {"si_rechazada": 3, "no_aprobada": 2, "total": 5})
        self.assertEqual(d["grupos"]["PP"]["derrotas_ajustadas"]["total"], 5)
        self.assertEqual(d["ajustadas"], 7)
        self.assertEqual(d["votaciones_del_pleno"]["total"], 10)
        self.assertEqual(d["textos"]["datos_oficiales"], "https://example.org/oficial")
        # 1 resumen + 2 grupos x 2 x 2 + 1 ajustadas + 1 XVI
        self.assertEqual(len(mcp.llamadas), 1 + 8 + 1 + 1)
        self.assertEqual([a for n, a in mcp.llamadas if n == "buscar_votaciones" and a.get("grupo") == "PP" and a["voto"] == "si" and a["resultado"] == "rechazada"][0]["desde"], "2023-09-19")
        mcp2 = Mcp()
        self.correr(mcp2)
        self.assertEqual(len(mcp2.llamadas), 1)  # solo la XVI: lo fijado no se repite

    def test_un_fallo_no_fija_nada_y_no_pone_el_job_en_rojo(self):
        self.assertEqual(self.correr(Mcp(xv_ok=False)), 0)
        self.assertFalse(self.root.joinpath(*V.RUTA_XV).exists())
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("Todavía no se ha podido recoger el cierre", self.pagina())

    def test_otra_legislatura_no_fija_nada(self):
        self.correr(Mcp(legislatura_xv="XVI"))
        self.assertFalse(self.root.joinpath(*V.RUTA_XV).exists())

    def test_fallo_en_un_recuento_no_fija_nada(self):
        mcp = Mcp()
        original = mcp.__call__
        def a_medias(nombre, args=None):
            if args and args.get("grupo") == "PSOE":
                raise RuntimeError("MCP caído")
            return original(nombre, args)
        self.correr(a_medias)
        self.assertFalse(self.root.joinpath(*V.RUTA_XV).exists())


class XVI(Base):
    def test_sin_votaciones_no_guarda_y_la_pagina_lo_dice(self):
        self.correr(Mcp())
        self.assertEqual(self.dias(), [])
        self.assertIn("La XVI legislatura aún no tiene votaciones del Pleno", self.pagina())
        self.assertEqual(self.estado()["n_fallos"], 0)

    def test_un_fichero_por_dia_y_segundo_dia_no_reescribe(self):
        xvi = [vot("a", "2026-12-02"), vot("b", "2026-12-02", "rechazada", 3), vot("c", "2026-12-09")]
        self.correr(Mcp(xvi))
        self.assertEqual(self.dias(), ["2026-12-02", "2026-12-09"])
        p = self.root / "data" / "votaciones" / "2026-12-02.json"
        self.assertEqual(len(json.loads(p.read_text(encoding="utf-8"))), 2)
        antes = (p.stat().st_mtime_ns, (self.root / "data" / "votaciones" / "2026-12-09.json").stat().st_mtime_ns)
        mcp = Mcp(xvi)
        self.correr(mcp)
        self.assertEqual(mcp.llamadas[-1][1]["desde"], "2026-12-09")  # pide desde el último día guardado
        self.assertEqual(antes[0], p.stat().st_mtime_ns)  # no reescribe lo que no cambia
        self.assertEqual(antes[1], (self.root / "data" / "votaciones" / "2026-12-09.json").stat().st_mtime_ns)
        mcp = Mcp(xvi + [vot("d", "2026-12-09")])
        self.correr(mcp)
        self.assertEqual(len(json.loads((self.root / "data" / "votaciones" / "2026-12-09.json").read_text(encoding="utf-8"))), 2)

    def test_recorte_pide_dia_a_dia_y_un_dia_que_no_cabe_se_anota(self):
        xvi = [vot("a", "2026-12-02"), vot("b", "2026-12-03"), vot("c", "2026-12-09")]
        mcp = Mcp(xvi, limite_real=1)
        self.correr(mcp)
        self.assertEqual(self.dias(), ["2026-12-02", "2026-12-03", "2026-12-09"])
        self.assertTrue(any(a.get("hasta") == a.get("desde") == "2026-12-03" for _, a in mcp.llamadas))
        # un día que no cabe: no se guarda y se anota
        self.setUp()
        xvi = [vot(str(i), "2026-12-02") for i in range(3)] + [vot("z", "2026-12-09")]
        with mock.patch.object(V, "MAX_PETICION", 1):
            self.correr(Mcp(xvi, limite_real=1))
        self.assertEqual(self.dias(), ["2026-12-09"])
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("2026-12-02", json.dumps(self.estado()["fallos"]))

    def test_un_dia_que_falla_se_anota_y_el_resto_se_guarda(self):
        xvi = [vot("a", "2026-12-02"), vot("c", "2026-12-09")]
        self.correr(Mcp(xvi, limite_real=1, falla_dia="2026-12-02"))
        self.assertEqual(self.dias(), ["2026-12-09"])
        self.assertEqual(self.estado()["n_fallos"], 1)

    def test_votacion_de_otra_legislatura_no_se_guarda(self):
        malo = vot("a", "2026-12-02")
        malo["legislatura"] = "XV"
        self.correr(Mcp([malo]))
        self.assertEqual(self.dias(), [])
        self.assertEqual(self.estado()["n_fallos"], 1)


class Validacion(Base):
    def correr_con(self, cambia):
        class M(Mcp):
            def __call__(s, nombre, args=None):
                r = super().__call__(nombre, args)
                if nombre == "congreso_de_los_diputados":
                    cambia(r["votaciones_del_pleno"])
                return r
        self.correr(M())
        return self.root.joinpath(*V.RUTA_XV).exists()

    def test_falta_una_clave_del_resumen_o_de_un_grupo_no_fija(self):
        for k in ("total", "aprobadas", "rechazadas", "periodo", "coincidencia_entre_grupos_pct"):
            self.setUp()
            self.assertFalse(self.correr_con(lambda v, k=k: v.pop(k)), k)
            self.assertEqual(self.estado()["n_fallos"], 1)
        for k in ("grupo", "nombre", "escanos", "votaciones", "si", "no", "abstencion", "voto_dividido"):
            self.setUp()
            self.assertFalse(self.correr_con(lambda v, k=k: v["grupos"][1].pop(k)), k)

    def test_recuento_filtrado_fuera_de_rango_no_fija(self):
        # el simulador devuelve 3 para «sí»: con si=2 en PP no cuadra
        self.assertFalse(self.correr_con(lambda v: v["grupos"][0].update(si=2)))
        self.assertIn("no está entre 0 y 2", json.dumps(self.estado()["fallos"], ensure_ascii=False))
        self.setUp()
        self.assertFalse(self.correr_con(lambda v: v["grupos"][1].update(no=1)))  # 2 aprobadas con «no» > 1
        self.setUp()
        self.assertFalse(self.correr_con(lambda v: v.update(total=5)))  # 7 ajustadas > 5
        self.setUp()
        self.assertTrue(self.correr_con(lambda v: None))

    def test_xvi_sin_legislatura_es_un_fallo(self):
        class M(Mcp):
            def __call__(s, nombre, args=None):
                r = super().__call__(nombre, args)
                if nombre == "buscar_votaciones" and "hasta" not in args:
                    r.pop("legislatura")
                return r
        self.correr(M([vot("a", "2026-12-02")]))
        self.assertEqual(self.dias(), [])
        self.assertIn("respuesta sin legislatura", json.dumps(self.estado()["fallos"], ensure_ascii=False))


class Mixto(Base):
    def test_balance_xvi_sin_derrotas_del_mixto_pero_con_sus_votos(self):
        b = V.balance([vot("1", "2026-12-02", "rechazada", 3, MIXTO="sí"), vot("2", "2026-12-02", "aprobada", 20, MIXTO="no")])["grupos"]["MIXTO"]
        self.assertEqual((b["si"], b["no"], b["votaciones"]), (1, 1, 2))
        for k in ("derrotas", "ajustadas", "ajustadas_perdidas", "del_lado_pct"):
            self.assertIsNone(b[k], k)
        self.assertEqual(V.balance([vot("1", "2026-12-02", "rechazada", 3)])["grupos"]["PP"]["derrotas"], 1)

    def test_pagina_xvi_mixto_con_guiones(self):
        self.correr(Mcp([vot("a", "2026-12-02", "rechazada", 3, MIXTO="sí")]))
        fila = next(f for f in self.pagina().split("<tr>") if f.startswith('<th scope="row">MIXTO'))
        self.assertEqual(fila.count("<td>—</td>"), 3)  # lado del resultado, derrotas, ajustadas perdidas
        self.assertIn("<td>1</td>", fila)
        xvi = self.pagina().split('id="xvi"')[1].split('id="xv"')[0]
        self.assertIn("El Grupo Mixto queda fuera de las derrotas y del porcentaje del lado del resultado porque reúne a partidos distintos.</p>", xvi)
        self.assertNotIn("votó dividido en", xvi)  # sin cifras de la XV en esta sección

    def test_texto_del_mixto_y_periodo_salen_del_fichero(self):
        self.correr(Mcp())
        h = self.pagina()
        self.assertIn("queda fuera de las derrotas y del porcentaje del lado del resultado porque reúne a partidos distintos: en la XV votó dividido en 0 de 10 votaciones (0 %).", h)
        self.assertIn("periodo con datos de la fuente: 19-9-2023 a 2-10-2026", h)
        self.assertNotIn("la mayoría", h)

    def test_metodologia_dice_el_periodo_del_fichero(self):
        import metodologia
        self.correr(Mcp())
        metodologia.main(self.root)
        h = (self.root / "site" / "metodologia.html").read_text(encoding="utf-8")
        self.assertIn("Periodo con datos de la fuente: 19-9-2023 a 2-10-2026", h)
        self.assertIn("reúne a partidos distintos", h)
        self.assertNotIn("casi nunca vota unido", h)


class Balance(unittest.TestCase):
    def setUp(self):
        self.vs = [vot("1", "2026-12-02", "aprobada", 20),                                   # PP sí gana, PSOE no pierde
                   vot("2", "2026-12-02", "rechazada", 3, PP="sí", PSOE="sí"),              # PP sí pierde (ajustada), PSOE sí pierde
                   vot("3", "2026-12-09", "aprobada", 10, PP="abstención", PSOE="dividido"),
                   vot("4", "2026-12-09", "rechazada", 40, PP="no", PSOE="no", MIXTO="no votó")]

    def test_recuentos_por_grupo(self):
        b = V.balance(self.vs)
        pp, ps = b["grupos"]["PP"], b["grupos"]["PSOE"]
        self.assertEqual((pp["votaciones"], pp["si"], pp["no"], pp["abstencion"]), (4, 2, 1, 1))
        self.assertEqual((pp["si_rechazada"], pp["no_aprobada"], pp["derrotas"]), (1, 0, 1))
        self.assertEqual(pp["del_lado_pct"], 66.7)  # 2 de 3 (la abstención no cuenta)
        self.assertEqual((ps["si"], ps["no"], ps["dividido"], ps["derrotas"]), (1, 2, 1, 2))
        self.assertEqual((ps["si_rechazada"], ps["no_aprobada"]), (1, 1))
        self.assertEqual((pp["ajustadas"], pp["ajustadas_perdidas"]), (1, 1))
        self.assertEqual(b["grupos"]["MIXTO"]["otros"], 1)
        self.assertEqual((b["total"], b["aprobadas"], b["rechazadas"], b["ajustadas"]), (4, 2, 2, 1))

    def test_coincidencia_excluye_dividido_y_otros(self):
        c = V.balance(self.vs)["coincidencia"]
        # PP/PSOE: v1 sí/no (no), v2 sí/sí (si), v3 PSOE dividido (fuera), v4 no/no (si): 2 de 3
        self.assertEqual(c["PP"]["PSOE"], 66.7)
        self.assertEqual(c["PSOE"]["PP"], 66.7)
        # PP/MIXTO: v1 mixto dividido, v2 dividido, v3 dividido, v4 no votó: nada comparable
        self.assertIsNone(c["PP"]["MIXTO"])

    def test_ajustada_es_cinco_o_menos(self):
        vs = [vot("1", "2026-12-02", dif=5), vot("2", "2026-12-02", dif=6)]
        self.assertEqual(V.balance(vs)["ajustadas"], 1)


class Pagina(Base):
    def test_con_datos(self):
        self.correr(Mcp([vot("a", "2026-12-02", "rechazada", 3), vot("b", "2026-12-09")]))
        h = self.pagina()
        self.assertEqual(h.count("<h1"), 1)
        self.assertIn("2 votaciones del Pleno: 1 aprobadas, 1 rechazadas y 1 ajustadas", h)
        self.assertIn('href="https://example.org/a"', h)
        self.assertIn("Cierre de la XV legislatura (periodo con datos de la fuente: 19-9-2023 a 2-10-2026)", h)
        self.assertIn('id="xv-pp"', h)
        self.assertIn("—", h)  # el Mixto no tiene porcentaje del lado del resultado ni derrotas
        self.assertIn("El voto es sí, no o abstención.", h)
        self.assertIn("https://example.org/ea", h)
        self.assertIn("CC BY 4.0", h)
        self.assertIn('href="erratas.html"', h)
        self.assertIn('href="metodologia.html#votaciones"', h)

    def test_sin_datos(self):
        self.correr(Mcp(xv_ok=False))
        h = self.pagina()
        self.assertIn("aún no tiene votaciones del Pleno", h)

    def test_solo_las_20_ultimas(self):
        vs = [vot(f"v{i:02d}", "2026-12-02") for i in range(25)]
        self.correr(Mcp(vs))
        self.assertIn("Las 20 últimas votaciones", self.pagina())


class FeedYSemanal(Base):
    def test_entrada_por_dia_de_pleno(self):
        self.correr(Mcp([vot("a", "2026-12-02", "rechazada", 3), vot("b", "2026-12-02")]))
        es = feed.entradas_votaciones(self.root)
        self.assertEqual(len(es), 1)
        self.assertEqual(es[0]["fecha"], "2026-12-02")
        self.assertEqual(es[0]["titulo"], "Votaciones del Pleno del 02-12-2026: 2, aprobadas 1, ajustadas 1")
        self.assertIn("Asunto a: rechazada", es[0]["html"])

    def test_sin_votaciones_no_hay_entradas(self):
        self.correr(Mcp())
        self.assertEqual(feed.entradas_votaciones(self.root), [])

    def test_seccion_del_semanal(self):
        self.correr(Mcp([vot("a", "2026-12-02"), vot("b", "2026-12-03")]))
        ctx = feed.contexto(self.root)
        c = feed.contenido_semana(self.root, datetime.date(2026, 11, 30), ctx)
        s = next(s for s in c["secciones"] if s["clave"] == "votaciones")
        self.assertEqual(s["n"], 2)
        self.assertEqual(len(s["partes"]), 2)  # una por día de Pleno
        self.assertIn("votaciones", [k for k, _ in feed.SECCIONES])


if __name__ == "__main__":
    unittest.main()
