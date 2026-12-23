import datetime
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import luz as Z
import pagina

HOY = datetime.date(2026, 12, 1)


def resp(fecha, n=24, base=100.0, tipo="pvpc"):
    horas = [{"hora": f"{h:02d}:00", "inicio_utc": "x", "euros_mwh": base + h, "centimos_kwh": (base + h) / 10} for h in range(n)]
    media = sum(h["euros_mwh"] for h in horas) / n
    r = {"fecha": fecha, "media_euros_mwh": media, "media_centimos_kwh": media / 10, "texto": "t", "por_horas": horas,
         "hora_mas_cara": {"hora": horas[-1]["hora"], "euros_mwh": horas[-1]["euros_mwh"]},
         "hora_mas_barata": {"hora": horas[0]["hora"], "euros_mwh": horas[0]["euros_mwh"]}}
    return r


class Servidor:
    """call_tool simulado: guarda lo pedido y responde por (tipo, fecha); `fallos` o `cambios` alteran la respuesta."""
    def __init__(self, fallos=(), cambios=None):
        self.llamadas, self.fallos, self.cambios = [], set(fallos), cambios or {}

    def __call__(self, tool, args):
        assert tool == "en_directo"
        clave = (args["tipo"], args["fecha"])
        self.llamadas.append(clave)
        if clave in self.fallos:
            raise RuntimeError("caído")
        tipo = "pvpc" if args["tipo"].endswith("pvpc") else "mayorista"
        r = resp(args["fecha"], base=100 if tipo == "pvpc" else 50)
        return self.cambios.get(clave, lambda x: x)(r)


