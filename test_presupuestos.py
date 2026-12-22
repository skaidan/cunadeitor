import copy
import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import buscador
import feed
import presupuestos as P

D = datetime.date


def partida(codigo, nombre, importe, pct=10.0, politicas=None):
    x = {"codigo": codigo, "nombre": nombre, "importe": importe, "importe_texto": f"{importe // 1_000_000:,} millones de euros".replace(",", "."), "parte_del_total_pct": pct}
    if politicas is not None:
        x["politicas"] = politicas
    return x


def respuesta(ministerios=False, ano=2026, situacion="Prorrogado: sigue en vigor el de 2023", ss=False, sin_ss=277_000_000_000, importe=100_000_000_000, **kw):
    r = {"ano": ano, "situacion": situacion, "total": sin_ss if not ss else sin_ss + 200_000_000_000, "total_texto": "T", "que_incluye": "Qué incluye <b>", "incluye_la_seguridad_social": ss,
         "total_sin_seguridad_social": sin_ss, "total_sin_seguridad_social_texto": f"{sin_ss // 1_000_000:,} millones de euros".replace(",", "."), "como_seguir": "ayuda",
         "otros_anos": [{"ano": 2023, "situacion": "aprobado", "total_texto": "X", "incluye_la_seguridad_social": True, "total_sin_seguridad_social_texto": "282.253 millones de euros"}],
         "aviso_al_comparar_anos": "Los aprobados incluyen la Seguridad Social y los prorrogados no.", "fuente": {"nombre": "Hacienda", "url": "https://example.org/h"},
         "enlace": "https://comovaespana.es/presupuestos/2026/", "como_citar": "Cita.", **kw}
    if ministerios:
        r["por_ministerios_y_secciones"] = [partida("38", "Financiación territorial", importe // 2), partida("13", "Justicia", 2_000_000_000)]
    else:
        r["por_politicas_de_gasto"] = [partida("9", "Actuaciones generales", importe, 45.5, [partida("95", "Deuda pública", 31_000_000_000, 11.3)]), partida("2", "Pensiones", 5_000_000_000)]
    return r


class Mcp:
    def __init__(self, **kw):
        self.kw, self.llamadas = kw, []

    def __call__(self, nombre, args=None):
        self.llamadas.append(args)
        if isinstance(self.kw.get("error"), Exception):
            raise self.kw["error"]
        kw = {k: v for k, v in self.kw.items() if k != "quitar"}
        r = respuesta(ministerios=bool(args and args.get("ver") == "ministerios"), **kw)
        for k in self.kw.get("quitar", ()):
            r.pop(k, None)
        return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, hoy=D(2026, 12, 22), **kw):
        mcp = Mcp(**kw)
        with mock.patch.object(P, "call_tool", mcp), mock.patch("builtins.print"):
            self.codigo = P.main(self.root, hoy)
        return mcp

    def dias(self):
        d = self.root / "data" / "presupuestos"
        return sorted(p.stem for p in d.glob("*.json")) if d.exists() else []

    def pagina(self):
        return (self.root / "site" / "presupuestos.html").read_text(encoding="utf-8")

    def base(self):
        return json.loads(self.root.joinpath(*P.RUTA_BASE).read_text(encoding="utf-8"))

    def estado(self):
        p = self.root / "data" / "estado.json"
        return json.loads(p.read_text(encoding="utf-8"))["scripts"]["presupuestos"]["recogida"] if p.exists() else {}


class Recogida(Base):
    def test_el_primer_dia_fija_la_base_y_la_copia(self):
        mcp = self.correr()
        self.assertEqual(self.codigo, 0)
        self.assertEqual(mcp.llamadas, [{}, {"ver": "ministerios"}])
        b = self.base()
        self.assertEqual((b["recogido"], b["ano"]), ("2026-12-22", 2026))
        self.assertIn("por_politicas_de_gasto", b)
        self.assertIn("por_ministerios_y_secciones", b)
        self.assertEqual(self.dias(), ["2026-12-22"])

    def test_el_segundo_dia_sin_cambios_no_guarda(self):
        self.correr()
        self.correr(D(2026, 12, 23))
        self.assertEqual(self.dias(), ["2026-12-22"])
        self.assertEqual(self.base()["recogido"], "2026-12-22")

    def test_cambios_de_enlaces_o_textos_no_guardan(self):
        self.correr()
        self.correr(D(2026, 12, 23), enlace="https://otro.example/", como_citar="Otra cita", aviso_al_comparar_anos="Otro aviso")
        self.assertEqual(self.dias(), ["2026-12-22"])

    def test_cambio_de_importe_guarda_sin_entrada_de_feed(self):
        self.correr()
        self.correr(D(2026, 12, 23), importe=101_000_000_000)
        self.assertEqual(self.dias(), ["2026-12-22", "2026-12-23"])
        self.assertEqual(feed.entradas_presupuestos(self.root), [])
        self.assertEqual(self.base()["por_politicas_de_gasto"][0]["importe"], 100_000_000_000)  # la base no cambia

    def test_cambio_de_ejercicio_o_situacion_guarda_con_entrada_de_feed(self):
        self.correr()
        self.correr(D(2027, 1, 2), ano=2027, situacion="Prorrogado: sigue en vigor el de 2023")
        self.correr(D(2027, 3, 1), ano=2027, situacion="Aprobado", ss=True)
        es = feed.entradas_presupuestos(self.root)
        self.assertEqual([(e["fecha"], e["titulo"]) for e in es], [("2027-01-02", "Presupuestos: Prorrogado: sigue en vigor el de 2023"), ("2027-03-01", "Presupuestos: Aprobado")])
        self.assertIn("presupuestos.html", es[0]["enlace"])
        self.assertEqual(len({e["id"] for e in es}), 2)

    def test_claves_que_faltan_no_se_guardan(self):
        for quitar in ("situacion", "por_politicas_de_gasto", "total_sin_seguridad_social", "otros_anos", "fuente", "incluye_la_seguridad_social"):
            self.setUp()
            self.correr(quitar=(quitar,))
            self.assertEqual(self.dias(), [], quitar)
            self.assertFalse(self.root.joinpath(*P.RUTA_BASE).exists(), quitar)
            self.assertEqual(self.estado()["n_fallos"], 1, quitar)
            self.assertEqual(self.codigo, 0)

    def test_politicas_y_ministerios_de_distinto_ejercicio_no_se_guardan(self):
        def raro(nombre, args=None):
            return respuesta(ministerios=bool(args), ano=2027 if args else 2026)
        with mock.patch.object(P, "call_tool", raro), mock.patch("builtins.print"):
            self.assertEqual(P.main(self.root, D(2026, 12, 22)), 0)
        self.assertEqual(self.dias(), [])
        self.assertEqual(self.estado()["n_fallos"], 1)

    def test_fallo_anotado_y_exit_0_y_la_pagina_usa_la_ultima_copia(self):
        self.correr()
        self.correr(D(2026, 12, 23), error=RuntimeError("presupuestos_del_estado: HTTP Error 502"))
        self.assertEqual(self.codigo, 0)
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("Ejercicio 2026", self.pagina())
        self.assertEqual(self.dias(), ["2026-12-22"])


class Pagina(Base):
    def test_sin_cambios_una_columna_y_frase(self):
        self.correr()
        h = self.pagina()
        self.assertEqual(h.count("<h1"), 1)
        self.assertIn("Sin cambios desde el 22-12-2026.", h)
        self.assertNotIn("Diferencia (millones de euros)", h)
        self.assertIn("Ahora (ejercicio 2026)", h)
        self.assertIn("la base es el primer día que se recogieron (22-12-2026)", h)
        self.assertIn("Prorrogado: sigue en vigor el de 2023", h)
        self.assertIn("Total sin la Seguridad Social: 277.000 millones de euros.", h)
        self.assertIn("Qué incluye &lt;b&gt;", h)
        self.assertIn('id="politica-95"', h)
        self.assertIn("Los aprobados incluyen la Seguridad Social y los prorrogados no.", h)
        self.assertIn('href="https://example.org/h"', h)
        self.assertIn("CC BY 4.0", h)
        self.assertIn('href="metodologia.html#presupuestos"', h)
        self.assertIn('href="erratas.html"', h)
        self.assertIn("<td>282.253 millones de euros</td>", h)

    def test_con_cambio_compara_base_y_ahora_con_diferencia(self):
        self.correr()
        self.correr(D(2026, 12, 23), importe=110_000_000_000)
        h = self.pagina()
        self.assertIn("Base (22-12-2026, ejercicio 2026)", h)
        self.assertIn("Diferencia (millones de euros)", h)
        self.assertIn("+10.000", h)
        self.assertIn("+10,0 %", h)
        self.assertNotIn("Sin cambios desde", h.split('id="ministerios"')[0].split('id="politicas"')[1])

    def test_con_distinta_seguridad_social_no_se_compara(self):
        self.correr()
        self.correr(D(2027, 3, 1), ano=2027, situacion="Aprobado", ss=True, importe=450_000_000_000)
        h = self.pagina()
        self.assertNotIn("Diferencia (millones de euros)", h)
        self.assertIn("No se comparan con la base", h)
        self.assertIn("los aprobados la incluyen y los prorrogados no", h)
        self.assertIn("Ahora (ejercicio 2027)", h)
        self.assertNotIn("Base (", h)
        self.assertIn("Total con la Seguridad Social", h)

    def test_sin_base_y_sin_datos(self):
        self.correr(error=RuntimeError("caído"))
        self.assertIn("Todavía no se han podido recoger los Presupuestos", self.pagina())
        # copia sin base: solo «ahora» con la frase
        self.setUp()
        self.correr()
        self.root.joinpath(*P.RUTA_BASE).unlink()
        self.correr(D(2026, 12, 23), error=RuntimeError("caído"))
        h = self.pagina()
        self.assertIn("Todavía no hay una base con la que comparar", h)

    def test_fila_nueva_sin_base_sale_con_guion(self):
        self.correr()
        d = self.base()
        d["por_politicas_de_gasto"] = d["por_politicas_de_gasto"][:1]
        d["por_politicas_de_gasto"][0]["politicas"] = []
        self.root.joinpath(*P.RUTA_BASE).write_text(json.dumps(d), encoding="utf-8")
        self.correr(D(2026, 12, 23), importe=110_000_000_000)
        h = self.pagina()
        self.assertIn("<td>—</td><td>5.000 millones", h)


class Diferencia(unittest.TestCase):
    def test_base_cero_da_millones_pero_no_porcentaje(self):
        self.assertEqual(P.diferencia(partida("1", "x", 0), partida("1", "x", 5_000_000_000)), ("+5.000", "—"))

    def test_cambio_pequeno_lleva_decimales(self):
        self.assertEqual(P.diferencia(partida("1", "x", 100_000_000), partida("1", "x", 100_500_000))[0], "+0,50")  # menos de 1 millón: 2 decimales
        self.assertEqual(P.diferencia(partida("1", "x", 100_000_000), partida("1", "x", 103_400_000))[0], "+3,4")  # menos de 10: 1 decimal
        self.assertEqual(P.diferencia(partida("1", "x", 100_000_000), partida("1", "x", 87_000_000))[0], "−13")
        self.assertEqual(P.diferencia(partida("1", "x", 100_000_000), partida("1", "x", 100_000_000)), ("0", "0,0 %"))

    def test_fila_que_falta(self):
        self.assertEqual(P.diferencia(None, partida("1", "x", 5)), ("—", "—"))
        self.assertEqual(P.diferencia(partida("1", "x", 5), None), ("—", "—"))


class Varios(Base):
    def test_base_borrada_se_reconstruye_con_la_copia_mas_antigua(self):
        self.correr()
        self.correr(D(2026, 12, 23), importe=110_000_000_000)
        self.root.joinpath(*P.RUTA_BASE).unlink()
        self.correr(D(2026, 12, 24), importe=110_000_000_000)
        b = self.base()
        self.assertEqual(b["recogido"], "2026-12-22")  # no la de hoy
        self.assertEqual(b["por_politicas_de_gasto"][0]["importe"], 100_000_000_000)

    def test_ministerios_con_hijos_tienen_ancla_propia(self):
        lista = [partida("9", "Padre", 5, politicas=[partida("1", "Hijo", 2)]), partida("1", "Otro ministerio", 3)]
        ids = [a for a, _, _ in P.aplanar(lista, "ministerio", None)]
        self.assertEqual(ids, ["ministerio-9", "ministerio-9-1", "ministerio-1"])
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual([a for a, _, _ in P.aplanar(lista, "area", "politica")], ["area-9", "politica-1", "area-1"])

    def test_area_sin_politicas_es_valida_y_el_contrato_la_da_por_buena(self):
        import contrato
        for lista, ministerios in ((P.LISTA_POLITICAS, False), (P.LISTA_MINISTERIOS, True)):
            r = respuesta(ministerios=ministerios)
            for x in r[lista]:
                x.pop("politicas", None)  # ningún elemento con subdivisiones
            P.validar(r, lista)
            contrato.comprobar_rutas(r, P.claves(lista))
        r = respuesta()
        r["por_politicas_de_gasto"][0]["politicas"][0]["importe"] = "mucho"  # pero si las trae, deben tener el tipo
        with self.assertRaises(contrato.Roto):
            contrato.comprobar_rutas(r, P.claves(P.LISTA_POLITICAS))

    def test_el_contrato_comprueba_las_claves_que_exige_validar(self):
        self.assertEqual(P.claves(P.LISTA_MINISTERIOS)[:2], ("ano:int", "situacion:str"))
        for lista in (P.LISTA_POLITICAS, P.LISTA_MINISTERIOS):
            c = P.claves(lista)
            for k in (*(f"{x}:str" for x in P.CAMPOS_TEXTO), "fuente.nombre:str", "fuente.url:str", "otros_anos:list", f"{lista}[].codigo:str"):
                self.assertIn(k, c)
            r = respuesta(ministerios=lista == P.LISTA_MINISTERIOS)
            P.validar(r, lista)  # lo que cumple las claves, valida
        import contrato
        self.assertEqual([e["args"] for e in contrato.CONTRATO if e["script"] == "presupuestos"], [{}, {"ver": "ministerios"}])


class Textos(Base):
    def test_aviso_sin_comillas_de_campo_y_ejercicio_con_punto(self):
        self.correr(aviso_al_comparar_anos="Se compara `total_sin_seguridad_social`, nunca `total`. Otro `campo` más.")
        h = self.pagina()
        self.assertIn("Se compara el total sin la Seguridad Social, nunca el total. Otro campo más.", h)
        self.assertNotIn("`", h)
        self.assertIn("Ejercicio 2026. Prorrogado", h)
        self.assertNotIn("Ejercicio 2026: Prorrogado", h)

    def test_otros_ejercicios_incluye_el_actual_ordenado(self):
        self.correr()
        h = self.pagina()
        i = h.index('id="otros"')
        t = h[i:]
        self.assertIn("<td>2026 (este ejercicio)</td>", t)
        self.assertLess(t.index("<td>2023</td>"), t.index("2026 (este ejercicio)"))
        self.assertEqual(t.count("este ejercicio"), 1)


class SemanalYBuscador(Base):
    def test_seccion_del_semanal(self):
        self.correr(D(2026, 12, 1))
        self.correr(D(2026, 12, 2), ano=2027, situacion="Aprobado", ss=True)
        c = feed.contenido_semana(self.root, D(2026, 11, 30), feed.contexto(self.root))
        s = next(s for s in c["secciones"] if s["clave"] == "presupuestos")
        self.assertEqual((s["n"], len(s["partes"])), (1, 1))
        c2 = feed.contenido_semana(self.root, D(2026, 12, 7), feed.contexto(self.root))
        self.assertEqual(next(s for s in c2["secciones"] if s["clave"] == "presupuestos")["n"], 0)

    def test_buscador_una_entrada_por_politica(self):
        self.correr()
        es = buscador.indice_presupuestos(self.root)
        self.assertEqual([e["u"] for e in es], ["presupuestos.html#area-9", "presupuestos.html#politica-95", "presupuestos.html#area-2"])
        self.assertEqual(buscador.indice_presupuestos(pathlib.Path(tempfile.mkdtemp())), [])


if __name__ == "__main__":
    unittest.main()
