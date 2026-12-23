import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import buscador
import contrato
import europeo as E
import feed

D = datetime.date
PARTIDOS = ["PP", "PSOE", "VOX"]


def vot(fecha, asunto="Asunto", resultado="aprobada", pp="sí", psoe="sí", vox="no", **kw):
    return {"fecha": fecha, "asunto": asunto, "que_se_vota": "Resolución", "documento": "A10-1/2026", "resultado": resultado,
            "votos_de_todo_el_parlamento": {"si": 400, "no": 200, "abstenciones": 10}, "voto_de_cada_partido_espanol": {"PP": pp, "PSOE": psoe, "VOX": vox},
            "votaciones_nominales": f"https://example.org/{fecha}", **kw}


def partido(p, escanos, dividido=True, con_resultado="50,0 %"):
    r = {"partido": p, "nombre": f"Nombre {p}", "escanos": escanos, "grupo_del_parlamento": "G", "votaciones": 3, "votaciones_con_escano": 3, "no_voto_en": 0, "si": "66,7 %", "no": "33,3 %",
         "abstencion": "0,0 %", "con_el_resultado": con_resultado, "coincide_con": {q: "70,0 %" for q in PARTIDOS if q != p}}
    if dividido:
        r["dividido"] = "0,0 %"
    return r


def resumen(votaciones, **kw):
    desde = min((v["fecha"] for v in votaciones), default="2026-10-01")
    r = {"legislatura": "10.ª", "periodo_con_datos": f"{desde} a 2026-12-17", "eurodiputados_espanoles": 3, "votaciones_finales": len(votaciones), "aprobadas": 2, "rechazadas": 1,
         "partidos": [partido("PP", 22, con_resultado="100,0 %"), partido("PSOE", 20, dividido=False), partido("VOX", 6)],
         "eurodiputados": [{"nombre": "Ana PÉREZ", "partido": "PP", "grupo": "PPE", "desde": "2024-07-16", "voto_en": "81,2 %", "ficha_oficial": "https://example.org/meps/1"}],
         "como_leer_el_voto": "Regla del 80 %. `votaciones_con_escano` cuenta y `no_voto_en` también, con `otro`.", "fuente": {"nombre": "Parlamento Europeo", "url": "https://example.org/f"}, "licencia": "Licencia propia del Parlamento.", "como_citar": "Cita.",
         "enlace": "https://example.org/e"}
    r.update(kw)
    return r


class Mcp:
    """Simula parlamento_europeo: filtra por desde/hasta y recorta a `tope` votaciones, como la herramienta real."""

    def __init__(self, votaciones, tope=50, rota=False, resumen_roto=False, **kw):
        self.votaciones, self.tope, self.rota, self.resumen_roto, self.kw, self.llamadas = votaciones, tope, rota, resumen_roto, kw, []

    def __call__(self, nombre, args=None):
        assert nombre == "parlamento_europeo"
        args = args or {}
        self.llamadas.append(args)
        if args.get("ver") != "votaciones":
            if self.resumen_roto:
                raise RuntimeError("caído")
            return resumen(self.votaciones, **self.kw)
        if self.rota:
            raise RuntimeError("caído")
        sel = sorted((v for v in self.votaciones if args["desde"] <= v["fecha"] <= args["hasta"]), key=lambda v: v["fecha"], reverse=True)
        return {"encontradas": len(sel), "votaciones": sel[:self.tope]}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, votaciones, hoy=D(2026, 12, 20), **kw):
        mcp = Mcp(votaciones, **kw)
        with mock.patch.object(E, "call_tool", mcp), mock.patch("builtins.print"):
            self.codigo = E.main(self.root, hoy)
        return mcp

    def dias(self):
        return E.dias_guardados(self.root)

    def resumenes(self):
        d = self.root / "data" / "europeo" / "resumen"
        return sorted(p.stem for p in d.glob("*.json")) if d.exists() else []

    def pagina(self):
        return (self.root / "site" / "europeo.html").read_text(encoding="utf-8")

    def estado(self):
        p = self.root / "data" / "estado.json"
        return json.loads(p.read_text(encoding="utf-8"))["scripts"]["europeo"] if p.exists() else {}


TRES = [vot("2026-10-08"), vot("2026-11-12", "Otro", "rechazada", pp="no", psoe="sí", vox="dividido"), vot("2026-12-17", "Tercero")]


