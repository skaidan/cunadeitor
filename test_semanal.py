import datetime
import json
import pathlib
import tempfile
import unittest

import feed as F
import semanal as S

BASE = {"id": "x", "nombre": "Paro <alto>", "seccion": "Empleo", "mejor_si": "baja", "decimales": 1, "periodo": "2026-Q2", "valor": 10.0}
REC = {"texto": "Es el dato más alto desde 2007.", "corto": "Máximo desde 2007", "aviso": "Sin causas."}
D = datetime.date


def dato(periodo, valor, **extra):
    return {"periodo": periodo, "valor": valor, "texto": f"{valor} % & más", "serie": [[periodo, valor]], **extra}


def escribir(root, ruta, datos):
    p = root / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos), encoding="utf-8")


class Semanal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        escribir(self.root, "data/legislatura/linea-base.json", {"x": BASE, "y": {**BASE, "id": "y", "nombre": "Otro"}})

    def copias(self, **dias):
        for dia, d in dias.items():
            escribir(self.root, f"data/{dia.replace('_', '-')}/indicadores.json", d)

    def contenido(self, lunes):
        return {s["clave"]: s for s in F.contenido_semana(self.root, lunes)["secciones"]}

    def test_semanas_excluye_la_en_curso_e_incluye_con_hoy_lunes(self):
        self.copias(**{"2026_12_10": {}, "2026_12_13": {}})
        self.assertEqual(F.semanas(self.root, D(2026, 12, 13)), [])
        self.assertEqual(F.semanas(self.root, D(2026, 12, 14)), [D(2026, 12, 7)])  # hoy = lunes: la semana ya acabó
        self.assertEqual(F.semanas(self.root, D(2026, 12, 20)), [D(2026, 12, 7)])
        self.assertEqual(F.semanas(self.root, D(2026, 12, 21)), [D(2026, 12, 7)])

    def test_cruce_de_anio_iso(self):
        self.copias(**{"2027_01_02": {}})
        (l,) = F.semanas(self.root, D(2027, 1, 20))
        self.assertEqual((l, F.clave_semana(l)), (D(2026, 12, 28), "2026-W53"))
        self.assertEqual(F.rango_semana(l), "del 28 de diciembre de 2026 al 3 de enero de 2027")
        self.assertEqual(F.rango_semana(D(2026, 11, 30)), "del 30 de noviembre al 6 de diciembre de 2026")
        self.assertEqual(F.rango_semana(D(2026, 12, 7)), "del 7 al 13 de diciembre de 2026")

    def test_cambio_neto_dos_cambios_son_uno_y_ida_y_vuelta_ninguno(self):
        self.copias(**{"2026_12_06": {"x": dato("2026-Q2", 10.0), "y": dato("2026-Q2", 5.0)},
                       "2026_12_08": {"x": dato("2026-Q3", 9.0), "y": dato("2026-Q3", 6.0)},
                       "2026_12_10": {"x": dato("2026-Q4", 8.0), "y": dato("2026-Q2", 5.0)}})
        s = self.contenido(D(2026, 12, 7))["novedades"]
        self.assertEqual(s["n"], 1)
        html = s["partes"][0][1]
        self.assertIn("8.0 % &amp; más", html)
        self.assertNotIn("9.0", html)
        self.assertNotIn("Otro", html)
        self.assertIn("1 mejor", html)
        self.assertIn("línea base del 29-N", html)

    def test_primera_semana_sin_copia_previa_compara_con_la_primera_de_la_semana(self):
        self.copias(**{"2026_12_10": {"x": dato("2026-Q2", 10.0)}, "2026_12_11": {"x": dato("2026-Q3", 9.0)}, "2026_12_13": {"x": dato("2026-Q3", 9.0)}})
        c = F.contenido_semana(self.root, D(2026, 12, 7))
        self.assertEqual(c["desde"], "2026-12-10")
        self.assertEqual(c["comparacion"], ("2026-12-10", "2026-12-13"))
        self.assertEqual({s["clave"]: s["n"] for s in c["secciones"]}["novedades"], 1)
        S.main(self.root, D(2026, 12, 14))
        self.assertIn("copias desde el 10-12-2026", (self.root / "site/semanal/2026-W50.html").read_text(encoding="utf-8"))

    def test_con_copia_previa_no_hay_aviso_de_inicio(self):
        self.copias(**{"2026_12_06": {"x": dato("2026-Q2", 10.0)}, "2026_12_09": {"x": dato("2026-Q3", 9.0)}})
        self.assertIsNone(F.contenido_semana(self.root, D(2026, 12, 7))["desde"])

    def test_dia_sin_copia_en_medio(self):
        self.copias(**{"2026_12_07": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "Antes."})},
                       "2026_12_10": {"x": dato("2026-Q3", 9.0, contexto_historico=REC)}})  # 8 y 9 sin copia
        c = self.contenido(D(2026, 12, 7))
        self.assertEqual((c["novedades"]["n"], c["records"]["n"]), (1, 1))

    def test_record_repetido_en_la_semana_solo_el_ultimo(self):
        self.copias(**{"2026_12_07": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "A."})},
                       "2026_12_08": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "B."})},
                       "2026_12_09": {"x": dato("2026-Q2", 10.0, contexto_historico={**REC, "texto": "C."})}})
        s = self.contenido(D(2026, 12, 7))["records"]
        self.assertEqual(s["n"], 1)
        self.assertIn("C.", s["partes"][0][1])

    def test_pagina_con_mas_de_30_filas_sin_recorte_pero_el_feed_si(self):
        n = 40
        escribir(self.root, "data/legislatura/linea-base.json", {f"i{k}": {**BASE, "id": f"i{k}", "nombre": f"Ind{k}"} for k in range(n)})
        self.copias(**{"2026_12_06": {f"i{k}": dato("2026-Q2", 10.0) for k in range(n)},
                       "2026_12_09": {f"i{k}": dato("2026-Q3", 9.0) for k in range(n)}})
        S.main(self.root, D(2026, 12, 14))
        html = (self.root / "site/semanal/2026-W50.html").read_text(encoding="utf-8")
        self.assertEqual(html.count("frente a la línea base: mejor"), n)
        self.assertNotIn("Se muestran", html)
        self.assertIn("Se muestran 30 de 40", F.entradas_novedades(F.cargar_copias(self.root), F.leer(self.root / "data/legislatura/linea-base.json"))[0]["html"])

    def test_enlaces_relativos_y_escape(self):
        self.copias(**{"2026_12_06": {"x": dato("2026-Q2", 10.0)}, "2026_12_09": {"x": dato("2026-Q3", 9.0)}})
        S.main(self.root, D(2026, 12, 14))
        html = (self.root / "site/semanal/2026-W50.html").read_text(encoding="utf-8")
        self.assertNotIn(F.BASE_URL, html)
        self.assertIn('href="../legislatura/empleo.html#x"', html)
        self.assertIn("Paro &lt;alto&gt;", html)
        self.assertNotIn("Paro <alto>", html)
        self.assertIn("No hubo nada esta semana.", html)
        self.assertIn('<a href="../metodologia.html">Metodología</a>', html)
        self.assertIn('href="#novedades"', html)

    def test_navegacion_y_proximas_publicaciones(self):
        self.copias(**{"2026_12_06": {}, "2026_12_14": {}})
        escribir(self.root, "data/2026-12-13/proximas_publicaciones.json", {"publicaciones": [
            {"fecha": "2026-12-14", "hora": "09:00", "que_se_publica": "Construcción <INE>", "periodo": "octubre", "organismo": "INE"},
            {"fecha": "2026-12-21", "hora": "09:00", "que_se_publica": "Demasiado lejos", "periodo": "x", "organismo": "y"}]})
        self.copias(**{"2026_12_13": {}})
        S.main(self.root, D(2026, 12, 21))
        w50 = (self.root / "site/semanal/2026-W50.html").read_text(encoding="utf-8")
        self.assertIn("Construcción &lt;INE&gt;", w50)
        self.assertNotIn("Demasiado lejos", w50)
        self.assertIn('href="2026-W51.html"', w50)
        self.assertNotIn("Qué se publica la semana siguiente", (self.root / "site/semanal/2026-W51.html").read_text(encoding="utf-8"))  # sin fichero en esa semana

    def test_entrada_del_feed_con_id_estable_y_fecha_del_lunes_siguiente(self):
        self.copias(**{"2026_12_10": {}})
        (e,) = F.entradas_semanales(self.root, D(2026, 12, 14))
        self.assertEqual(e["id"], "tag:skaidan.github.io,2026:cunadeitor/semanal/2026-W50")
        self.assertEqual(e["fecha"], "2026-12-14")
        self.assertEqual(e["titulo"], "Resumen de la semana del 7 al 13 de diciembre de 2026")
        self.assertEqual(e["enlace"], F.BASE_URL + "semanal/2026-W50.html")
        self.assertEqual(e["id"], F.entradas_semanales(self.root, D(2026, 12, 20))[0]["id"])
        self.assertIn(e["id"], [x["id"] for x in F.entradas(self.root, D(2026, 12, 14))])
        self.assertEqual(F.entradas_semanales(self.root, D(2026, 12, 13)), [])

    def test_sin_semanas_completas(self):
        self.copias(**{"2026_12_10": {}})
        self.assertEqual(S.main(self.root, D(2026, 12, 13)), [])
        self.assertIn("Todavía no hay", (self.root / "site/semanal/index.html").read_text(encoding="utf-8"))
        self.assertEqual(S.main(self.root / "vacio", D(2026, 12, 13)), [])  # sin data/

    def test_records_frente_a_la_ultima_aparicion(self):
        R = {"x": dato("2026-Q2", 1.0, contexto_historico=REC)}
        nuevo = {"y": dato("2026-Q2", 2.0, contexto_historico=REC)}
        copias = [("2026-12-10", R), ("2026-12-11", {**R, **nuevo}),  # y entra con récord: no es nuevo
                  ("2026-12-12", R),  # y falta un día...
                  ("2026-12-13", {**R, **nuevo}),  # ...y vuelve igual: no sale
                  ("2026-12-14", {**R, "y": dato("2026-Q2", 2.0, contexto_historico={**REC, "texto": "Otro."})})]  # vuelve distinto: sale
        es = F.entradas_records(copias, {})
        self.assertEqual([(e["fecha"], e["id"].rsplit("/", 1)[-1]) for e in es], [("2026-12-14", "y")])
        sin = [("2026-12-10", {"x": dato("2026-Q2", 1.0)}), ("2026-12-11", {"x": dato("2026-Q2", 1.0, contexto_historico=REC)})]
        self.assertEqual(F.entradas_records(sin, {}), [])  # la aparición anterior era de una copia sin récords
        self.assertNotIn("Sin causas", es[0]["html"])  # el aviso es una instrucción para quien redacta

    def test_cambios_de_un_indicador_que_falta_un_dia(self):
        self.copias(**{"2026_12_07": {"x": dato("2026-Q2", 10.0), "y": dato("2026-Q2", 5.0)}, "2026_12_08": {"y": dato("2026-Q2", 5.0)},
                       "2026_12_09": {"x": dato("2026-Q3", 9.0), "y": dato("2026-Q2", 5.0)}})
        cop = F.cargar_copias(self.root)
        self.assertEqual([(f, [i for i, _, _ in n]) for f, n in F.novedades_por_copia(cop)], [("2026-12-08", []), ("2026-12-09", ["x"])])
        self.assertEqual(self.contenido(D(2026, 12, 7))["novedades"]["n"], 1)

    def test_neto_usa_la_ultima_aparicion_anterior_al_lunes_por_indicador(self):
        self.copias(**{"2026_12_04": {"x": dato("2026-Q2", 10.0)}, "2026_12_05": {"y": dato("2026-Q2", 5.0)},
                       "2026_12_08": {"x": dato("2026-Q3", 9.0), "y": dato("2026-Q3", 6.0), "z": dato("2026-Q1", 1.0)},
                       "2026_12_09": {"z": dato("2026-Q2", 2.0)}})
        s = self.contenido(D(2026, 12, 7))["novedades"]
        self.assertEqual(s["n"], 3)  # x e y frente al viernes/sábado; z frente a su primera aparición de la semana

    def test_sin_dato_nuevo_y_nombre_guardado(self):
        escribir(self.root, "data/legislatura/linea-base.json", {"x": BASE})
        self.copias(**{"2026_12_06": {"x": dato("2026-Q2", 10.0), "w": dato("2025", 1.0)},
                       "2026_12_09": {"x": dato("2026-Q2", 9.0), "w": {**dato("2025", 2.0), "nombre": "Médicos colegiados"}}})
        html = self.contenido(D(2026, 12, 7))["novedades"]["partes"][0][1]
        self.assertIn("mismo periodo que la línea base, cifra revisada", html)
        self.assertNotIn("sin dato nuevo", html)
        self.assertIn("Médicos colegiados", html)
        escribir(self.root, "data/2026-12-09/ultimos_datos.json", {"publicaciones": [{"indicadores": [{"id": "w", "nombre": "Otro nombre"}]}]})
        self.assertEqual(F.nombre_de("w", {}, F.nombres_indicadores(self.root)), "Médicos colegiados")  # indicadores.json gana
        self.assertEqual(F.nombre_de("q", {}, {}), "q")

    def test_subtitulos_con_fecha_dd_mm_aaaa(self):
        self.assertEqual(S.fechas_es("Revisiones de datos del 2026-12-11: 3 periodos"), "Revisiones de datos del 11-12-2026: 3 periodos")


if __name__ == "__main__":
    unittest.main()
