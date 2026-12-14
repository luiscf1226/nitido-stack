#!/usr/bin/env python3
"""Compila Nítido (stdin) a un prompt (stdout). Errores y avisos van a stderr."""
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
LISTAS = {"contexto", "hecho", "no", "supongo", "pregunta"}
UNICOS = {"tipo", "meta", "cierre", "permiso", "para", "idioma"}
CIERRES = {"respuesta", "cambio", "pr", "merge"}

# tipo: (stack, skill, playbook, cierre por defecto, método es, método en)
TIPOS = {
    "tarea": (None, None, None, None, "", ""),
    "pregunta": ("pstack", "how", None, "respuesta",
        "Lee el código antes de responder y cita archivo y línea.",
        "Read the code before answering and cite file and line."),
    "cambio": ("tstack", "full-send", None, "cambio",
        "Haz el cambio más pequeño que funcione y pruébalo corriendo el código.",
        "Make the smallest change that works and prove it by running the code."),
    "bug": ("pstack", "poteto-mode", "bug-fix", "cambio",
        "Reproduce el fallo antes de tocar código. Encuentra la causa, haz el cambio más pequeño que la arregle y repite la misma reproducción para probarlo.",
        "Reproduce the failure before touching code. Find the cause, make the smallest change that fixes it, and rerun the same reproduction to prove it."),
    "feature": ("pstack", "poteto-mode", "feature", "cambio",
        "Lee cómo funciona hoy esa parte, define primero la forma de los datos y construye en pasos que se puedan probar. Al final corre la app y úsala.",
        "Read how that area works today, define the data shape first, and build in steps you can test. At the end, run the app and use it."),
    "perf": ("pstack", "poteto-mode", "perf-issue", "cambio",
        "Mide antes de cambiar nada. Ataca lo que más tarda y mide igual después. Dame los dos números.",
        "Measure before changing anything. Fix what takes longest and measure the same way after. Give me both numbers."),
    "migracion": ("pstack", "figure-it-out", None, "cambio",
        "Divide el trabajo en fases que se puedan probar por separado y no pases a la siguiente sin prueba. Lleva un registro de las decisiones.",
        "Split the work into phases that can be tested separately and do not move on without proof. Keep a log of decisions."),
    "lote": ("pstack", "poteto-mode", "autopilot-stack", "cambio",
        "Trata cada tarea por separado: una rama, un cambio y una prueba por cada una. Si una se bloquea, sigue con las demás.",
        "Handle each task separately: one branch, one change and one proof each. If one blocks, continue with the rest."),
    "revision": ("tstack", "sol-loop", None, "respuesta",
        "Busca errores reales, no gustos. Por cada hallazgo da archivo, línea, cómo falla y qué tan grave es.",
        "Look for real bugs, not taste. For each finding give file, line, how it fails and how serious it is."),
    "rebase": ("tstack", "modernize", None, "pr",
        "Comprueba primero si el PR todavía hace falta. Ponlo al día con la rama principal, conserva su intención y vuelve a probarlo.",
        "First check whether the PR is still needed. Bring it up to date with the main branch, keep its intent and test it again."),
    "relevo": ("tstack", "takeover", None, "pr",
        "Lee el PR, sus comentarios y lo que ya se probó antes de cambiar algo. Termina lo que falta sin rehacer lo que sirve.",
        "Read the PR, its comments and what was already tested before changing anything. Finish what is missing without redoing what works."),
    "vigilar": ("tstack", "babysit-pr", None, "pr",
        "Revisa CI y comentarios. Arregla los fallos reales y responde con una razón los que no lo sean.",
        "Check CI and comments. Fix real failures and answer the others with a reason."),
    "continuar": ("pstack", "poteto-mode", "session-pickup", "cambio",
        "Averigua qué quedó hecho y qué está probado antes de seguir. No repitas trabajo terminado.",
        "Find out what is done and what is proven before continuing. Do not repeat finished work."),
}
SOBRE_PR = {"rebase", "relevo", "vigilar"}

