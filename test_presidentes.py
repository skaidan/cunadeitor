import copy
import datetime
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import buscador
import contrato
import feed
import presidentes as P

D = datetime.date
AVISO = "Contexto muy distinto en cada mandato: no sirven para decidir quién gobernó mejor."
GENTE = [("Adolfo Suárez", "UCD", "1977 – 1981", ""), ("Felipe González", "PSOE", "1982 – 1996", "Entrada en Europa"), ("Pedro Sánchez", "PSOE", "2018 – hoy", "Pandemia")]
APELLIDOS = ["Suárez", "González", "Sánchez"]


def resumen(gente=GENTE, ids=("tasa-paro", "ipc-general"), cifra="10,2 %"):
    return {"aviso_de_contexto": AVISO, "presidentes": [{"presidente": n, "partido": p, "mandato": m, "anos_en_el_cargo": "3,7", "lo_que_le_toco": t} for n, p, m, t in gente],
            "tabla_de_mandatos": [{"dato": f"Dato {i}", "indicador": i, **{n.split()[-1]: f"1 → {cifra}" for n, *_ in gente}, "mejor_si": "baja"} for i in ids],
            "como_leer_la_tabla": "En «A → B»...", "reglas": "Mismas reglas para todos.", "metodo": "https://example.org/metodo", "enlace": "https://example.org/comparar", "como_citar": f"Cita. {AVISO}"}


def detalle(i, gente=GENTE, cambio="−6,0 puntos", ruptura=None, **kw):
    mandatos = []
    for n, p, m, t in gente:
        if i == "ipc-general":
            mandatos.append({"presidente": n, "partido": p, "mandato": m, "anos_en_el_cargo": "3,7", "lo_que_le_toco": t, "periodos_nacionales": {"media": {"desde": "1977-Q2", "hasta": "1981-Q1"}},
                             "media": "3,7 %", "recorrido": "Entre 2 % y 5 %", "detalle": "Mínimo en T2"})
        else:
            mandatos.append({"presidente": n, "partido": p, "mandato": m, "anos_en_el_cargo": "3,7", "lo_que_le_toco": t, "al_empezar": "16,2 %", "al_acabar": "10,2 %", "cambio": cambio,
                             "periodos_nacionales": {"al_empezar": {"desde": "2017-Q3", "hasta": "2018-Q2"}, "al_acabar": {"desde": "2025-Q4", "hasta": "2026-Q3"}}})
    r = {"aviso_de_contexto": AVISO, "indicador": {"id": i, "nombre": f"Nombre {i}", "unidad": "%", "area": "Empleo", "mejor_si": "baja"}, "como_se_compara": "Medias de 12 meses.", "mandatos": mandatos, "sin_serie": [],
         "mejor_si": "baja", "reglas": "R", "metodo": "https://example.org/metodo", "fuente": {"nombre": "INE", "url": "https://example.org/ine"}, "como_citar": "C"}
    if ruptura:
        r["ruptura_de_serie"] = ruptura
    r.update(kw)
    return r


class Mcp:
    def __init__(self, gente=GENTE, rotas=(), cifra="10,2 %", cambio="−6,0 puntos", ruptura=None, quitar=(), ids=("tasa-paro", "ipc-general")):
        self.gente, self.rotas, self.cifra, self.cambio, self.ruptura, self.quitar, self.ids = gente, set(rotas), cifra, cambio, ruptura, quitar, ids

    def __call__(self, nombre, args=None):
        assert nombre == "comparar_presidentes"
        i = (args or {}).get("indicador")
        if i in self.rotas:
            raise RuntimeError("caído")
        r = detalle(i, self.gente, self.cambio, self.ruptura) if i else resumen(self.gente, self.ids, self.cifra)
        for k in self.quitar:
            r.pop(k, None)
        return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)

    def correr(self, hoy=D(2026, 12, 22), **kw):
        with mock.patch.object(P, "call_tool", Mcp(**kw)), mock.patch("builtins.print"):
            self.codigo = P.main(self.root, hoy)

    def dias(self):
        d = self.root / "data" / "presidentes"
        return sorted(p.stem for p in d.glob("*.json")) if d.exists() else []

    def copia(self, dia):
        return json.loads((self.root / "data" / "presidentes" / f"{dia}.json").read_text(encoding="utf-8"))

    def pagina(self):
        return (self.root / "site" / "presidentes.html").read_text(encoding="utf-8")

    def estado(self):
        p = self.root / "data" / "estado.json"
        return json.loads(p.read_text(encoding="utf-8"))["scripts"]["presidentes"]["recogida"] if p.exists() else {}


