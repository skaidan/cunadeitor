import ast
import io
import json
import pathlib
import unittest
import urllib.error

import afondo
import contrato as C

RAIZ = pathlib.Path(__file__).parent


def herramienta(nombre, props=("x",), required=()):
    return {"name": nombre, "inputSchema": {"properties": {p: {} for p in props}, "required": list(required)}}


def contenido(r, error=False):
    return {"result": {"content": [{"type": "text", "text": r if isinstance(r, str) else json.dumps(r)}], "isError": error}}


def servidor(tools, respuestas):
    """rpc simulado: tools/list devuelve `tools`; tools/call devuelve respuestas[nombre] (un mensaje, o una excepción que se lanza)."""
    llamadas = []

    def rpc(metodo, params):
        llamadas.append((metodo, params))
        if metodo == "tools/list":
            return {"result": {"tools": tools}}
        r = respuestas[params["name"]]
        if isinstance(r, Exception):
            raise r
        return r
    rpc.llamadas = llamadas
    return rpc


def entrada(args=None, specs=("a:num", "b[].c:str"), herramienta="h", id=None):
    return C.E("script_x", herramienta, {"x": 1} if args is None else args, C.formas(*specs), id=id)


def correr(rpc, tabla):
    return C.ejecutar(rpc, tabla, esperar=lambda s: None)


TOOLS = [herramienta("h", ("x", "y"))]
BIEN = contenido({"a": 1, "b": [{"c": "t"}]})


def http_error(codigo):
    """HTTPError con cuerpo que se puede cerrar: sin él, al recogerlo sale un ResourceWarning."""
    return urllib.error.HTTPError("u", codigo, "x", {}, io.BytesIO(b""))


class Rutas(unittest.TestCase):
    def test_bien_y_tipos(self):
        self.assertEqual(C.comprobar_ruta({"a": [{"b": 1}, {"b": 2.5}]}, "a[].b:num"), "ok")

    def test_clave_que_falta(self):
        with self.assertRaisesRegex(C.Roto, "falta la clave «a.b»"):
            C.comprobar_ruta({"a": {}}, "a.b:str")

    def test_tipo_cambiado(self):
        with self.assertRaisesRegex(C.Roto, "debería ser número y es texto"):
            C.comprobar_ruta({"a": "3"}, "a:num")
        with self.assertRaisesRegex(C.Roto, "ya no es una lista"):
            C.comprobar_ruta({"a": {}}, "a[].b")

    def test_bool_no_es_numero(self):
        with self.assertRaises(C.Roto):
            C.comprobar_ruta({"a": True}, "a:num")

    def test_opcional(self):
        self.assertEqual(C.comprobar_ruta({}, "a:str?"), "ok")
        self.assertEqual(C.comprobar_ruta({"a": None}, "a?"), "ok")
        with self.assertRaises(C.Roto):
            C.comprobar_ruta({"a": 3}, "a:str?")

    def test_lista_vacia_no_es_comprobable(self):
        self.assertEqual(C.comprobar_ruta({"a": []}, "a[].b"), "vacia")
        with self.assertRaises(C.NoComprobable):
            C.comprobar_rutas({"a": []}, ["a[].b"])
        C.comprobar_rutas({"a": [], "n": 1}, ["a[].b", "n:int"])  # otra ruta sí se comprobó