class Resumen(Base):
    def test_guarda_solo_si_cambia_y_sin_voto_en(self):
        self.correr(TRES, hoy=D(2026, 12, 20))
        self.assertEqual(self.resumenes(), ["2026-12-20"])
        c = json.loads((self.root / "data" / "europeo" / "resumen" / "2026-12-20.json").read_text(encoding="utf-8"))
        self.assertNotIn('"voto_en"', json.dumps(c))
        self.assertEqual(sorted(c["eurodiputados"][0]), ["desde", "ficha_oficial", "grupo", "nombre", "partido"])
        self.assertNotIn("dividido", c["partidos"][1])  # un partido con un solo eurodiputado no trae «dividido»
        self.correr(TRES, hoy=D(2026, 12, 21))
        self.assertEqual(self.resumenes(), ["2026-12-20"])
        self.correr(TRES, hoy=D(2026, 12, 22), aprobadas=5)
        self.assertEqual(self.resumenes(), ["2026-12-20", "2026-12-22"])

    def test_claves_que_faltan(self):
        for q in ("partidos", "como_leer_el_voto", "votaciones_finales"):
            r = resumen(TRES)
            del r[q]
            with self.subTest(q), self.assertRaises(E.RespuestaInvalida):
                E.validar_resumen(r)

    def test_resumen_roto_se_anota_y_la_pagina_usa_lo_guardado(self):
        self.correr(TRES)
        self.correr(TRES, hoy=D(2026, 12, 21), resumen_roto=True)
        self.assertEqual(self.codigo, 0)
        self.assertEqual(self.estado()["resumen"]["n_fallos"], 1)
        self.assertIn("Parlamento Europeo", self.pagina())


