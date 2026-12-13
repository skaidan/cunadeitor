import datetime
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import legislatura as L
import oficial as O

HOY = datetime.date(2026, 12, 3)
SIN = RuntimeError('en_directo: {"error":"No hay BOE del 2026-12-03 (el BOE no sale los domingos)"}')


def disp(titulo, dep="MINISTERIO DE HACIENDA", n=1, seccion="I. Disposiciones generales"):
    return {"seccion": seccion, "departamento": dep, "epigrafe": "e", "titulo": titulo, "identificador": f"BOE-A-{n}", "enlace": f"https://www.boe.es/{n}"}


def dia(seccion_i=(), nombramientos=(), total=None, encontradas=None, fecha=None, total_dia=100):
    """Respuestas (sin y con consulta) de en_directo para un día; fecha=None las pone el simulador con la pedida."""
    s = list(seccion_i)
    return ({"fecha": fecha, "total_disposiciones": total_dia, "por_seccion": [{"seccion": "I. Disposiciones generales", "disposiciones": len(s) if total is None else total},
                                                          {"seccion": "III. Otras disposiciones", "disposiciones": 5}], "disposiciones": s},
            {"fecha": fecha, "total_disposiciones": total_dia, "encontradas": len(nombramientos) if encontradas is None else encontradas, "disposiciones": list(nombramientos)})


def parametros(valor=1184, texto=None, norma="RD 1/2026"):
    return {"grupos": [{"grupo": "Salario", "id": "salario", "parametros": [
        {"id": "smi", "nombre": "SMI", "valor": valor, "unidad": "€", "texto": texto or f"{valor} €", "norma": norma, "enlace": "https://x/smi"}]}],
        "actualizado": "2026-12-03T04:00:00Z", "boe_leido_hasta": "2026-12-02"}


def falso(dias=None, params=None):
    """call_tool simulado: dias {fecha: (r, n) | Exception}; params dict o Exception."""
    llamadas = []

    def call(nombre, args):
        llamadas.append((nombre, args))
        if nombre == "parametros_oficiales":
            if isinstance(params, Exception):
                raise params
            return params
        v = (dias or {}).get(args["fecha"], SIN)
        if isinstance(v, Exception):
            raise v
        r = v[1] if "consulta" in args else v[0]
        return {**r, "fecha": args["fecha"]} if r["fecha"] is None else r
    call.llamadas = llamadas
    return call


class Clasificar(unittest.TestCase):
    def test_tipos_y_orden_de_prefijos(self):
        j = "JEFATURA DEL ESTADO"
        for titulo, tipo in (("Ley Orgánica 1/2026, de 2 de enero", "ley-organica"), ("Ley 3/2026, de 5 de marzo", "ley"),
                             ("Real Decreto-ley 5/2026, de 1 de mayo", "real-decreto-ley"),
                             ("Real Decreto Legislativo 1/2026, de 1 de mayo", "real-decreto-legislativo"),
                             ("Real Decreto 1092/2026, de 10 de diciembre", "real-decreto"), ("Orden PJC/1285/2026, de 28", "orden"),
                             ("Resolución de 3 de diciembre", "resolucion"), ("Corrección de errores de la Ley 8/2026", "correccion"),
                             ("Circular 2/2026, de 25 de noviembre", "otra"), ("Ordenación del territorio", "otra"), ("", "otra")):
            self.assertEqual(O.clasificar(titulo, j)[0], tipo, titulo)

    def test_autonomicas(self):
        self.assertEqual(O.clasificar("Ley 5/2026, de 13 de noviembre", "COMUNIDAD AUTÓNOMA DE LAS ILLES BALEARS"), ("ley", True))
        self.assertEqual(O.clasificar("Ley 5/2026, de 13 de noviembre", "JEFATURA DEL ESTADO"), ("ley", False))
        self.assertEqual(O.clasificar("Decreto-ley 6/2026, de 27 de octubre", "COMUNIDAD AUTÓNOMA DE EXTREMADURA"), ("otra", True))
        self.assertEqual(O.clasificar("Decreto-ley 6/2026", "OTRO ORGANISMO"), ("otra", True))  # un decreto-ley que no es de la Jefatura del Estado
        self.assertEqual(O.clasificar("Ley Foral 17/2026", "COMUNIDAD FORAL DE NAVARRA"), ("ley", True))
        self.assertEqual(O.clasificar("Corrección de errores de la Ley 8/2026", "COMUNIDAD AUTÓNOMA DE CANTABRIA"), ("correccion", True))
        self.assertEqual(O.clasificar("Real Decreto 1/2026", "MINISTERIO DE HACIENDA"), ("real-decreto", False))


