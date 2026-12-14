# nitido-stack

Un solo plugin de Claude con tres cosas:

- **Nítido**: convierte un prompt confuso en uno claro.
- **pstack**: entender, diseñar y verificar (`poteto-mode`, `how`, `why`, `architect` y más).
- **tstack**: revisar, abrir el PR y hacer merge (`full-stop`, `full-send`, `sol-loop`, `babysit-pr` y más).

`stack-router` elige entre pstack y tstack según la tarea.

## Instalar en Claude Code web

1. Abre https://claude.ai/plugins y pulsa **Add**, luego **Add marketplace**.
2. Elige **Add from a repository** y pega `https://github.com/luiscf1226/nitido-stack`.
3. Si lo pide, conecta GitHub y dale acceso a este repo a la app de Claude.
4. Instala `nitido-stack` y abre una sesión nueva en https://claude.ai/code.

## Usar

- `/nitido-stack:nitido <tu prompt>` o "mejora este prompt: ...". Agrega "y hazlo" para que además haga el trabajo.
- `/nitido-stack:poteto-mode <tarea>` para trabajar con pstack.
- "full stop" deja el PR listo. "full send" también hace el merge.

## Origen

Son copias, algunas de una versión anterior a la actual, de [pstack](https://github.com/cursor/plugins/tree/main/pstack) (Lauren Tan, MIT) y [tstack](https://github.com/t3dotgg/tstack) (Theo Browne, MIT). Las licencias están en `licenses/`. `nitido` y `stack-router` son propias.
