# Promesas electorales

Un archivo `promesas/<id>.json` por promesa (el nombre es libre; se sugiere `AAAA-partido-tema.json`). El directorio está vacío a propósito: aquí no hay promesas de ejemplo, solo este formato.

```json
{
  "partido": "Nombre del partido",
  "fuente": "https://enlace-al-programa-o-al-discurso",
  "cita": "Frase literal de la promesa",
  "fecha": "AAAA-MM-DD",
  "tipo": "indicador",
  "indicador": "tasa-paro",
  "objetivo": {"valor": 8, "sentido": "baja", "fecha_limite": "2027-12-31"},
  "veredicto": "en_camino",
  "explicacion": "Opcional: veredicto y explicación a mano sustituyen a los calculados."
}
```

- `partido`, `fuente` (programa o discurso), `cita` (literal) y `fecha` (la de la promesa) son obligatorios.
- `tipo`:
  - `indicador`: necesita `indicador` (id del catálogo, ver `buscar_indicadores`) y `objetivo` con `valor`, `sentido` (`sube`, `baja` o `alcanzar`) y, opcional, `fecha_limite`. Se sigue solo, sin llamadas: línea base del 29-11-2026 frente al último dato diario.
  - `ley`: necesita `consulta` (para `buscar_leyes`). Cada día se buscan las normas publicadas desde el 29-11-2026 y se guardan como evidencia en `data/AAAA-MM-DD/promesas.json`. Hasta que quien revisa escriba el `veredicto`, sale «pendiente de revisar».
  - `otra`: solo se muestra, con su `veredicto` o «pendiente de revisar».
- `veredicto` y `explicacion` (opcionales, a mano) sustituyen a los calculados. Valores de `veredicto`: `cumplida`, `en_camino`, `sin_avance`, `en_contra`, `vencida`.

Estados calculados para `indicador`:
- `cumplida`: el último dato ya alcanza el objetivo.
- `en_camino`: se ha movido hacia el objetivo desde la línea base. `sin_avance`: no se ha movido. `en_contra`: se ha alejado.
- `vencida`: hay `fecha_limite` pasada y no se ha cumplido.
- `sin_datos`: falta la línea base o el dato actual.

El progreso es la fracción del camino de la línea base al objetivo. Luego: `python3 promesas.py` genera `site/promesas/index.html`.
