# Plan de Cuñadeitor

## 1. Qué ofrece `https://comovaespana.es/mcp` (explorado el 10-12-2026)

- MCP por HTTP (streamable, respuestas SSE), **sin autenticación** y sin sesión: basta con hacer `POST` de JSON-RPC.
- **49 tools**, 2 resources (`comovaespana://guia`, `comovaespana://indicadores`) y varios prompts.
- Tools útiles para informes periódicos:
  - `resumen_de_espana`, `ultimos_datos`, `proximas_publicaciones`: el núcleo de un informe diario o semanal.
  - `consultar_indicador`, `comparar_territorios`, `informe_de_lugar`, `consultar_territorio`: informes temáticos o por lugar.
  - `encuestas_electorales`, `barometro_cis`, `buscar_votaciones`, `en_directo` (BOE del día): política.
  - `consultar_ine`, `consultar_eurostat`, `consultar_bde`: datos crudos de las fuentes originales.
- Datos: 551 indicadores. Se descargan cada noche, y los que tienen hora de publicación, a los pocos minutos de salir. Licencia **CC BY 4.0**: se pueden reutilizar citando la fuente.

## 2. Informes

Un script (Python, sin dependencias) que llama a las tools y genera Markdown/HTML estático:

- **Diario**: `ultimos_datos` + `proximas_publicaciones`.
- **Semanal**: `resumen_de_espana` + la evolución de los indicadores que elijamos.

Se ejecuta por cron después de la descarga nocturna del sitio (por ejemplo, a las 08:00).

## 3. Mirror: recomendación

`robots.txt` lo permite todo (`Allow: /`), y los sitemaps tienen unas 13.000 URL (4.972 municipios y 8.192 informes).

**Recomiendo no hacer un mirror del HTML.** Duplica una web que ya funciona, no añade datos y sería un uso de su servidor poco amable. En su lugar propongo un **mirror de datos**: guardar cada noche en el repo, como JSON, las respuestas de las tools clave (catálogo de indicadores y resumen). Así tenemos un **histórico propio** que el sitio no ofrece y, con git, podemos ver qué ha cambiado de un día a otro.

## 4. Despliegue: Amplify o Oracle

| | AWS Amplify | Oracle Always Free |
|---|---|---|
| ¿Gratis para siempre? | **No para cuentas nuevas**: desde julio de 2025, el plan gratuito de AWS funciona con créditos que caducan a los 6 meses. Las cuentas antiguas tenían 12 meses. | **Sí**, sin fecha de caducidad |
| Cron para los informes | Habría que montar EventBridge + Lambda aparte | Cron normal en la VM |
| Mantenimiento | Ninguno (hosting gestionado) | Hay que mantener la VM (actualizaciones, servidor web) |
| Riesgo | Que se acaben los créditos o el periodo gratuito y empiece a cobrar | Oracle **recupera las VM inactivas** (uso de CPU muy bajo durante 7 días). Si la cuenta pasa a pago por uso, algo mal configurado sí cobraría. |

**Recomendación: Oracle Always Free.** Es el único de los dos que sigue siendo gratis indefinidamente, y una sola VM ARM con cron + Caddy sirviendo los HTML estáticos lo resuelve todo.

## 5. Vigilancia de que sigue saliendo gratis

**Oracle**
1. Mantener la cuenta en **Free Tier** (no pasarla a pago por uso). Así, por diseño, no puede cobrar nada.
2. Crear un presupuesto de 1 € con alerta por email (Billing → Budgets).
3. Un script semanal (cron + OCI CLI) que liste los recursos y avise si alguno no es Always Free (por ejemplo, una VM que no sea `VM.Standard.A1.Flex`/`E2.1.Micro`, o más de 200 GB de disco).

**AWS (si se elige Amplify)**
1. AWS Budgets a 0,01 $ con alerta.
2. Alertas de uso del Free Tier activadas (Billing preferences).
3. Un script que consulte `aws ce get-cost-and-usage` y falle si el gasto del mes es mayor que 0.

## 6. Estado

- [x] Plataforma: **Oracle Always Free** (decidido el 10-12-2026).
- [x] `cunadeitor.py`: informe diario (`site/`) + snapshot de datos (`data/AAAA-MM-DD/`). Tests: `python3 -m unittest test_cunadeitor`.
- [x] `deploy/setup.sh`: Caddy + cron diario a las 10:00 (hora de Madrid) en la VM.
- [x] `deploy/check_free.py`: falla si hay recursos fuera de Always Free. Tests en `deploy/`.
- [ ] Crear la cuenta de Oracle (Free Tier) y la VM `VM.Standard.A1.Flex` con Ubuntu 24.04.
- [ ] Presupuesto de 1 € con alerta (Billing → Budgets).
- [ ] Elegir temas para informes adicionales.
- [ ] Copia de `data/` fuera de la VM (deploy key + `git push`, o similar).

## 7. Verificación de declaraciones

El MCP tiene `comprobar_cifras`: coteja cifras con el dato publicado **en la fecha de la declaración**. Limitaciones que cubrimos desde el repo:

- [x] No guarda quién lo dice → `declaraciones/*.json` con persona, fecha y fuente; índice por persona en `site/verificaciones/`.
- [x] "No comprobable" si no hay edición archivada de esa fecha → contraste **orientativo** con el dato actual (`contraste_actual`).
- [x] Resultados fijados en `resultados/` (no se vuelven a pedir: el cotejo es con los datos de esa fecha).
- [x] Necesita las cifras ya extraídas → la extracción la hace Claude en la sesión, siguiendo [CLAUDE.md](CLAUDE.md).
- [x] Solo comprueba cifras de indicadores → `afirmaciones`: votaciones (veredicto automático con `buscar_votaciones`) y leyes (evidencia de `consultar_ley`; el veredicto lo fija quien revisa).
- [x] Contraste orientativo también para variaciones (con `consultar_indicador` y `desde`) y unidades "mil", "mil millones", "billones" y singulares, escalando también el dato oficial.
- [ ] Variaciones de lugares distintos de España en el contraste orientativo (`consultar_indicador` solo da la serie nacional).
