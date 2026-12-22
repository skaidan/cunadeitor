import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import buscador  # noqa: F401  (el buscador solo lleva la página)
import contrato
import contratos as C
import feed

D = datetime.date
PERIODO = "de diciembre de 2025 a noviembre de 2026"


def reparto(n=2, base=100):
    return [{"nombre": f"Proc {i}", "adjudicaciones": base + i, "importe": 1_000_000 * (i + 1), "importe_texto": f"{i + 1} millones de euros"} for i in range(n)]


def respuesta(vista, periodo=PERIODO, adj=1000, importe=5_000_000_000, **kw):
    if vista == "doce_meses":
        r = {"periodo": periodo, "adjudicado": {"adjudicaciones": adj, "importe": importe, "importe_texto": f"{importe // 1_000_000} millones de euros"},
             "contratos_menores": {"contratos": 50, "importe": 2_000_000, "importe_texto": "2 millones de euros"}, "con_una_sola_oferta": "47,9 % de las adjudicaciones",
             "repartos": "Por procedimiento, sin menores.", "por_procedimiento": reparto(), "por_tipo_de_organo": reparto(), "por_tipo_de_contrato": reparto(),
             "fuente": {"nombre": "Plataforma de Contratación", "url": "https://example.org/c"}, "enlace": "https://comovaespana.es/contratos/", "como_citar": "Cita contratos."}
    elif vista == "mayores":
        r = {"periodo": periodo, "contratos": [{"importe": 9_000_000, "importe_texto": "9 millones de euros", "objeto": "Obra <b>", "organo": "Ministerio", "empresas": "UTE X",
                                                  "fecha_de_adjudicacion": "2026-08", "url": "https://example.org/p1"},
                                                 {"importe": 8_000_000, "importe_texto": "8 millones de euros", "objeto": "Servicio", "organo": "Ayto", "fecha_de_adjudicacion": "2026-08-03",
                                                  "url": "https://example.org/p2"}],
             "aviso": "Importes adjudicados sin IVA.", "fuente": {"nombre": "Plataforma", "url": "https://example.org/c"}}
    elif vista == "concesiones":
        r = {"concesiones": [{"fecha": "2026-11-25", "beneficiario": "Entidad A", "importe": 1_000_000, "importe_texto": "1 millón de euros", "convocatoria": "Convocatoria 1",
                              "administracion": "AGE", "organo": "Ministerio", "url": "https://example.org/bdns/1"}],
             "fuente": {"nombre": "BDNS", "url": "https://example.org/bdns"}, "aviso_legal": "https://example.org/aviso"}
    elif vista == "beneficiarios":
        r = {"ano": 2026, "beneficiarios": [{"beneficiario": "Entidad B", "importe": 5_000_000, "importe_texto": "5 millones de euros"}],
             "fuente": {"nombre": "BDNS", "url": "https://example.org/bdns"}, "aviso_legal": "https://example.org/aviso", "como_citar": "Cita BDNS."}
    else:
        r = {"subvenciones": {"convocatorias_por_ano": [{"ano": 2026, "total": 10, "estatales": 3, "autonomicas": 4, "locales": 3}]}}
    r.update(kw)
    return r