class Recogida(Base):
    def test_primera_copia(self):
        self.correr()
        self.assertEqual((self.codigo, self.dias()), (0, ["2026-12-22"]))
        c = self.copia("2026-12-22")
        self.assertEqual(sorted(c["indicadores"]), ["ipc-general", "tasa-paro"])
        self.assertNotIn("mejor_si", json.dumps(c))
        self.assertEqual(c["columnas"], APELLIDOS)
        self.assertEqual(sorted(c["indicadores"]["tasa-paro"]["indicador"]), ["area", "id", "nombre", "unidad"])
        self.assertEqual(list(c["tabla"][0]), ["dato", "indicador", *APELLIDOS])
        self.assertEqual(self.estado()["n_fallos"], 0)

    def test_sin_cambios_no_guarda(self):
        self.correr()
        self.correr(D(2026, 12, 23))
        self.assertEqual(self.dias(), ["2026-12-22"])

    def test_cambio_de_cifra_guarda_sin_entrada_de_feed(self):
        self.correr()
        self.correr(D(2026, 12, 23), cifra="9,9 %", cambio="−6,3 puntos")
        self.assertEqual(self.dias(), ["2026-12-22", "2026-12-23"])
        self.assertEqual(feed.entradas_presidentes(self.root), [])

    def test_presidente_nuevo_da_entrada_de_feed(self):
        self.correr()
        self.correr(D(2027, 1, 5), gente=GENTE[:2] + [("Pedro Sánchez", "PSOE", "2018 – 2027", "Pandemia"), ("Otra Persona", "PP", "2027 – hoy", "")])
        es = feed.entradas_presidentes(self.root)
        self.assertEqual([e["fecha"] for e in es], ["2027-01-05"])
        self.assertIn("Otra Persona", es[0]["titulo"])
        self.assertIn("Otra Persona", es[0]["html"])

    def test_cambia_un_mandato(self):
        self.correr()
        self.correr(D(2027, 1, 5), gente=GENTE[:2] + [("Pedro Sánchez", "PSOE", "2018 – 2027", "Pandemia")])
        self.assertEqual(len(feed.entradas_presidentes(self.root)), 1)

    def test_detalle_que_falla_usa_el_guardado(self):
        self.correr()
        self.correr(D(2026, 12, 23), rotas=["tasa-paro"], cifra="9,9 %")
        c = self.copia("2026-12-23")
        self.assertEqual(c["indicadores"]["tasa-paro"]["recogido"], "2026-12-22")
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("Recogido el 22-12-2026.", self.pagina())

    def test_detalle_que_falla_sin_guardado_lo_dice(self):
        self.correr(rotas=["tasa-paro"])
        self.assertNotIn("tasa-paro", self.copia("2026-12-22")["indicadores"])
        self.assertIn("No se ha podido recoger hoy; se reintentará.", self.pagina())

    def test_tabla_rota_no_guarda_y_usa_la_ultima(self):
        self.correr()
        with mock.patch.object(P, "call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"):
            self.assertEqual(P.main(self.root, D(2026, 12, 23)), 0)
        self.assertEqual(self.dias(), ["2026-12-22"])
        self.assertEqual(self.estado()["n_fallos"], 1)
        self.assertIn("Presidentes", self.pagina())

    def test_ids_salen_de_la_respuesta(self):
        self.correr(ids=("deuda-pib",))
        self.assertEqual(list(self.copia("2026-12-22")["indicadores"]), ["deuda-pib"])

    def test_claves_que_faltan(self):
        for q in (["presidentes"], ["reglas"], ["aviso_de_contexto"]):
            with self.subTest(q):
                with self.assertRaises(P.RespuestaInvalida):
                    P.validar_resumen({k: v for k, v in resumen().items() if k not in q})
        for q in (["mandatos"], ["indicador"], ["como_se_compara"]):
            with self.subTest(q):
                with self.assertRaises(P.RespuestaInvalida):
                    P.validar_detalle({k: v for k, v in detalle("tasa-paro").items() if k not in q})

    def test_columna_con_tilde_distinta_sigue_saliendo(self):
        r = resumen()
        for fila in r["tabla_de_mandatos"]:
            fila.update({"Suárez": fila["Suárez"], "Gonzalez": fila.pop("González"), "Sánchez": fila.pop("Sánchez")})
        self.assertEqual(P.validar_resumen(r)["columnas"], ["Suárez", "Gonzalez", "Sánchez"])

    def test_columna_de_menos_o_de_mas_rechaza(self):
        for cambio in ("menos", "mas"):
            r = resumen()
            for fila in r["tabla_de_mandatos"]:
                fila.pop("Sánchez") if cambio == "menos" else fila.update({"Otro": "1"})
            with self.subTest(cambio), self.assertRaises(P.RespuestaInvalida):
                P.validar_resumen(r)

    def test_filas_con_columnas_distintas_rechaza(self):
        r = resumen()
        r["tabla_de_mandatos"][1].pop("González")
        r["tabla_de_mandatos"][1]["Otro"] = "1"
        with self.assertRaises(P.RespuestaInvalida):
            P.validar_resumen(r)

    def test_mejor_si_en_la_fila_se_quita_sin_rechazar(self):
        v = P.validar_resumen(resumen())
        self.assertEqual(v["columnas"], APELLIDOS)
        self.assertTrue(all("mejor_si" not in f for f in v["tabla"]))

    def test_ruptura_con_clave_extra_no_se_guarda(self):
        r = detalle("tasa-paro", ruptura={"desde": "2001", "explicacion": "E", "aviso": "A", "mejor_si": "baja", "otra": "x"})
        self.assertEqual(P.validar_detalle(r)["ruptura_de_serie"], {"desde": "2001", "explicacion": "E", "aviso": "A"})

    def test_mandato_sin_cifras(self):
        d = detalle("tasa-paro")
        del d["mandatos"][0]["al_empezar"]
        with self.assertRaises(P.RespuestaInvalida):
            P.validar_detalle(d)

    def test_falta_en_la_recogida_se_anota(self):
        self.correr(quitar=["presidentes"])
        self.assertEqual(self.dias(), [])
        self.assertEqual(self.estado()["n_fallos"], 1)