TEXTO = {
    "es": {
        "contexto": "Contexto", "hecho": "Listo cuando", "no": "Límites",
        "supongo": "Supuestos (si la evidencia contradice alguno, dímelo)",
        "pregunta": "Antes de empezar, pregúntame", "como": "Cómo trabajar",
        "ruta": "Sigue la skill `stack-router`. Ruta prevista: {}. Si al mirar el código encaja mejor otra, úsala y dilo en una línea.",
        "respuesta": "Solo responde. No cambies archivos.",
        "cambio": "Termina con el cambio hecho y probado. No abras un PR ni hagas merge.",
        "pr": "Deja el PR probado, revisado y con CI en verde, listo para que yo haga el merge. No hagas merge.",
        "merge": "Tienes permiso para hacer merge cuando el cambio esté probado, revisado y con CI en verde.",
    },
    "en": {
        "contexto": "Context", "hecho": "Done when", "no": "Limits",
        "supongo": "Assumptions (tell me if the evidence contradicts one)",
        "pregunta": "Before you start, ask me", "como": "How to work",
        "ruta": "Follow the `stack-router` skill. Expected route: {}. If the code shows another one fits better, use it and say so in one line.",
        "respuesta": "Only answer. Do not change files.",
        "cambio": "Finish with the change made and proven. Do not open a PR or merge.",
        "pr": "Leave the PR tested, reviewed and with green CI, ready for me to merge. Do not merge.",
        "merge": "You have permission to merge once the change is tested, reviewed and CI is green.",
    },
}

DATO = re.compile(
    r"https?://[^\s<>\"')\]]+"
    r"|[\w.+-]+@[\w-]+\.[\w.-]+"
    r"|\[(?:Pasted text|Image) #\d+[^\]]*\]"
    r"|(?<![\w/])(?:~|\.{1,2})?/[\w.@-]+(?:/[\w.@-]+)*"
    r"|\b[\w-]+(?:/[\w.-]+)*\.(?:tsx?|jsx?|mjs|py|cs|go|rs|java|php|rb|sql|json|ya?ml|toml|md|html?|css|sh|pdf|docx?|xlsx?|csv|pptx?|png|jpe?g|mp4|zip)\b"
    r"|#\d+"
    r"|\d[\d.,:]*\d%?|\d%"
)


def datos(texto):
    return {d.rstrip(".,;:").lower() for d in DATO.findall(texto)}


def leer(fuente):
    campos, errores, ultimo = {}, [], None
    lineas = fuente.splitlines()
    for n, linea in enumerate(lineas, 1):
        if not linea.strip():
            continue
        if linea[0] in " \t" and ultimo:
            campos[ultimo][-1] += "\n  " + linea.strip()
            continue
        campo, sep, valor = linea.partition(":")
        campo, valor = campo.strip().lower(), valor.strip()
        if sep and campo == "crudo":
            campos["crudo"] = ["\n".join([valor, *lineas[n:]]).strip()]
            break
        if not sep or campo not in LISTAS | UNICOS:
            errores.append(f"línea {n}: campo desconocido: {linea.strip()[:60]}")
            ultimo = None
            continue
        if not valor:
            errores.append(f"línea {n}: `{campo}` está vacío")
        if campo in UNICOS and campo in campos:
            errores.append(f"línea {n}: `{campo}` va una sola vez")
        campos.setdefault(campo, []).append(valor)
        ultimo = campo
    return campos, errores