class Votaciones(Base):
    def test_primera_recogida_por_meses(self):
        mcp = self.correr(TRES)
        self.assertEqual(self.dias(), ["2026-10-08", "2026-11-12", "2026-12-17"])
        vs = [a for a in mcp.llamadas if a.get("ver") == "votaciones"]
        self.assertEqual([(a["desde"], a["hasta"]) for a in vs], [("2026-10-08", "2026-10-31"), ("2026-11-01", "2026-11-30"), ("2026-12-01", "2026-12-20")])
        self.assertEqual(self.estado()["votaciones"]["n_fallos"], 0)

    def test_incremental_desde_el_ultimo_dia(self):
        self.correr(TRES)
        nuevas = TRES + [vot("2026-12-18", "Nuevo")]
        mcp = self.correr(nuevas, hoy=D(2026, 12, 21))
        vs = [a for a in mcp.llamadas if a.get("ver") == "votaciones"]
        self.assertEqual([(a["desde"], a["hasta"]) for a in vs], [("2026-12-17", "2026-12-21")])
        self.assertEqual(self.dias()[-1], "2026-12-18")

    def test_dia_sin_cambios_no_se_reescribe(self):
        self.correr(TRES)
        with mock.patch.object(E, "guardar") as g, mock.patch.object(E, "call_tool", Mcp(TRES)), mock.patch("builtins.print"):
            E.main(self.root, D(2026, 12, 21))
        self.assertEqual([c.args[0].parent.name for c in g.call_args_list if "votaciones" in str(c.args[0])], [])

    def test_dia_que_cambia_se_reescribe(self):
        self.correr(TRES)
        cambiadas = [dict(v) for v in TRES]
        cambiadas[2]["resultado"] = "rechazada"
        self.correr(cambiadas, hoy=D(2026, 12, 21))
        self.assertEqual(E.cargar_dias(self.root)[-1][1][0]["resultado"], "rechazada")

    def test_recorte_se_parte_por_la_mitad(self):
        mismo_mes = [vot(f"2026-11-{d:02d}", f"A{d}") for d in (3, 5, 10, 20, 25)]
        mcp = self.correr(mismo_mes, tope=3)
        self.assertEqual(self.dias(), ["2026-11-03", "2026-11-05", "2026-11-10", "2026-11-20", "2026-11-25"])
        self.assertGreater(len(mcp.llamadas), 3)
        self.assertEqual(self.estado()["votaciones"]["n_fallos"], 0)

    def test_dia_que_no_cabe_se_anota_y_no_se_guarda(self):
        muchas = [vot("2026-11-12", f"A{i}") for i in range(4)] + [vot("2026-11-20", "B")]
        self.correr(muchas, tope=3)
        self.assertEqual(self.dias(), ["2026-11-20"])
        e = self.estado()["votaciones"]
        self.assertEqual(e["n_fallos"], 2)  # el día que no cabe y la diferencia con las votaciones finales de la fuente
        self.assertIn("no caben", e["fallos"]["2026-11-12"])
        self.assertEqual(e["fallos"]["suma"], "guardadas 1, la fuente dice 5")
        self.assertEqual(self.codigo, 0)

    def pedidos(self, mcp):
        return [(a["desde"], a["hasta"]) for a in mcp.llamadas if a.get("ver") == "votaciones"]

    def test_lo_guardado_que_no_suma_vuelve_a_recoger_todo_una_vez_por_cifra(self):
        self.correr(TRES)
        borrado = self.root / "data" / "europeo" / "votaciones" / "2026-10-08.json"
        borrado.unlink()
        con_nueva = TRES + [vot("2026-12-18", "Nuevo")]  # la cifra de la fuente cambia (3 -> 4) y falta un día guardado
        mcp = self.correr(con_nueva, hoy=D(2026, 12, 21))
        self.assertEqual(self.dias(), ["2026-10-08", "2026-11-12", "2026-12-17", "2026-12-18"])
        # la completa pide todos los meses del periodo, además de la incremental
        self.assertEqual(self.pedidos(mcp), [("2026-12-17", "2026-12-21"), ("2026-10-08", "2026-10-31"), ("2026-11-01", "2026-11-30"), ("2026-12-01", "2026-12-21")])
        self.assertEqual(json.loads((self.root / "data" / "europeo" / "revision.json").read_text(encoding="utf-8")), {"votaciones_finales": 4})
        # con la misma cifra de la fuente y sin cambios: no se repite ni se reescribe nada
        mcp2 = Mcp(con_nueva)
        with mock.patch.object(E, "guardar") as g, mock.patch.object(E, "call_tool", mcp2), mock.patch("builtins.print"):
            E.main(self.root, D(2026, 12, 22))
        self.assertEqual(self.pedidos(mcp2), [("2026-12-18", "2026-12-22")])
        self.assertEqual([c for c in g.call_args_list if "votaciones" in str(c.args[0])], [])

    def test_misma_cifra_que_no_suma_no_repite_y_anota_la_diferencia(self):
        votos = TRES + [vot("2026-12-17", "Cuarto")]  # la fuente dirá 4 y solo 3 llegan
        mcp = Mcp(TRES, votaciones_finales=4)
        with mock.patch.object(E, "call_tool", mcp), mock.patch("builtins.print"):
            E.main(self.root, D(2026, 12, 20))
        self.assertEqual(self.estado()["votaciones"]["fallos"]["suma"], "guardadas 3, la fuente dice 4")
        mcp2 = Mcp(TRES, votaciones_finales=4)
        with mock.patch.object(E, "call_tool", mcp2), mock.patch("builtins.print"):
            E.main(self.root, D(2026, 12, 21))
        self.assertEqual(self.pedidos(mcp2), [("2026-12-17", "2026-12-21")])
        self.assertEqual(self.estado()["votaciones"]["fallos"]["suma"], "guardadas 3, la fuente dice 4")
        mcp3 = Mcp(TRES, votaciones_finales=5)  # una cifra distinta sí repite
        with mock.patch.object(E, "call_tool", mcp3), mock.patch("builtins.print"):
            E.main(self.root, D(2026, 12, 22))
        self.assertGreater(len(self.pedidos(mcp3)), 1)
        self.assertEqual(votos[-1]["asunto"], "Cuarto")

    def test_dia_que_no_cabe_marca_la_revision_y_no_repite(self):
        muchas = [vot("2026-11-12", f"A{i}") for i in range(4)] + [vot("2026-11-20", "B")]
        mcp = self.correr(muchas, tope=3)
        rev = json.loads((self.root / "data" / "europeo" / "revision.json").read_text(encoding="utf-8"))
        self.assertEqual(rev, {"votaciones_finales": 5, "no_caben": ["2026-11-12"]})
        self.assertIn("no caben", self.estado()["votaciones"]["fallos"]["2026-11-12"])
        mcp2 = self.correr(muchas, hoy=D(2026, 12, 21), tope=3)
        self.assertEqual(self.pedidos(mcp2), [("2026-11-20", "2026-12-21")])  # solo la incremental

    def test_recogida_completa_con_fallo_no_marca_la_revision(self):
        self.correr(TRES, rota=True)
        self.assertFalse((self.root / "data" / "europeo" / "revision.json").exists())

    def test_fallo_con_exit_0(self):
        self.correr(TRES, rota=True)
        self.assertEqual(self.codigo, 0)
        self.assertEqual(self.dias(), [])
        self.assertGreaterEqual(self.estado()["votaciones"]["n_fallos"], 1)
        self.assertIn("Parlamento Europeo", self.pagina())

    def test_lista_blanca_de_votos(self):
        v = vot("2026-11-12", extra="x", otra={"a": 1})
        g = E.votacion(v)
        self.assertEqual(sorted(g), ["asunto", "documento", "fecha", "que_se_vota", "resultado", "votaciones_nominales", "voto_de_cada_partido_espanol", "votos_de_todo_el_parlamento"])
        self.assertNotIn("extra", g)
        with self.assertRaises(E.RespuestaInvalida):
            E.votacion(vot("2026-11-12", pp="quizá"))
        with self.assertRaises(E.RespuestaInvalida):
            E.votacion({**vot("2026-11-12"), "resultado": "empate"})
        self.assertEqual(E.votacion(vot("2026-11-12", pp="no votó"))["voto_de_cada_partido_espanol"]["PP"], "no votó")

    def test_votacion_invalida_anota_el_tramo_y_no_guarda_nada_de_el(self):
        malas = [vot("2026-11-12"), vot("2026-11-13", pp="quizá")]
        self.correr(malas)
        self.assertEqual(self.dias(), [])
        self.assertGreaterEqual(self.estado()["votaciones"]["n_fallos"], 1)

    def test_meses(self):
        self.assertEqual(E.meses(D(2026, 11, 20), D(2027, 1, 5)), [(D(2026, 11, 20), D(2026, 11, 30)), (D(2026, 12, 1), D(2026, 12, 31)), (D(2027, 1, 1), D(2027, 1, 5))])