class Pagina(Base):
    def test_ruptura_de_serie_destacada(self):
        self.correr(ruptura={"desde": "Primer trimestre de 2001", "explicacion": "Cambia la definición.", "aviso": "No se comparan sin más."})
        h = self.pagina()
        self.assertIn('<div class="aviso"><p><strong>Ruptura de serie desde Primer trimestre de 2001.</strong> Cambia la definición. No se comparan sin más.', h)

    def test_lo_que_le_toco_vacio(self):
        self.correr()
        h = self.pagina()
        self.assertIn("<td>UCD</td><td>1977 – 1981</td><td>3,7</td><td>—</td>", h)
        self.assertIn("Contexto, según la fuente", h)
        self.assertNotIn("Lo que le tocó", h)

    def test_aviso_y_reglas_literales_y_anclas(self):
        self.correr()
        h = self.pagina()
        self.assertIn(f'<div class="aviso"><p>{AVISO}</p></div><p>Mismas reglas para todos.</p>', h)
        self.assertIn('<h3 id="tasa-paro">', h)
        self.assertIn('href="https://example.org/metodo"', h)
        self.assertIn("CC BY 4.0", h)
        self.assertIn('href="metodologia.html#presidentes"', h)
        self.assertIn('href="erratas.html"', h)
        self.assertEqual(h.count("<h1"), 1)

    def test_enlace_al_indicador_si_esta_en_la_linea_base(self):
        base = self.root / "data" / "legislatura"
        base.mkdir(parents=True)
        (base / "linea-base.json").write_text(json.dumps({"tasa-paro": {"nombre": "Paro", "seccion": "Empleo"}}), encoding="utf-8")
        self.correr()
        h = self.pagina()
        self.assertIn('href="legislatura/empleo.html#tasa-paro"', h)
        self.assertNotIn("legislatura/empleo.html#ipc-general", h)

    def test_neutral_y_cronologica(self):
        self.correr()
        h = self.pagina()
        sin_literal = h.replace(AVISO, "")
        self.assertNotRegex(sin_literal.lower(), r"\b(mejor|peor)\b")
        self.assertNotIn("mejor_si", h)
        self.assertNotRegex(h, r'class="(?!aviso|tabla)[^"]*(sube|baja|bueno|malo|verde|rojo|good|bad)')
        orden = [h.index(f"<td>{n}</td>") for n, *_ in GENTE]
        self.assertEqual(orden, sorted(orden))
        t = h.index('id="mandatos"')
        cab = re.findall(r'<th scope="col">([^<]+)</th>', h[t:])[:4]
        self.assertEqual(cab, ["Dato"] + APELLIDOS)

    def test_mandato_con_media_y_extremos_muestra_las_dos(self):
        self.correr()
        d = detalle("tasa-paro")
        d["mandatos"][0].update({"media": "7,0 %", "recorrido": "Entre 4 % y 9 %"})
        with mock.patch.object(P, "call_tool", lambda n, a=None: d if a else resumen()), mock.patch("builtins.print"):
            P.main(self.root, D(2026, 12, 24))
        h = self.pagina()
        self.assertIn("7,0 %", h)
        self.assertIn("Entre 4 % y 9 %", h)
        self.assertIn("16,2 % (2017-Q3 a 2018-Q2)", h)
        seccion = h[h.index('<h3 id="tasa-paro">'):h.index('<h3 id="ipc-general">')]
        self.assertEqual(seccion.count("<td>Adolfo Suárez</td>"), 2)  # una fila en extremos y otra en media

    def test_media_y_extremos(self):
        self.correr()
        h = self.pagina()
        self.assertIn("Media del mandato", h)
        self.assertIn("Entre 2 % y 5 %", h)
        self.assertIn("Al empezar", h)
        self.assertIn("16,2 % (2017-Q3 a 2018-Q2)", h)

    def test_sin_datos(self):
        with mock.patch.object(P, "call_tool", side_effect=RuntimeError("x")), mock.patch("builtins.print"):
            P.main(self.root, D(2026, 12, 22))
        self.assertIn("Todavía no se han podido recoger", self.pagina())


class Contrato(Base):
    def test_claves_de_contrato_y_validar(self):
        es = [e for e in contrato.CONTRATO if e["script"] == "presidentes"]
        self.assertEqual([e["args"] for e in es], [{}, {"indicador": "tasa-paro"}])
        for s in P.CLAVES:
            P.comprobar_clave(resumen(), s)
        for s in P.CLAVES_DETALLE:
            P.comprobar_clave(detalle("tasa-paro"), s)

    def test_buscador(self):
        self.correr()
        es = buscador.indice_presidentes(self.root)
        self.assertEqual([e["u"] for e in es], ["presidentes.html#tasa-paro", "presidentes.html#ipc-general"])
        self.assertEqual(buscador.indice_presidentes(pathlib.Path(tempfile.mkdtemp())), [])
        self.assertIn("presidentes.html", [p[1] for p in buscador.PAGINAS])


if __name__ == "__main__":
    unittest.main()