def revisar(c, a_mano):
    errores, avisos = [], []
    uno = lambda k: c.get(k, [""])[0]
    tipo, cierre, crudo = uno("tipo"), uno("cierre"), uno("crudo")
    for k in ("tipo", "meta", "hecho"):
        if k not in c:
            errores.append(f"falta `{k}`")
    if tipo and tipo not in TIPOS:
        errores.append(f"`tipo: {tipo}` no existe. Usa: {', '.join(TIPOS)}")
    if cierre and cierre not in CIERRES:
        errores.append(f"`cierre: {cierre}` no existe. Usa: {', '.join(sorted(CIERRES))}")
    if cierre and tipo == "tarea":
        errores.append("`cierre` es solo para tipos con código")
    if uno("para") not in ("", "t3", "web"):
        errores.append("`para` debe ser t3 o web")
    if uno("idioma") not in ("", *TEXTO):
        errores.append("`idioma` debe ser es o en")
    for k, tope in (("hecho", 5), ("pregunta", 2)):
        if len(c.get(k, [])) > tope:
            errores.append(f"`{k}` admite máximo {tope}")
    if a_mano:
        return errores, avisos
    if not crudo:
        return errores + ["falta `crudo` con el prompt original (usa --a-mano si el usuario escribió el Nítido)"], avisos

    plano = lambda t: " ".join(t.lower().split())
    permiso = plano(uno("permiso"))
    if permiso and permiso not in plano(crudo):
        errores.append("`permiso` no es una cita literal de `crudo`")
    elif permiso:
        previas = plano(crudo).split(permiso)[0].split()[-2:]
        if re.search(r"\b(?:no|sin|nunca|don'?t|not|never|without)\b", " ".join([*previas, permiso])):
            errores.append("`permiso` cita una negación: el usuario no lo autorizó")
    if cierre == "merge" and not re.search(r"full send|\bmerge\b|\bmerg[eé]a(?:r\w*|lo|la)?\b|\bfusi[oó]n\w*", permiso):
        errores.append("`cierre: merge` necesita en `permiso` las palabras del usuario que piden el merge")
    if cierre == "pr" and not permiso and tipo not in SOBRE_PR:
        errores.append("`cierre: pr` necesita `permiso` con las palabras del usuario que piden el PR")

    cuerpo = lambda *ks: "\n".join(v for k in ks for v in c.get(k, []))
    originales, supuestos = datos(crudo), datos(cuerpo("supongo"))
    afirmados = datos(cuerpo("meta", "contexto", "hecho", "no"))
    for d in sorted(afirmados - originales - supuestos):
        errores.append(f"`{d}` no está en el original: muévelo a `supongo` o quítalo")
    for d in sorted(originales - afirmados - supuestos - datos(cuerpo("pregunta"))):
        avisos.append(f"dato perdido del original: {d}")
    return errores, avisos


def compilar(c):
    uno = lambda k, d="": c.get(k, [d])[0]
    tipo = uno("tipo")
    stack, skill, playbook, cierre, es, en = TIPOS[tipo]
    cierre = uno("cierre", cierre)
    idioma = uno("idioma", "es")
    para = uno("para") or ("t3" if (SKILLS / "stack-router/SKILL.md").exists() else "web")
    t = TEXTO[idioma]
    partes = [uno("meta")]
    for k in ("contexto", "hecho", "no", "supongo", "pregunta"):
        if k in c:
            partes.append(f"{t[k]}:\n" + "\n".join(f"- {v}" for v in c[k]))
    if stack:
        if para == "t3":
            if tipo == "lote" and cierre == "merge":
                playbook = "autopilot-full"
            ruta = f"{stack}, `{skill}`" + (f", playbook `{playbook}`" if playbook else "")
            if tipo == "cambio":
                ruta = f"{stack}, " + ("sección Proof de `full-send`" if idioma == "es" else "the Proof section of `full-send`")
            metodo = t["ruta"].format(ruta)
        else:
            metodo = es if idioma == "es" else en
        frase = {"pr": "Full stop. ", "merge": "Full send. "}.get(cierre, "") if para == "t3" else ""
        if tipo in SOBRE_PR and cierre == "pr":
            frase = ""
        partes.append(f"{t['como']}:\n- {metodo}\n- {frase}{t[cierre]}")
    return "\n\n".join(partes)


def main():
    a_mano = "--a-mano" in sys.argv[1:]
    campos, errores = leer(sys.stdin.read())
    mas, avisos = revisar(campos, a_mano)
    errores += mas
    for e in errores:
        print(f"error: {e}", file=sys.stderr)
    for a in avisos:
        print(f"aviso: {a}", file=sys.stderr)
    if errores:
        return 1
    print(compilar(campos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