class Recuento(Base):
    def test_recuento_propio(self):
        r = E.recuento(TRES, PARTIDOS)
        self.assertEqual((r["PP"]["si"], r["PP"]["no"], r["PP"]["del_lado"], r["PP"]["del_lado_pct"]), (2, 1, 3, 100.0))
        self.assertEqual((r["VOX"]["dividido"], r["VOX"]["votaciones"], r["VOX"]["del_lado_pct"]), (1, 3, 0.0))
        self.assertEqual(E.porcentaje("91,7 %"), 91.7)
        self.assertIsNone(E.porcentaje("—"))

    def test_igual_o_distinto_que_la_fuente(self):
        self.correr(TRES)
        h = self.pagina()
        self.assertIn("<td>66,7 %</td><td>50,0 %</td><td>distinto</td>", h)  # PSOE: nuestro 66,7 frente a 50,0 de la fuente
        self.assertIn("<td>100,0 %</td><td>100,0 %</td><td>igual</td>", h)  # PP
        self.assertIn("Nuestro porcentaje difiere del de la fuente en: PSOE, VOX", h)
        self.assertNotIn("coincide con el de la fuente en todos", h)

    def test_si_coincide_lo_dice(self):
        partidos = [partido("PP", 22, con_resultado="100,0 %"), partido("PSOE", 20, dividido=False, con_resultado="66,7 %"), partido("VOX", 6, con_resultado="0,0 %")]
        self.correr(TRES, partidos=partidos)
        self.assertIn("coincide con el de la fuente en todos los partidos", self.pagina())


