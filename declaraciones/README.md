# Declaraciones

Un archivo `AAAA-MM-DD-persona-tema.json` por declaración:

```json
{
  "persona": "Nombre de quien lo dice",
  "fecha": "AAAA-MM-DD",
  "fuente": "https://enlace-al-video-o-articulo",
  "texto": "La frase completa, literal",
  "cifras": [
    {"cita": "trozo literal con la cifra", "dato": "tasa de paro", "valor": 10, "unidad": "%",
     "tipo": "nivel", "matiz": "menos_de"}
  ],
  "afirmaciones": [
    {"tipo": "votacion", "cita": "el PP votó en contra del decreto 27/2026", "consulta": "27/2026",
     "grupo": "PP", "voto": "no"},
    {"tipo": "ley", "cita": "ese decreto cambia la ley de alquileres", "ley": "Real Decreto-ley 29/2026",
     "veredicto": "coincide", "explicacion": "Modifica la Ley 29/1994, de Arrendamientos Urbanos."}
  ]
}
```

`cifras` sigue el esquema de la tool `comprobar_cifras` del MCP: una entrada por cifra, con `tipo` (`nivel`/`variacion`/`otra`), `matiz` (`exacta`/`mas_de`/`menos_de`/`aproximada`) y, si aplica, `periodo`, `lugar`, `sentido`, `desde`.
`afirmaciones` (opcional) cubre lo que no son cifras:
- `votacion`: se busca con `buscar_votaciones` (`consulta` y, si hace falta, `desde`, `hasta`, `tipo_votacion` y `resultado`) y se compara el voto del `grupo` con `voto` (`sí`/`no`/`abstención`). Si la búsqueda encuentra más de una votación, sale "no comprobable".
- `ley`: se guarda como evidencia lo que devuelve `consultar_ley`. El `veredicto` y la `explicacion` los escribe quien revisa, después de leer esa evidencia; mientras tanto la afirmación sale "pendiente de revisar".

En cualquier afirmación, `veredicto` y `explicacion` sustituyen a los calculados.

Las cifras `no_comprobable` (no hay datos archivados de esa fecha) se contrastan, de forma orientativa, con el dato de hoy. Esto vale para los niveles y también para las variaciones de España, si `desde` es un periodo ("2019", "2019-T1") o "hace N años".

Luego: `python3 verificar.py`. El resultado se guarda en `resultados/` y no se vuelve a pedir.