class Ejecutar(unittest.TestCase):
    def estado(self, rpc, tabla):
        filas, llamadas, avisos = correr(rpc, tabla)
        return [(f[1], f[2]) for f in filas], llamadas, avisos

    def test_bien(self):
        (e,), llamadas, _ = self.estado(servidor(TOOLS, {"h": BIEN}), [entrada()])
        self.assertEqual(e[0], "bien")
        self.assertEqual(llamadas, 2)

    def test_clave_que_falta(self):
        (e,), _, _ = self.estado(servidor(TOOLS, {"h": contenido({"a": 1})}), [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertIn("falta la clave «b»", e[1])
        self.assertIn("script_x", e[1])

    def test_tipo_cambiado(self):
        (e,), _, _ = self.estado(servidor(TOOLS, {"h": contenido({"a": "1", "b": []})}), [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertIn("debería ser número y es texto", e[1])

    def test_herramienta_desaparecida(self):
        (e,), _, _ = self.estado(servidor([herramienta("otra")], {"h": BIEN}), [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertIn("ya no existe", e[1])

    def test_argumento_desaparecido(self):
        (e,), _, _ = self.estado(servidor([herramienta("h", ("y",))], {"h": BIEN}), [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertIn("«x» ya no está", e[1])

    def test_obligatorio_nuevo(self):
        (e,), _, _ = self.estado(servidor([herramienta("h", ("x", "z"), ("z",))], {"h": BIEN}), [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertIn("exige ahora el argumento «z»", e[1])

    def test_is_error_es_roto_salvo_falta_de_datos(self):
        (e,), _, _ = self.estado(servidor(TOOLS, {"h": contenido("argumento inválido", True)}), [entrada()])
        self.assertEqual(e[0], "roto")
        (e,), _, _ = self.estado(servidor(TOOLS, {"h": contenido("Sin observaciones para comunidades", True)}), [entrada()])
        self.assertEqual(e[0], "no comprobable")

    def test_sin_respuesta_reintenta_dos_veces(self):
        rpc = servidor(TOOLS, {"h": TimeoutError("timeout")})
        (e,), _, _ = self.estado(rpc, [entrada()])
        self.assertEqual(e[0], "sin respuesta")
        self.assertEqual(sum(1 for m, _ in rpc.llamadas if m == "tools/call"), 3)

    def test_5xx_reintenta_y_se_recupera(self):
        intentos = []

        def rpc(metodo, params):
            if metodo == "tools/list":
                return {"result": {"tools": TOOLS}}
            intentos.append(1)
            if len(intentos) < 3:
                raise http_error(503)
            return BIEN
        (e,), _, _ = self.estado(rpc, [entrada()])
        self.assertEqual(e[0], "bien")

    def test_429_y_408_se_reintentan_y_acaban_en_sin_respuesta(self):
        for codigo in (429, 408):
            rpc = servidor(TOOLS, {"h": http_error(codigo)})
            (e,), _, _ = self.estado(rpc, [entrada()])
            self.assertEqual(e[0], "sin respuesta")
            self.assertEqual(sum(1 for m, _ in rpc.llamadas if m == "tools/call"), 3)

    def test_4xx_es_roto_sin_reintentos(self):
        rpc = servidor(TOOLS, {"h": http_error(400)})
        (e,), _, _ = self.estado(rpc, [entrada()])
        self.assertEqual(e[0], "roto")
        self.assertEqual(sum(1 for m, _ in rpc.llamadas if m == "tools/call"), 1)

    def test_opcional_con_lista_intermedia_ausente_es_valido(self):
        C.comprobar_ruta({"a": [{"x": 1}]}, "a[].b[].c:num?")  # falta «b»: nada que exigir
        C.comprobar_ruta({"a": [{"b": [{"c": 2}]}]}, "a[].b[].c:num?")
        with self.assertRaises(C.Roto):
            C.comprobar_ruta({"a": [{"b": [{"c": "x"}]}]}, "a[].b[].c:num?")  # si está, debe tener el tipo
        with self.assertRaises(C.Roto):
            C.comprobar_ruta({"a": [{"x": 1}]}, "a[].b[].c:num")  # sin «?», falta la clave

    def test_dependencia_entre_entradas(self):
        dep = C.E("s", "h", lambda ctx: {"x": ctx["primera"]["a"]}, C.formas("a:num"))
        filas, _, _ = correr(servidor(TOOLS, {"h": BIEN}), [entrada(id="primera"), dep])
        self.assertEqual([f[1] for f in filas], ["bien", "bien"])
        filas, _, _ = correr(servidor(TOOLS, {"h": contenido({"a": "1", "b": []})}), [entrada(id="primera"), dep])
        self.assertEqual([f[1] for f in filas], ["roto", "no comprobable"])

    def test_sin_tools_list_avisa_y_sigue(self):
        def rpc(metodo, params):
            if metodo == "tools/list":
                raise TimeoutError("x")
            return BIEN
        filas, _, avisos = correr(rpc, [entrada()])
        self.assertEqual(filas[0][1], "bien")
        self.assertEqual(len(avisos), 1)


class Salida(unittest.TestCase):
    def codigo(self, rpc, tabla):
        return C.main(rpc, tabla, esperar=lambda s: None)

    def test_codigos(self):
        self.assertEqual(self.codigo(servidor(TOOLS, {"h": BIEN}), [entrada()]), 0)
        self.assertEqual(self.codigo(servidor(TOOLS, {"h": contenido({})}), [entrada()]), 1)
        # una sin respuesta y otra bien: aviso, 0
        rpc = servidor(TOOLS + [herramienta("k")], {"h": BIEN, "k": OSError("red")})
        self.assertEqual(self.codigo(rpc, [entrada(), entrada(herramienta="k", args={})]), 0)

    def test_todo_caido(self):
        rpc = servidor(TOOLS, {"h": OSError("red")})
        self.assertEqual(self.codigo(rpc, [entrada(), entrada()]), 1)

    def test_lista_vacia_no_es_fallo(self):
        self.assertEqual(self.codigo(servidor(TOOLS, {"h": contenido({"b": []})}), [entrada(specs=("b[].c:str",))]), 0)

    def test_resumen_en_github_step_summary(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "resumen.md"
            os.environ["GITHUB_STEP_SUMMARY"] = str(f)
            try:
                self.codigo(servidor(TOOLS, {"h": contenido({})}), [entrada()])
            finally:
                del os.environ["GITHUB_STEP_SUMMARY"]
            texto = f.read_text(encoding="utf-8")
        self.assertIn("1 roto", texto)
        self.assertIn("script_x", texto)


FUNCIONES = ("call_tool", "read_resource")
# Llamadas cuyo primer argumento no es un literal, y por qué sigue cubierto: (fichero, función, expresión)
NO_LITERALES = {("cunadeitor.py", "call_tool", "t")}  # t recorre SNAPSHOT_TOOLS, que el test suma aparte


def llamadas_en(fuente):
    """({(función, literal)}, {(función, expresión)}) de las llamadas a call_tool/read_resource: por nombre, por atributo (cunadeitor.call_tool)
    y con alias de import (from cunadeitor import call_tool as ct)."""
    arbol = ast.parse(fuente)
    nombres = set(FUNCIONES)
    alias = {}
    for n in ast.walk(arbol):
        if isinstance(n, ast.ImportFrom) and n.module == "cunadeitor":
            for a in n.names:
                if a.name in FUNCIONES:
                    alias[a.asname or a.name] = a.name
    literales, otras = set(), set()
    for n in ast.walk(arbol):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        nombre = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        real = alias.get(nombre, nombre if nombre in nombres else None)
        if real is None:
            continue
        a = n.args[0] if n.args else None
        if isinstance(a, ast.Constant) and isinstance(a.value, str):
            literales.add((real, a.value))
        else:
            otras.add((real, ast.unparse(a) if a else "(sin argumento)"))
    return literales, otras


class Cobertura(unittest.TestCase):
    def test_el_recorrido_reconoce_alias_atributos_y_no_literales(self):
        fuente = ("import cunadeitor\nfrom cunadeitor import call_tool as ct, read_resource\n"
                  "ct('a')\ncunadeitor.call_tool('b')\nread_resource('uri')\ncall_tool(x)\nct(f'{y}')\notra('c')\n")
        lit, otras = llamadas_en(fuente)
        self.assertEqual(lit, {("call_tool", "a"), ("call_tool", "b"), ("read_resource", "uri")})
        self.assertEqual(otras, {("call_tool", "x"), ("call_tool", "f'{y}'")})

    def test_todas_las_llamadas_del_repo_estan_en_el_contrato(self):
        herramientas, recursos, otras = set(), set(), set()
        for p in RAIZ.glob("*.py"):
            if p.name.startswith("test_") or p.name == "contrato.py":
                continue
            lit, no = llamadas_en(p.read_text(encoding="utf-8"))
            herramientas |= {v for f, v in lit if f == "call_tool"}
            recursos |= {v for f, v in lit if f == "read_resource"}
            otras |= {(p.name, f, e) for f, e in no}
        import cunadeitor
        herramientas |= set(cunadeitor.SNAPSHOT_TOOLS)
        self.assertIn("consultar_indicador", herramientas)
        self.assertIn("comovaespana://indicadores", recursos)
        en_tabla = {e["herramienta"] for e in C.CONTRATO if e["herramienta"]}
        self.assertEqual(herramientas - en_tabla, set())
        self.assertEqual(recursos - {e["recurso"] for e in C.CONTRATO if e["recurso"]}, set())
        self.assertEqual(otras - NO_LITERALES, set(), "una llamada con argumento no literal que no está en NO_LITERALES: añádela al contrato o a la lista con su motivo")
        self.assertEqual(NO_LITERALES - otras, set(), "NO_LITERALES tiene una excepción que ya no existe")

    def test_cada_tema_de_afondo_y_cada_llamada_esta_en_el_contrato(self):
        pedidas = {e["args"]["tema"] for e in C.CONTRATO if e["herramienta"] == "datos_a_fondo"}
        for t in afondo.TEMAS:
            for llamada in t["llamadas"]:
                self.assertIn(llamada, pedidas)
        self.assertIn("inflacion_por_hogar", pedidas)
        self.assertIn("mapa_de_la_inflacion", pedidas)

    def test_las_cuatro_calculadoras(self):
        self.assertEqual({e["args"]["calculo"] for e in C.CONTRATO if e["herramienta"] == "calculadoras" and isinstance(e["args"], dict)} | {"lo_que_ha_subido_la_vida"},
                         {"lo_que_ha_subido_la_vida", "sueldo_frente_a_precios", "cuota_hipoteca", "anos_de_sueldo_para_un_piso"})


DISP = {"seccion": "I. Disposiciones generales", "departamento": "MINISTERIO", "epigrafe": "Organización", "titulo": "Orden X", "identificador": "BOE-A-1", "enlace": "https://boe.es/"}
BOE = {"fecha": "2026-12-01", "total_disposiciones": 2, "por_seccion": [{"seccion": "I. Disposiciones generales", "disposiciones": 2}], "disposiciones": [DISP]}
CIFRAS = {"cifras": [{"n": 1, "cita": "c", "veredicto": "coincide", "veredicto_texto": "Coincide", "explicacion": "e", "enlace": "https://x.es/",
                      "nuestro_dato": {"texto": "10,18 %"}}, {"n": 2, "cita": "c2", "veredicto": "coincide", "veredicto_texto": "Coincide", "explicacion": "e2",
                                                             "enlace": "https://x.es/", "dato_actual": {"texto": "4,1 %"}}]}
DATOS = {"datos_actualizados": "2026-12-14T14:57:17.000Z",
         "control_de_calidad": {"recogida": {"ultima_descarga_completa": {"el": "14 de diciembre", "al_dia": True}, "titulares_recogidos": {"el": "14 de diciembre", "al_dia": True},
                                             "que_es": "q"}, "indicadores_que_no_estan_al_dia": 9, "datos_retenidos_ahora": 0}}
SUELDO = {"desde": "noviembre de 2019", "hasta": "noviembre de 2026", "poder_de_compra": "+3,9 %", "resultado": "r", "estado_del_ultimo_ipc": "avance", "aviso": "a"}
GOBIERNO = {"situacion": "s", "legislatura": {"presidente_nombrado": None}, "presidente": None,
            "vicepresidentes_y_ministros": [{"nombre": "n", "cargo": "c", "partido": "p"}]}


def entrada_de(herramienta, **args):
    for e in C.CONTRATO:
        if e["herramienta"] == herramienta and isinstance(e["args"], dict) and all(e["args"].get(k) == v for k, v in args.items()):
            return e
    raise KeyError((herramienta, args))


def sin(muestra, ruta):
    """Copia de la muestra sin la clave ruta («a.b.0.c»; los números indexan listas)."""
    r = json.loads(json.dumps(muestra))
    x = r
    *camino, ultima = ruta.split(".")
    for k in camino:
        x = x[int(k)] if k.isdigit() else x[k]
    del x[ultima]
    return r


class ClavesObligatorias(unittest.TestCase):
    """Lo que un script lee con .get() y deja una página vacía o con «None» si falta es parte del contrato."""

    def estado(self, e, respuesta):
        rpc = servidor([herramienta(e["herramienta"], tuple(e["args"]))], {e["herramienta"]: contenido(respuesta)})
        return C.probar(e, rpc, None, {}, [0], lambda s: None)

    def casos(self, e, muestra, quitar, siguen_bien=()):
        self.assertEqual(self.estado(e, muestra)[0], "bien", e["herramienta"])
        for ruta in quitar:
            estado, detalle = self.estado(e, sin(muestra, ruta))
            self.assertEqual(estado, "roto", ruta)
            self.assertIn(ruta.split(".")[-1], detalle)
        for ruta in siguen_bien:
            self.assertEqual(self.estado(e, sin(muestra, ruta))[0], "bien", ruta)

    def test_boe_de_hoy(self):
        e = entrada_de("en_directo", tipo="boe_de_hoy", limite=5)
        self.casos(e, BOE, ["por_seccion", "total_disposiciones", "disposiciones.0.titulo", "disposiciones.0.identificador", "disposiciones.0.departamento",
                            "disposiciones.0.enlace", "disposiciones.0.seccion", "disposiciones.0.epigrafe", "por_seccion.0.disposiciones"])

    def test_boe_nombramientos(self):
        e = entrada_de("en_directo", consulta="nombramientos")
        self.casos(e, {**BOE, "encontradas": 17}, ["encontradas", "por_seccion", "disposiciones.0.titulo"])

    def test_comprobar_cifras(self):
        e = entrada_de("comprobar_cifras")
        self.casos(e, CIFRAS, ["cifras.0.cita", "cifras.0.veredicto", "cifras.0.explicacion", "cifras.0.enlace", "cifras.0.veredicto_texto", "cifras.0.nuestro_dato",
                               "cifras.1.dato_actual"])

    def test_sobre_los_datos(self):
        e = entrada_de("sobre_los_datos")
        r = "control_de_calidad.recogida."
        self.casos(e, DATOS, [r + "ultima_descarga_completa.el", r + "ultima_descarga_completa.al_dia", r + "titulares_recogidos.el", r + "titulares_recogidos.al_dia",
                              r + "que_es", "control_de_calidad.indicadores_que_no_estan_al_dia", "control_de_calidad.datos_retenidos_ahora", "datos_actualizados"])

    def test_sueldo_frente_a_precios(self):
        e = entrada_de("calculadoras", calculo="sueldo_frente_a_precios")
        self.casos(e, SUELDO, ["poder_de_compra", "resultado"], siguen_bien=["aviso", "estado_del_ultimo_ipc"])  # ambos solo vienen con un IPC de avance

    def test_gobierno_presidente_nombrado_debe_estar_aunque_sea_null(self):
        self.casos(entrada_de("gobierno"), GOBIERNO, ["legislatura.presidente_nombrado", "presidente", "vicepresidentes_y_ministros.0.cargo"])

    def test_null_en_una_clave_obligatoria_es_roto(self):
        e = entrada_de("calculadoras", calculo="sueldo_frente_a_precios")
        self.assertEqual(self.estado(e, {**SUELDO, "resultado": None})[0], "roto")


if __name__ == "__main__":
    unittest.main()
