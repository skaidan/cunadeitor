# Cuñadeitor

Informes y verificación de declaraciones con el MCP de https://comovaespana.es/mcp (CC BY 4.0). Python sin dependencias. Estado y decisiones: [PLAN.md](PLAN.md).

- Tests: `python3 -m unittest test_cunadeitor test_verificar test_legislatura`.
- Despliegue: GitHub Actions + Pages ([.github/workflows/diario.yml](.github/workflows/diario.yml)); la web está en https://skaidan.github.io/cunadeitor/, así que los enlaces internos deben ser relativos. Actions hace commit de `data/` cada día: haz `git pull --rebase` antes de trabajar.
- Llamar al MCP desde Python: `from cunadeitor import call_tool, read_resource; call_tool("tool", {...})`.
- Informe de la legislatura: `python3 legislatura.py` (incremental e idempotente; genera `site/legislatura/`; la primera vez tarda varios minutos). Fija datos en `data/legislatura/` y guarda cada día `data/AAAA-MM-DD/`.

## Cómo se trabaja en este repo

- **Opus (la sesión principal) orquesta y planifica.** Decide qué hacer y escribe un plan concreto (archivos, funciones, tests), pero no escribe el código.
- **`coder` (Sonnet, [.claude/agents/coder.md](.claude/agents/coder.md)) escribe el código** según ese plan.
- **`Explore` (Haiku, [.claude/agents/Explore.md](.claude/agents/Explore.md)) revisa en solo lectura** cada cambio de `coder`. Si encuentra algo, vuelve a `coder` con los fallos; el cambio no se da por hecho hasta que la revisión sale limpia y los tests pasan.
- Herramientas instaladas: **graphify** (ver abajo), **mempalace** (ala `cunadeitor`; para decisiones pasadas, `mempalace search "..."` o la skill `mempalace-recall`) y el plugin **caveman** (se activa con "caveman" y se apaga con "stop caveman").

## Cuando te pegan una declaración para verificar

1. **Crea `declaraciones/AAAA-MM-DD-persona-tema.json`**, con el formato de [declaraciones/README.md](declaraciones/README.md). `fecha` es la fecha en que se dijo, no la de hoy. `texto` es la frase literal y `fuente` es el enlace si lo hay. Si falta la persona o la fecha, pregúntalas: sin ellas el cotejo no vale.
2. **Cifras de indicadores → `cifras`**: una entrada por cifra, con su `cita` literal.
   - `tipo`: `nivel` para "el paro está en el 10 %" y `variacion` para "ha subido un 20 %" (con `sentido` y `desde`, por ejemplo "hace un año" o "2019").
   - `matiz`: "más de" → `mas_de`, "menos de" o "por debajo" → `menos_de`, "unos" o "casi" → `aproximada`, y si no se matiza, `exacta`.
   - `unidad` tal como se dice ("millones de personas", "mil millones de euros", "%" o "puntos").
   - `lugar` (y `tipo_lugar`) si no es España.
   - Si no sabes qué indicador es, búscalo con `buscar_indicadores`.
3. **Votaciones → `afirmaciones`** con `tipo: "votacion"`, `grupo` (la sigla), `voto` (`sí`/`no`/`abstención`) y una `consulta` que encuentre **una sola** votación. Usa el número de la norma ("27/2026") o acota con `desde`/`hasta`/`tipo_votacion`. Si hay varias, sale "no comprobable".
4. **Qué dice una ley → `afirmaciones`** con `tipo: "ley"` y `ley` (número o id del BOE).
5. **Ejecuta `python3 verificar.py`.** Para las leyes, lee la evidencia que ha quedado en `resultados/<archivo>.json` (`modifica`, `materias`, `estado`, y el texto del BOE si hace falta). Después escribe en la afirmación de la declaración su `veredicto` (`coincide`/`no_coincide`/`no_comprobable`) y una `explicacion` que se pueda comprobar. Vuelve a ejecutar el script para regenerar el HTML.
6. Las opiniones y predicciones ("esto va a hundir la economía") no se comprueban: déjalas fuera.

`resultados/` no se regenera: es el cotejo con los datos de esa fecha. Si una declaración sale mal, corrige el JSON, borra solo su resultado y vuelve a ejecutar el script.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