class Recogida(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def correr(self, srv, hoy=HOY):
        with mock.patch("luz.call_tool", srv), mock.patch("builtins.print"):
            return Z.main(self.root, hoy)

    def test_incremental_no_repite_dias_completos(self):
        s1 = Servidor()
        self.assertEqual(self.correr(s1), 0)
        self.assertEqual(len(s1.llamadas), 6)  # 29-11, 30-11, 1-12 por dos tipos
        self.assertTrue(all(args[0] in ("precio_luz_pvpc", "precio_luz_mayorista") for args in s1.llamadas))
        fichero = self.root / "data/luz/2026-11-29.json"
        antes = fichero.read_text(encoding="utf-8")
        s2 = Servidor()
        self.correr(s2, HOY + datetime.timedelta(days=1))
        self.assertEqual(s2.llamadas, [("precio_luz_pvpc", "2026-12-02"), ("precio_luz_mayorista", "2026-12-02")])
        self.assertEqual(fichero.read_text(encoding="utf-8"), antes)
        d = json.loads(antes)
        self.assertEqual(set(d), {"pvpc", "mayorista"})
        self.assertEqual(d["pvpc"]["mas_barata"], ["00:00", 100.0])
        self.assertEqual(d["pvpc"]["horas"][1], ["01:00", 101.0])
        self.assertEqual(len(d["mayorista"]["horas"]), 24)

    def test_una_parte_fallida_se_guarda_la_otra_y_se_reintenta(self):
        s1 = Servidor(fallos={("precio_luz_mayorista", "2026-11-30")})
        self.correr(s1)
        d = json.loads((self.root / "data/luz/2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(set(d), {"pvpc"})
        estado = json.loads((self.root / "data/estado.json").read_text(encoding="utf-8"))
        self.assertIn("2026-11-30 mayorista", json.dumps(estado, ensure_ascii=False))
        s2 = Servidor()
        self.correr(s2)
        self.assertEqual(s2.llamadas, [("precio_luz_mayorista", "2026-11-30")])  # solo la parte que falta
        d = json.loads((self.root / "data/luz/2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(set(d), {"pvpc", "mayorista"})

    def test_fecha_distinta_es_fallo_y_no_se_guarda(self):
        s = Servidor(cambios={("precio_luz_pvpc", "2026-12-01"): lambda r: {**r, "fecha": "2026-12-02"}})  # mañana, como hace el mayorista sin fecha
        self.correr(s)
        d = json.loads((self.root / "data/luz/2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(set(d), {"mayorista"})

    def test_sin_red_no_pone_el_job_en_rojo(self):
        def roto(*a, **k):
            raise RuntimeError("sin red")
        with mock.patch("luz.call_tool", roto), mock.patch("builtins.print"):
            self.assertEqual(Z.main(self.root, HOY), 0)
        self.assertFalse(list((self.root / "data").glob("luz/*.json")))
        self.assertIn("Todavía no hay datos", (self.root / "site/luz.html").read_text(encoding="utf-8"))


    def test_limite_de_peticiones_a_dias_pasados(self):
        hoy = datetime.date(2026, 12, 29)  # 31 días desde el 29-11
        s = Servidor()
        self.correr(s, hoy)
        pasadas = [c for c in s.llamadas if c[1] not in ("2026-12-29", Z.BASE)]
        self.assertEqual(len(pasadas), Z.MAX_PETICIONES)
        self.assertEqual(len([c for c in s.llamadas if c[1] == Z.BASE]), 2)  # el día de la base se pide siempre y no cuenta para el tope
        self.assertEqual(len([c for c in s.llamadas if c[1] == "2026-12-29"]), 2)  # hoy se pide siempre
        self.assertEqual(pasadas[0][1], "2026-12-28")  # del más reciente al más antiguo
        self.assertEqual(pasadas[-1][1], "2026-12-14")  # 15 días, dos peticiones cada uno
        self.assertTrue((self.root / "data/luz/2026-11-29.json").exists())
        self.assertFalse((self.root / "data/luz/2026-12-13.json").exists())
        s2 = Servidor()  # la siguiente ejecución sigue por donde lo dejó
        self.correr(s2, hoy)
        self.assertEqual(s2.llamadas[0][1], "2026-12-13")
        self.assertEqual(len(s2.llamadas), 28)  # los 14 días que quedaban; el de la base ya estaba


class Validar(unittest.TestCase):
    def malo(self, r, texto, fecha="2026-12-01"):
        with self.assertRaisesRegex(Z.RespuestaInvalida, texto):
            Z.validar(r, fecha)

    def test_validacion(self):
        r = resp("2026-12-01")
        self.assertEqual(len(Z.validar(r, "2026-12-01")["horas"]), 24)
        self.malo(r, "no del", fecha="2026-12-02")
        self.malo({**r, "media_euros_mwh": float("nan")}, "numéricas")
        self.malo({**r, "media_euros_mwh": True}, "numéricas")
        self.malo({**r, "media_euros_mwh": 1000.0}, "media")
        self.malo({**r, "por_horas": r["por_horas"][:22]}, "horas")
        self.malo({**r, "por_horas": r["por_horas"] + r["por_horas"][:2]}, "horas")
        self.malo({**r, "por_horas": [{**r["por_horas"][0], "euros_mwh": float("inf")}] + r["por_horas"][1:]}, "incompleta")
        self.malo({**r, "hora_mas_cara": {"hora": "20:00"}}, "hora_mas_cara")
        self.malo({**r, "hora_mas_cara": {"hora": "20:00", "euros_mwh": 5000.0}}, "hora_mas_cara")
        self.malo([], "objeto")

    def test_cambio_de_hora_con_23_y_25_horas(self):
        self.assertEqual(len(Z.validar(resp("2026-03-29", n=23), "2026-03-29")["horas"]), 23)
        r25 = resp("2026-10-25", n=25)
        r25["por_horas"][2]["hora"] = r25["por_horas"][1]["hora"]  # la hora repetida del cambio
        self.assertEqual(len(Z.validar(r25, "2026-10-25")["horas"]), 25)

    def test_claves_para_el_contrato(self):
        self.assertIn("hora_mas_cara.centimos_kwh:num", Z.claves("pvpc"))
        self.assertNotIn("hora_mas_cara.centimos_kwh:num", Z.claves("mayorista"))


class Pagina(unittest.TestCase):
    def dias(self):
        d = {}
        for i, dia in enumerate(("2026-11-29", "2026-12-01")):
            d[dia] = {t: Z.validar(resp(dia, base=100 + 10 * i + (0 if t == "pvpc" else -40)), dia) for t in Z.TIPOS}
        return d

    def test_render_con_datos(self):
        html = Z.render(self.dias(), HOY)
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("más alto que el 29-11-2026", html)
        self.assertIn("29-11-2026", html)
        self.assertIn("c€/kWh", html)
        self.assertIn("€/MWh", html)
        self.assertEqual(html.count('<svg role="img"'), 2)  # las dos gráficas; las muestras de la leyenda van ocultas a los lectores de pantalla
        for i in ("g-diaria", "g-horas"):
            self.assertRegex(html, rf'<title id="{i}-t">[^<]+</title><desc id="{i}-d">[^<]+</desc>')
            self.assertIn(f'aria-labelledby="{i}-t {i}-d"', html)
        self.assertIn("stroke-dasharray=\"6 3\"", html)  # el mayorista, discontinuo
        self.assertIn("la hora más barata es 00:00", html)
        self.assertIn("sin dato", html)  # el 30-11 no tiene datos
        fechas = re.findall(r"<th[^>]*>(\d+-\d+-2026)</th>", html)
        self.assertEqual(fechas, ["1-12-2026", "30-11-2026", "29-11-2026"])  # de más reciente a más antiguo
        for color in ("#060", "#a00", 'class="mejor"', 'class="peor"'):
            self.assertNotIn(color, html)
        self.assertNotIn("mejor", html.lower().replace("mejor o peor", ""))

    def test_frase_por_la_diferencia_redondeada_y_base_no_positiva(self):
        def dia(dia_, valor):
            r = resp(dia_)
            for h in r["por_horas"]:
                h["euros_mwh"] = valor
            r.update(media_euros_mwh=valor, media_centimos_kwh=valor / 10, hora_mas_cara={"hora": "00:00", "euros_mwh": valor}, hora_mas_barata={"hora": "00:00", "euros_mwh": valor})
            return Z.validar(r, dia_)
        igual = {"2026-11-29": {"pvpc": dia("2026-11-29", 100.0)}, "2026-12-01": {"pvpc": dia("2026-12-01", 100.004)}}
        self.assertIn("igual que el 29-11-2026", Z.render(igual, HOY))
        self.assertNotIn("más alto", Z.render(igual, HOY))
        neg = {"2026-11-29": {"pvpc": dia("2026-11-29", -5.0)}, "2026-12-01": {"pvpc": dia("2026-12-01", 20.0)}}
        html = Z.render(neg, HOY)
        self.assertIn("(sin porcentaje: el precio de la base no es positivo)", html)
        self.assertIn("más alto que el 29-11-2026", html)

    def test_grafica_horaria_por_hora_y_tabla(self):
        pv = Z.validar(resp("2026-12-01", n=24), "2026-12-01")
        my = Z.validar(resp("2026-12-01", n=23, base=50), "2026-12-01")
        my["horas"] = [h for h in my["horas"] if h[0] != "02:00"] + [["23:00", 9.0]]  # una serie sin las 02:00 y sin las 22:00:
        my["horas"] = [h for h in my["horas"] if h[0] != "22:00"]  # 22 puntos frente a 24
        union = Z.union_horas([[h for h, _ in pv["horas"]], [h for h, _ in my["horas"]]])
        self.assertEqual([k[0] for k in union], [f"{h:02d}:00" for h in range(24)])
        html = Z.render({"2026-12-01": {"pvpc": pv, "mayorista": my}}, HOY)
        self.assertIn("<details><summary>Ver los datos hora a hora</summary><div class=\"tabla\">", html)
        self.assertRegex(html, r"<th[^>]*>PVPC \(€/MWh\)</th><th[^>]*>Mayorista \(OMIE\) \(€/MWh\)</th>")
        self.assertIn("sin dato", html.split("Ver los datos hora a hora")[1].split("</details>")[0])  # las horas que una serie no tiene
        m = re.search(r'<svg role="img" aria-labelledby="g-horas-t.*?</svg>', html, re.S).group(0)
        for h in ("00:00", "06:00", "12:00", "18:00", "23:00"):
            self.assertIn(f">{h}</text>", m)
        # el punto de las 12:00 está en la misma x en las dos series aunque una tenga menos puntos
        xs = re.findall(r'points="([^"]+)"', m)
        p0 = [p.split(",")[0] for p in xs[0].split()]
        p1 = [p.split(",")[0] for p in xs[1].split()]
        self.assertEqual(p0[12], p1[11])  # a la 2.ª le faltan las 02:00: sus 12:00 son el índice 11
        self.assertEqual(len(p0), 24)
        self.assertEqual(len(p1), 22)

    def test_ticks_redondos_y_etiquetas_separadas(self):
        v, dec = Z.ticks_redondos(0.9, 27.9)
        self.assertEqual(v, [0, 10, 20, 30])
        self.assertEqual(Z.ticks_redondos(120.3, 180.2)[0][0] % 10, 0)
        self.assertEqual(Z.ticks_redondos(0.11, 0.29)[1], 2)  # un paso de 0,05 pide dos decimales
        self.assertEqual(Z.ticks_redondos(5, 5)[0][0], 4)  # serie plana: rango artificial
        html = Z.render(Pagina().dias(), HOY)
        m = re.search(r'<svg role="img" aria-labelledby="g-diaria-t.*?</svg>', html, re.S).group(0)
        x_unidad = re.search(r'<text x="(\d+)" y="(\d+)"[^>]*>c€/kWh</text>', m)
        x_base = re.search(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>29-N</text>', m)
        self.assertNotEqual((x_unidad.group(1), x_unidad.group(2)), (x_base.group(1), x_base.group(2)))
        self.assertLess(float(x_unidad.group(1)), float(x_base.group(1)))

    def test_render_sin_datos_y_con_una_sola_serie(self):
        self.assertIn("Todavía no hay datos", Z.render({}, HOY))
        un = {"2026-12-01": {"pvpc": Z.validar(resp("2026-12-01"), "2026-12-01")}}
        html = Z.render(un, HOY)
        self.assertIn("No hay dato del 29-11-2026 con el que compararlo", html)
        self.assertIn("<strong>Mayorista (OMIE)</strong>: sin dato", html)

    def test_porcentaje_sin_base_positiva_y_formato(self):
        self.assertEqual(Z.porcentaje(5, 0), ("", " (sin porcentaje: el precio de la base no es positivo)"))
        self.assertEqual(Z.porcentaje(5, -2)[0], "")
        self.assertEqual(Z.porcentaje(110, 100), (", +10,0 %", ""))
        self.assertEqual(Z.num(1234.5), "1.234,50")
        self.assertEqual(Z.num(-0.001, 2, True), "0,00")
        self.assertEqual(Z.num(2.5, 1, True), "+2,5")
        self.assertEqual(Z.dm("2026-12-01"), "1-12")

    def test_generar_escribe_site(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / "data/luz").mkdir(parents=True)
            for dia, v in self.dias().items():
                (root / "data/luz" / f"{dia}.json").write_text(json.dumps(v), encoding="utf-8")
            Z.generar(root, HOY)
            self.assertIn('id="contenido"', (root / "site/luz.html").read_text(encoding="utf-8"))
            self.assertIn("Luz", [t for t, _ in pagina.SECCIONES])


if __name__ == "__main__":
    unittest.main()