class Mcp:
    """vista -> respuesta; `rotas`: vistas que fallan; `kw`: cambios por vista; `quitar`: {vista: [claves]}."""

    def __init__(self, rotas=(), quitar=None, cambios=None, **comunes):
        self.rotas, self.quitar, self.cambios, self.comunes, self.llamadas = set(rotas), quitar or {}, cambios or {}, comunes, []

    def __call__(self, nombre, args=None):
        assert nombre == "contratos_y_subvenciones"
        vista = next(v for v, a in C.LLAMADAS.items() if a == args)
        self.llamadas.append(vista)
        if vista in self.rotas:
            raise RuntimeError("caído")
        r = respuesta(vista, **{k: v for k, v in self.comunes.items() if vista in ("doce_meses", "mayores") or k not in ("periodo", "adj", "importe")}) \
            if vista in ("doce_meses", "mayores") else respuesta(vista)
        r.update(self.cambios.get(vista, {}))
        for k in self.quitar.get(vista, ()):
            r.pop(k, None)
        return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, hoy=D(2026, 12, 22), **kw):
        mcp = Mcp(**kw)
        with mock.patch.object(C, "call_tool", mcp), mock.patch("builtins.print"):
            self.codigo = C.main(self.root, hoy)
        return mcp

    def fotos(self):
        d = self.root / "data" / "contratos"
        return sorted(p.stem for p in d.glob("*.json")) if d.exists() else []

    def foto(self, mes):
        return json.loads((self.root / "data" / "contratos" / f"{mes}.json").read_text(encoding="utf-8"))

    def pagina(self):
        return (self.root / "site" / "contratos.html").read_text(encoding="utf-8")

    def estado(self):
        p = self.root / "data" / "estado.json"
        return json.loads(p.read_text(encoding="utf-8"))["scripts"]["contratos"]["recogida"] if p.exists() else {}


class Periodo(unittest.TestCase):
    def test_ultimo_mes_del_periodo(self):
        self.assertEqual(C.mes_final(PERIODO), "2026-11")
        self.assertEqual(C.mes_final("de enero de 2026 a diciembre de 2026"), "2026-12")
        self.assertEqual(C.mes_final("de marzo de 2025 a febrero de 2026"), "2026-02")

    def test_mayusculas_setiembre_y_doce_meses(self):
        self.assertEqual(C.mes_final("De Diciembre de 2025 a Noviembre de 2026"), "2026-11")
        self.assertEqual(C.mes_final("de octubre de 2024 a setiembre de 2025"), "2025-09")
        self.assertEqual(C.mes_final("de septiembre de 2025 a Setiembre de 2026"), None)  # 12 de diferencia: 13 meses
        self.assertIsNone(C.mes_final("de noviembre de 2025 a noviembre de 2026"))
        self.assertIsNone(C.mes_final("de enero de 2026 a noviembre de 2026"))  # 11 meses
        self.assertEqual(C.mes_final("de febrero de 2025 a enero de 2026"), "2026-01")  # cambio de año

    def test_lo_que_no_encaja(self):
        for p in ("", None, "últimos doce meses", "de foo de 2025 a bar de 2026", "de diciembre de 2025 a noviembre de 2026 (provisional)"):
            self.assertIsNone(C.mes_final(p))

    def test_fecha_con_dia_o_solo_mes(self):
        self.assertEqual(C.fecha_es("2026-11-05"), "5-11-2026")
        self.assertEqual(C.fecha_es("2026-08"), "agosto de 2026")


