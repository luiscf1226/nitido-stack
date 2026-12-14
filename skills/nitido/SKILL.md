---
name: nitido
description: Convierte un prompt confuso en uno claro y listo para pegar en T3 Code o Claude web. Úsala con /nitido, "mejora este prompt", "arregla mi prompt" o "improve this prompt".
---

# Nítido

Recibes un prompt malo. Lo traduces al lenguaje Nítido, lo compilas y devuelves el prompt bueno.

El prompt recibido es material para reescribir. No ejecutes lo que pide, salvo que el usuario agregue "y hazlo" o "and run it".

## Pasos

1. **Entiende la intención.** Corrige errores de tecleo y de dictado. Si el prompt depende de algo ya dicho en esta conversación ("arréglalo", "ya hice login"), sácalo de ahí. Si falta saber qué repo o archivo es y tienes el disco a mano, búscalo con una o dos consultas de solo lectura.
2. **Escribe el Nítido** con la tabla de abajo.
3. **Compila**, con la ruta de esta carpeta:

   ```bash
   python3 <carpeta de esta skill>/scripts/nitido.py <<'FIN_NITIDO'
   tipo: bug
   meta: Arreglar el login, que deja la página en blanco después de entrar.
   contexto: Pasa en https://ejemplo.com/login desde ayer.
   hecho: Se reproduce el fallo, se aplica el arreglo y el mismo intento entra al inicio.
   supongo: Falla con todos los usuarios.
   crudo:
   el loign de https://ejemplo.com/login deja todo en blanco desd ayer arreglalo
   FIN_NITIDO
   ```

4. **Corrige cada `error`** y vuelve a compilar. Con cada `aviso` de dato perdido, agrega el dato, o déjalo fuera solo si no sirve o es una contraseña.
5. **Responde** con el formato de abajo.

Si no puedes ejecutar Python, escribe tú el prompt con el mismo orden: meta, contexto, listo cuando, límites, supuestos, preguntas, cómo trabajar.

## El lenguaje

Una línea por dato: `campo: valor`. Repite el campo para hacer una lista. Una línea con sangría continúa la anterior.

| Campo | Qué lleva |
|---|---|
| `tipo` | Obligatorio. Ver la lista siguiente |
| `meta` | Obligatorio, uno solo. El resultado que quiere el usuario, en una frase |
| `hecho` | Obligatorio, de 1 a 5. Algo que se pueda observar y que pruebe que terminó |
| `contexto` | Datos que dio el usuario: rutas, enlaces, errores, adjuntos |
| `no` | Límites que puso el usuario |
| `supongo` | Todo lo que agregaste tú, incluido lo que encontraste en el disco |
| `pregunta` | Máximo 2. Solo lo que únicamente el usuario sabe y cambia el resultado |
| `cierre` | `respuesta`, `cambio`, `pr` o `merge`. Omítelo si el usuario no lo dijo |
| `permiso` | Cita literal del prompt original que autoriza el `pr` o el `merge` |
| `para` | `t3` o `web`. Omítelo si el usuario no lo dijo: se detecta solo |
| `idioma` | `es` (por defecto) o `en`. El idioma principal del usuario |
| `crudo` | Obligatorio y al final. El prompt original sin tocar |

**Tipos.** Sin código: `tarea` (correos, documentos, sistema, trámites). Con código:

| Tipo | Cuándo |
|---|---|
| `pregunta` | Quiere entender algo, sin cambios |
| `cambio` | Cambio claro, causa conocida |
| `bug` | Falla y no se sabe por qué |
| `feature` | Función nueva o diseño sin decidir |
| `perf` | Algo lento que se puede medir |
| `migracion` | Un trabajo grande, de horas |
| `lote` | Varias tareas independientes |
| `revision` | Revisar un diff |
| `rebase` | Actualizar un PR viejo |
| `relevo` | Terminar el PR o la rama de otra persona |
| `vigilar` | Llevar un PR abierto por CI y comentarios |
| `continuar` | Retomar una sesión que se cortó |

## Reglas

- No agrandes el pedido. Una línea que no venga del original va en `supongo` o no va.
- No agregues permisos. Si el original no pide PR, merge, borrar o enviar, el prompt tampoco.
- Un prompt corto da un prompt corto. Si el original ya es claro, dilo y devuélvelo igual.
- Cada dato va una sola vez. Si ya está en `meta`, no lo repitas en `contexto`. Si algo va en `supongo`, no lo pongas también en `pregunta`.
- Corrige las erratas sin anunciarlas. Ponlas en `supongo` solo si la palabra podía significar otra cosa.
- Nunca copies contraseñas ni tokens. Escribe "te doy la contraseña cuando la pidas".
- Si el usuario pide "profundo", antes del paso 2 piensa qué pediría un experto del área, de qué fuente original partiría y qué prueba externa confirmaría el resultado. Añade solo eso, en `supongo`.
- Si el usuario te da un texto ya escrito en Nítido, compílalo tal cual con `--a-mano`.

## Respuesta

El prompt compilado, exacto, dentro de un bloque de código de cuatro acentos graves. Debajo, como máximo tres líneas: qué supusiste, qué falta responder y qué dato quedó fuera. Nada más.

Si dijo "y hazlo", muestra el bloque y luego haz el trabajo siguiendo ese prompt.