class Pagina(Base):
    def test_pagina(self):
        self.correr(TRES)
        h = self.pagina()
        self.assertEqual(h.count("<h1"), 1)
        self.assertIn("Regla del 80 %. las votaciones con escaño cuenta y las veces que no votó también, con otro.", h)
        self.assertNotIn("`", h)
        self.assertIn("Licencia propia del Parlamento.", h)
        self.assertIn('id="partido-pp"', h)
        self.assertIn('href="https://example.org/2026-12-17"', h)
        self.assertIn('href="https://example.org/meps/1"', h)
        self.assertIn('href="metodologia.html#europeo"', h)
        self.assertIn('href="erratas.html"', h)
        self.assertNotIn("81,2", h)
        self.assertIn("16-7-2024", h)
        self.assertIn("2026-10-08 a 2026-12-17".replace("2026-10-08", "8-10-2026").replace("2026-12-17", "17-12-2026"), h)

    def test_orden_de_la_fuente_y_ultimas_mas_recientes_primero(self):
        self.correr(TRES)
        h = self.pagina()
        self.assertLess(h.index('id="partido-pp"'), h.index('id="partido-psoe"'))
        self.assertLess(h.index('id="partido-psoe"'), h.index('id="partido-vox"'))
        u = h[h.index('id="ultimas"'):]
        self.assertLess(u.index("17-12-2026"), u.index("12-11-2026"))
        self.assertLess(u.index("12-11-2026"), u.index("8-10-2026"))

    def test_30_ultimas_como_mucho(self):
        muchas = [vot(f"2026-11-{d:02d}", f"A{d}") for d in range(1, 31)] + [vot(f"2026-12-{d:02d}", f"B{d}") for d in range(1, 11)]
        self.correr(muchas)
        u = self.pagina()
        u = u[u.index('id="ultimas"'):u.index('id="eurodiputados"')]
        self.assertIn("Las 30 últimas votaciones", u)
        self.assertEqual(u.count("Votaciones nominales</a>"), 30)

    def test_sin_datos(self):
        with mock.patch.object(E, "call_tool", side_effect=RuntimeError("x")), mock.patch("builtins.print"):
            self.assertEqual(E.main(self.root, D(2026, 12, 20)), 0)
        self.assertIn("Todavía no se han podido recoger", self.pagina())


class Integracion(Base):
    def test_feed_no_se_inunda_con_la_primera_recogida(self):
        viejas = [vot(f"2025-{m:02d}-10", f"A{m}") for m in range(1, 13)] + [vot("2026-12-17", "Reciente")]
        self.correr(viejas, hoy=D(2026, 12, 20))
        self.assertEqual(len(feed.entradas_europeo(self.root)), 13)  # una por día de Pleno guardado...
        es = feed.entradas(self.root, D(2026, 12, 20))
        eu = [e for e in es if "/europeo/" in e["id"]]
        self.assertEqual([e["fecha"] for e in eu], ["2026-12-17"])  # ...pero el feed solo recoge los últimos 30 días
        self.assertEqual(eu[0]["titulo"], "Parlamento Europeo, 17-12-2026: 1 votaciones finales")

    def test_titulo_del_feed_con_fecha_sin_ceros(self):
        self.correr([vot("2026-12-08", "Corto")], hoy=D(2026, 12, 20))
        self.assertEqual(feed.entradas_europeo(self.root)[0]["titulo"], "Parlamento Europeo, 8-12-2026: 1 votaciones finales")

    def test_seccion_del_semanal(self):
        self.correr(TRES)
        c = feed.contenido_semana(self.root, D(2026, 12, 14), feed.contexto(self.root))
        s = next(s for s in c["secciones"] if s["clave"] == "europeo")
        self.assertEqual((s["n"], len(s["partes"])), (1, 1))
        c2 = feed.contenido_semana(self.root, D(2026, 12, 21), feed.contexto(self.root))
        self.assertEqual(next(s for s in c2["secciones"] if s["clave"] == "europeo")["n"], 0)

    def test_contrato(self):
        es = [e for e in contrato.CONTRATO if e["script"] == "europeo"]
        self.assertEqual(len(es), 2)
        for s in E.CLAVES_RESUMEN:
            E.comprobar_clave(resumen(TRES), s)
        for s in E.CLAVES_VOTACIONES:
            E.comprobar_clave({"encontradas": 1, "votaciones": [vot("2026-11-12")]}, s)

    def test_buscador(self):
        self.correr(TRES)
        es = buscador.indice_europeo(self.root)
        self.assertEqual([e["u"] for e in es], ["europeo.html#partido-pp", "europeo.html#partido-psoe", "europeo.html#partido-vox"])
        self.assertEqual(buscador.indice_europeo(pathlib.Path(tempfile.mkdtemp())), [])
        self.assertIn("europeo.html", [p[1] for p in buscador.PAGINAS])


if __name__ == "__main__":
    unittest.main()