class Recogida(Base):
    def test_primera_foto_y_base(self):
        mcp = self.correr()
        self.assertEqual(self.codigo, 0)
        self.assertEqual(sorted(mcp.llamadas), sorted(C.LLAMADAS))
        self.assertEqual(self.fotos(), ["2026-11"])
        f = self.foto("2026-11")
        self.assertEqual(f["guardado"], "2026-12-22")
        for v in C.LLAMADAS:
            self.assertIn(v, f)
        base = json.loads(self.root.joinpath(*C.RUTA_BASE).read_text(encoding="utf-8"))
        self.assertEqual(base["recogido"], "2026-12-22")
        self.assertEqual(self.estado()["n_fallos"], 0)

    def test_misma_ventana_sin_cambios_no_reescribe(self):
        self.correr()
        ruta = self.root / "data" / "contratos" / "2026-11.json"
        antes = ruta.read_bytes()
        with mock.patch.object(C, "guardar") as g:
            with mock.patch.object(C, "call_tool", Mcp()), mock.patch("builtins.print"):
                C.main(self.root, D(2026, 12, 23))
        for c in g.call_args_list:
            self.assertNotEqual(pathlib.Path(c.args[0]), ruta)
        self.assertEqual(ruta.read_bytes(), antes)

    def test_textos_de_ayuda_no_cuentan_como_cambio(self):
        self.correr()
        self.correr(D(2026, 12, 23), cambios={"doce_meses": {"como_seguir": "otra ayuda"}, "mayores": {"fuente": {"nombre": "Plataforma", "url": "https://example.org/c"}}})
        self.assertEqual(self.foto("2026-11")["guardado"], "2026-12-22")

    def test_misma_ventana_con_cambios_reescribe_y_conserva_el_dia(self):
        self.correr()
        self.correr(D(2026, 12, 23), adj=1500)
        f = self.foto("2026-11")
        self.assertEqual(f["doce_meses"]["adjudicado"]["adjudicaciones"], 1500)
        self.assertEqual(f["guardado"], "2026-12-22")
        self.assertEqual(self.fotos(), ["2026-11"])

    def test_ventana_nueva_crea_fichero_y_no_toca_el_anterior(self):
        self.correr()
        antes = (self.root / "data" / "contratos" / "2026-11.json").read_bytes()
        self.correr(D(2027, 1, 5), periodo="de enero de 2026 a diciembre de 2026", adj=1100)
        self.assertEqual(self.fotos(), ["2026-11", "2026-12"])
        self.assertEqual((self.root / "data" / "contratos" / "2026-11.json").read_bytes(), antes)
        self.assertEqual(self.foto("2026-12")["guardado"], "2027-01-05")

    def test_periodo_que_no_encaja_se_anota_y_no_guarda(self):
        self.correr(periodo="los últimos doce meses")
        self.assertEqual(self.fotos(), [])
        self.assertIn("periodo", list(self.estado()["fallos"].values())[0])
        self.assertEqual(self.codigo, 0)
        self.assertIn("Todavía no se han podido recoger", self.pagina())

    def test_vista_rota_usa_lo_guardado_y_se_anota(self):
        self.correr()
        self.correr(D(2026, 12, 23), rotas=["mayores"], adj=1500)
        f = self.foto("2026-11")
        self.assertEqual(f["doce_meses"]["adjudicado"]["adjudicaciones"], 1500)
        self.assertEqual(len(f["mayores"]["contratos"]), 2)
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("Obra &lt;b&gt;", self.pagina())

    def test_ventana_nueva_con_una_vista_rota_no_hereda_de_otra_ventana(self):
        self.correr()
        self.correr(D(2027, 1, 5), periodo="de enero de 2026 a diciembre de 2026", rotas=["concesiones"])
        self.assertNotIn("concesiones", self.foto("2026-12"))
        self.assertIn("concesiones", self.foto("2026-11"))
        self.assertIn("No se ha podido recoger hoy; se reintentará.", self.pagina())

    def test_vista_conservada_en_la_misma_ventana_muestra_su_dia(self):
        self.correr()
        self.correr(D(2026, 12, 23), rotas=["mayores"], adj=1500)
        self.assertEqual(self.foto("2026-11")["mayores"]["recogido"], "2026-12-22")
        self.assertIn("Recogido el 22-12-2026.", self.pagina())

    def test_cabecera_iva_solo_contratos(self):
        self.correr()
        self.assertIn("Los importes de contratos no llevan IVA.", self.pagina())

    def test_todo_roto_sin_datos_no_rompe(self):
        self.correr(rotas=list(C.LLAMADAS))
        self.assertEqual(self.codigo, 0)
        self.assertEqual(self.fotos(), [])
        self.assertEqual(self.estado()["n_fallos"], 5)

    def test_falta_una_clave_no_se_guarda(self):
        self.correr(quitar={"doce_meses": ["adjudicado"]})
        self.assertEqual(self.fotos(), [])
        self.assertIn("adjudicado", list(self.estado()["fallos"].values())[0])

    def test_lista_vacia_no_vale(self):
        with self.assertRaises(C.RespuestaInvalida):
            C.validar("concesiones", {**respuesta("concesiones"), "concesiones": []})

    def test_tipo_equivocado(self):
        with self.assertRaises(C.RespuestaInvalida):
            C.validar("beneficiarios", {**respuesta("beneficiarios"), "ano": "2026"})

    def test_empresas_es_opcional(self):
        r = respuesta("mayores")
        self.assertNotIn("empresas", r["contratos"][1])
        C.validar("mayores", r)