class Boe(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def recoger(self, dias, hoy=HOY):
        fallos = {}
        with mock.patch("oficial.call_tool", falso(dias)), mock.patch("builtins.print"):
            n = O.recoger_boe(self.root, hoy, fallos)
        return n, fallos

    def test_guarda_seccion_i_y_solo_nombramientos_por_real_decreto(self):
        nom = [disp("Real Decreto 1100/2026, por el que se nombra Ministro", "JEFATURA DEL ESTADO", 3, "II. Autoridades y personal. - A. Nombramientos, situaciones e incidencias"),
               disp("Resolución de la Universidad de Jaén", "UNIVERSIDADES", 4, "II. Autoridades y personal. - A. Nombramientos, situaciones e incidencias"),
               disp("Real Decreto 5/2026 de oposiciones", "X", 5, "II. Autoridades y personal. - B. Oposiciones y concursos")]
        n, fallos = self.recoger({"2026-11-30": dia([disp("Ley 3/2026, de 5", "JEFATURA DEL ESTADO", 1)], nom, total=3, encontradas=3)}, datetime.date(2026, 11, 30))
        d = json.loads((self.root / "data/boe/2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual((n, fallos), (1, {}))
        self.assertEqual([x["identificador"] for x in d["seccion_i"]], ["BOE-A-1"])
        self.assertEqual([x["identificador"] for x in d["nombramientos"]], ["BOE-A-3"])
        self.assertEqual((d["seccion_i_total"], d["nombramientos_encontradas"], d["nombramientos_devueltas"]), (3, 3, 3))
        self.assertEqual(set(d["seccion_i"][0]), set(O.CAMPOS_BOE))

    def test_incremental_e_idempotente(self):
        dias = {f"2026-12-0{i}": dia([disp(f"Orden {i}", n=i)]) for i in (1, 2, 3)}
        dias["2026-11-30"] = dia([])
        n, _ = self.recoger(dias)
        self.assertEqual(n, 4)
        antes = {p.name: p.read_text(encoding="utf-8") for p in (self.root / "data/boe").glob("*.json")}
        falso_ = falso(dias)
        with mock.patch("oficial.call_tool", falso_), mock.patch("builtins.print"):
            self.assertEqual(O.recoger_boe(self.root, HOY, {}), 0)
        self.assertEqual(falso_.llamadas, [])  # no pide nada de lo que ya tiene
        self.assertEqual(antes, {p.name: p.read_text(encoding="utf-8") for p in (self.root / "data/boe").glob("*.json")})
        # al día siguiente solo pide el día nuevo
        falso2 = falso({**dias, "2026-12-04": dia([disp("Orden 4", n=4)])})
        with mock.patch("oficial.call_tool", falso2), mock.patch("builtins.print"):
            self.assertEqual(O.recoger_boe(self.root, datetime.date(2026, 12, 4), {}), 1)
        self.assertEqual({a["fecha"] for _, a in falso2.llamadas}, {"2026-12-04"})

    def test_hoy_sin_boe_no_guarda_y_pasado_si(self):
        dias = {"2026-11-30": SIN, "2026-12-01": dia([]), "2026-12-02": dia([])}  # el 3 (hoy) tampoco existe
        n, fallos = self.recoger(dias)
        self.assertEqual(fallos, {})  # no es un fallo
        self.assertEqual(json.loads((self.root / "data/boe/2026-11-30.json").read_text(encoding="utf-8")), {"sin_boe": True})
        self.assertFalse((self.root / "data/boe/2026-12-03.json").exists())
        self.assertEqual(n, 3)

    def test_error_no_guarda_nada_y_se_reintenta(self):
        hoy = datetime.date(2026, 12, 1)
        n, fallos = self.recoger({"2026-11-30": dia([disp("Orden 1")]), "2026-12-01": RuntimeError('en_directo: {"error":"se ha caído"}')}, hoy)
        self.assertEqual(list(fallos), ["2026-12-01"])
        self.assertIn("caído", fallos["2026-12-01"])
        self.assertFalse((self.root / "data/boe/2026-12-01.json").exists())
        self.assertTrue((self.root / "data/boe/2026-11-30.json").exists())
        # la segunda llamada de un día falla: tampoco se guarda el fichero a medias
        def a_medias(nombre, args):
            if "consulta" in args:
                raise RuntimeError("caído")
            return dia([])[0]
        with mock.patch("oficial.call_tool", a_medias), mock.patch("builtins.print"):
            fallos = {}
            O.recoger_boe(self.root, hoy, fallos)
        self.assertFalse((self.root / "data/boe/2026-12-01.json").exists())
        n, fallos = self.recoger({"2026-12-01": dia([])}, hoy)  # se reintenta
        self.assertEqual((n, fallos), (1, {}))

    def test_respuesta_de_otra_fecha_o_vacia_no_se_guarda(self):
        pasado = datetime.date(2026, 12, 2)  # el 1 ya no es hoy
        for malo in (dia([], fecha="2026-11-29"), dia([], total_dia=0), dia([], total_dia=None)):
            n, fallos = self.recoger({"2026-11-30": dia([]), "2026-12-01": malo, "2026-12-02": dia([])}, pasado)
            self.assertEqual(list(fallos), ["2026-12-01"])  # un día pasado inválido sí es un fallo
            self.assertFalse((self.root / "data/boe/2026-12-01.json").exists())
        r, n = dia([])
        _, fallos = self.recoger({"2026-12-01": (r, {**n, "fecha": "2026-11-29"}), "2026-12-02": dia([])}, pasado)  # la fecha de nombramientos también
        self.assertIn("2026-12-01", fallos)
        self.assertFalse((self.root / "data/boe/2026-12-01.json").exists())

    def test_hoy_invalido_no_se_guarda_ni_es_fallo(self):
        hoy = datetime.date(2026, 12, 1)
        _, fallos = self.recoger({"2026-11-30": dia([]), "2026-12-01": dia([], total_dia=0)}, hoy)
        self.assertEqual(fallos, {})
        self.assertFalse((self.root / "data/boe/2026-12-01.json").exists())
        _, fallos = self.recoger({"2026-12-01": dia([], fecha="2026-11-30")}, hoy)
        self.assertEqual(fallos, {})
        n, fallos = self.recoger({"2026-12-01": dia([])}, hoy)  # luego sale bien
        self.assertEqual((n, fallos), (1, {}))

    def test_render_escapa_y_avisa_del_recorte(self):
        d = {"fecha": "2026-12-03", "seccion_i_total": 9, "nombramientos_encontradas": 0, "nombramientos_devueltas": 0, "nombramientos": [],
             "seccion_i": [{**disp("Ley 3/2026 <b>x</b>", "JEFATURA DEL ESTADO", 1), "enlace": "javascript:alert(1)"},
                           disp("Real Decreto 7/2026 & más", "MINISTERIO <script>", 2)]}
        html = O.render_boe([("2026-12-02", {"sin_boe": True}), ("2026-12-03", d)], HOY)
        self.assertNotIn("<b>x", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("javascript:", html)
        self.assertIn("&amp; más", html)
        self.assertIn("recortada", html)  # 9 en el BOE, 2 guardadas
        self.assertIn("No hubo BOE", html)
        self.assertIn("03-12-2026", html)
        self.assertIn("Ley: ", html)  # la ley estatal va en la lista acumulada
        self.assertEqual(html.count("Ley 3/2026 &lt;b&gt;x&lt;/b&gt;"), 1)  # va en la lista acumulada y no se repite en «lo demás»

    def test_render_sin_datos(self):
        html = O.render_boe([], HOY)
        self.assertIn("Todavía no se ha publicado ninguna", html)
        self.assertIn("Sin recoger todavía", html)


class Parametros(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def dia(self, hoy, params):
        fb, f = {}, {}
        with mock.patch("oficial.call_tool", falso(params=params)), mock.patch("builtins.print"):
            r = O.recoger_parametros(self.root, hoy, fb, f)
        return r, fb, f

    def test_base_una_vez_y_copia_solo_si_cambia(self):
        self.dia(datetime.date(2026, 12, 3), parametros())
        base = self.root / "data/legislatura/parametros-base.json"
        b = json.loads(base.read_text(encoding="utf-8"))
        self.assertEqual(b["recogido"], "2026-12-03")
        self.assertNotIn("actualizado", json.dumps(b))
        self.assertTrue((self.root / "data/2026-12-03/parametros.json").exists())  # la primera copia es la propia base
        self.dia(datetime.date(2026, 12, 4), {**parametros(), "actualizado": "2026-12-04T04:00:00Z"})  # solo cambia la hora
        self.assertFalse((self.root / "data/2026-12-04").exists())
        self.dia(datetime.date(2026, 12, 5), parametros(1250, "1.250 €", "RD 2/2026"))
        self.assertTrue((self.root / "data/2026-12-05/parametros.json").exists())
        self.assertEqual(json.loads(base.read_text(encoding="utf-8"))["recogido"], "2026-12-03")  # la base no se toca
        self.assertEqual(json.loads(base.read_text(encoding="utf-8")), b)
        self.dia(datetime.date(2026, 12, 6), parametros(1250, "1.250 €", "RD 2/2026"))  # igual que la última copia, no que la base
        self.assertFalse((self.root / "data/2026-12-06").exists())

    def test_diferencias(self):
        a, b = O.normalizar_parametros(parametros()), O.normalizar_parametros(parametros(1250, "1.250 €"))
        self.assertEqual(O.diferencias(a, a), [])
        (antes, ahora), = O.diferencias(a, b)
        self.assertEqual((antes["texto"], ahora["texto"]), ("1184 €", "1.250 €"))
        self.assertEqual(O.diferencias(a, {"grupos": []}), [(O.parametros_por_clave(a)[("salario", "smi")], None)])

    def test_fallo_se_anota_y_no_guarda(self):
        r, fb, f = self.dia(datetime.date(2026, 12, 3), RuntimeError('parametros_oficiales: {"error":"caído"}'))
        self.assertIsNone(r)
        self.assertEqual((fb, f), ({"parametros_oficiales": "caído"}, {"parametros_oficiales": "caído"}))
        self.assertFalse((self.root / "data").exists())
        self.dia(datetime.date(2026, 12, 3), parametros())  # ya hay base: un fallo posterior solo es del día
        r, fb, f = self.dia(datetime.date(2026, 12, 4), RuntimeError("caído"))
        self.assertEqual((fb, list(f)), ({}, ["parametros_oficiales"]))

    def test_render_base_actual_y_escape(self):
        base = {"recogido": "2026-12-03", **O.normalizar_parametros(parametros())}
        html = O.render_parametros(base, [])
        self.assertIn("primer dato recogido el 03-12-2026", html)
        self.assertNotIn("ha cambiado", html)
        nuevo = O.normalizar_parametros(parametros(1250, "1.250 € <i>", "RD <b>2</b>"))
        html = O.render_parametros(base, [("2026-12-05", nuevo)])
        self.assertIn("ha cambiado", html)
        self.assertIn("1184 €", html)
        self.assertNotIn("<i>", html)
        self.assertNotIn("<b>2", html)
        self.assertIn("todavía no hay parámetros", O.render_parametros({}, []).lower())


class Main(unittest.TestCase):
    def test_main_genera_paginas_anota_y_es_idempotente(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            dias = {"2026-11-30": dia([disp("Ley 3/2026, de 5", "JEFATURA DEL ESTADO", 1)]), "2026-12-01": SIN, "2026-12-02": dia([])}
            hoy = datetime.date(2026, 12, 3)
            with mock.patch("oficial.call_tool", falso(dias, parametros())), mock.patch("builtins.print"):
                fallos = O.main(root, hoy)
                antes = {str(p.relative_to(root)): p.read_text(encoding="utf-8") for p in (root / "data").rglob("*.json")}
                O.main(root, hoy)
            despues = {str(p.relative_to(root)): p.read_text(encoding="utf-8") for p in (root / "data").rglob("*.json")}
            self.assertEqual(fallos, {})
            self.assertEqual(antes, despues)
            self.assertTrue((root / "site/boe.html").exists() and (root / "site/parametros.html").exists())
            e = L.leer(root / "data/estado.json")["scripts"]["oficial"]
            self.assertEqual(set(e), {"boe", "parametros_base", "parametros"})
            self.assertEqual(e["boe"]["n_fallos"], 0)

    def test_un_fallo_no_rompe_main(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            with mock.patch("oficial.call_tool", side_effect=RuntimeError("caído")), mock.patch("builtins.print"):
                fallos = O.main(root, datetime.date(2026, 12, 1))
            self.assertEqual(set(fallos), {"2026-11-30", "2026-12-01", "parametros_oficiales"})
            self.assertEqual(L.leer(root / "data/estado.json")["scripts"]["oficial"]["boe"]["n_fallos"], 2)


if __name__ == "__main__":
    unittest.main()