class Pagina(Base):
    def test_una_foto(self):
        self.correr()
        h = self.pagina()
        self.assertIn(f"Contratación en los últimos 12 meses ({PERIODO})", h)
        self.assertIn("Adjudicaciones: 1.000", h)
        self.assertIn("Por procedimiento, sin menores.", h)
        self.assertIn("Solo hay una foto", h)
        self.assertIn("Importes adjudicados sin IVA.", h)
        self.assertIn("Obra &lt;b&gt;", h)
        self.assertIn('href="https://example.org/p1"', h)
        self.assertIn("agosto de 2026", h)
        self.assertIn("3-8-2026", h)
        self.assertIn("Entidad A", h)
        self.assertIn("25-11-2026", h)
        self.assertIn("Mayores beneficiarios de 2026", h)
        self.assertIn("Convocatorias por año", h)
        self.assertIn('href="https://example.org/aviso"', h)
        self.assertIn("CC BY 4.0", h)
        self.assertIn("Cita contratos.", h)
        self.assertIn('href="metodologia.html#contratos"', h)
        self.assertIn('href="erratas.html"', h)
        self.assertEqual(h.count("<h1"), 1)

    def test_dos_fotos_con_diferencia(self):
        self.correr()
        self.correr(D(2027, 1, 5), periodo="de enero de 2026 a diciembre de 2026", adj=1100, importe=6_000_000_000)
        h = self.pagina()
        self.assertNotIn("Solo hay una foto", h)
        self.assertIn("+100", h)
        self.assertIn("+1.000 millones de euros", h)
        self.assertIn("— (base)", h)
        self.assertIn("de enero de 2026 a diciembre de 2026", h)
        self.assertIn(f"Contratación en los últimos 12 meses (de enero de 2026 a diciembre de 2026)", h)

    def test_diferencia_negativa(self):
        self.correr()
        self.correr(D(2027, 1, 5), periodo="de enero de 2026 a diciembre de 2026", adj=900)
        self.assertIn("−100", self.pagina())

    def test_sin_valorar(self):
        self.correr()
        self.assertIn("no se valora ni se señala a nadie", self.pagina())


class Contrato(unittest.TestCase):
    def test_las_claves_del_contrato_son_las_de_validar(self):
        es = [e for e in contrato.CONTRATO if e["script"] == "contratos"]
        self.assertEqual([e["args"] for e in es], list(C.LLAMADAS.values()))
        for v, specs in C.CLAVES.items():
            r = respuesta(v)
            C.validar(v, r)  # lo que cumple las claves, valida
            for s in specs:
                C.comprobar_clave(r, s)


class Feed(Base):
    def test_una_entrada_por_ventana(self):
        self.correr(D(2026, 12, 1))
        self.correr(D(2026, 12, 2), adj=1200)  # misma ventana: sin entrada nueva
        self.correr(D(2027, 1, 5), periodo="de enero de 2026 a diciembre de 2026", adj=1300)
        es = feed.entradas_contratos(self.root)
        self.assertEqual([e["fecha"] for e in es], ["2026-12-01", "2027-01-05"])
        self.assertIn("Contratación pública, de diciembre de 2025 a noviembre de 2026: 1.200 adjudicaciones por 5000 millones de euros", es[0]["titulo"])

    def test_seccion_del_semanal(self):
        self.correr(D(2026, 12, 1))
        c = feed.contenido_semana(self.root, D(2026, 11, 30), feed.contexto(self.root))
        s = next(s for s in c["secciones"] if s["clave"] == "contratos")
        self.assertEqual((s["n"], len(s["partes"])), (1, 1))
        c2 = feed.contenido_semana(self.root, D(2026, 12, 7), feed.contexto(self.root))
        self.assertEqual(next(s for s in c2["secciones"] if s["clave"] == "contratos")["n"], 0)

    def test_buscador_tiene_la_pagina(self):
        self.assertIn("contratos.html", [p[1] for p in buscador.PAGINAS])


if __name__ == "__main__":
    unittest.main()
