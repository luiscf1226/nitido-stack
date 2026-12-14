import subprocess
import sys
import unittest
from pathlib import Path

import nitido

BASE = "tipo: {t}\nmeta: Arreglar el login\nhecho: Entra al inicio\n{x}crudo:\n{c}"


def correr(t="bug", x="", c="arregla el loign", *flags):
    p = subprocess.run([sys.executable, Path(__file__).with_name("nitido.py"), *flags],
                       input=BASE.format(t=t, x=x, c=c), capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class Nitido(unittest.TestCase):
    def test_todos_los_tipos_compilan_en_ambos_destinos_e_idiomas(self):
        for t in nitido.TIPOS:
            for para in ("t3", "web"):
                for idioma in ("es", "en"):
                    cod, out, err = correr(t, f"para: {para}\nidioma: {idioma}\n")
                    self.assertEqual(cod, 0, err)
                    self.assertEqual("stack-router" in out, para == "t3" and t != "tarea")

    @unittest.skipUnless((nitido.SKILLS / "stack-router").exists(), "sin pstack/tstack")
    def test_las_rutas_existen_en_disco(self):
        for stack, skill, playbook, *_ in nitido.TIPOS.values():
            if skill:
                self.assertTrue((nitido.SKILLS / skill / "SKILL.md").exists(), skill)
            if playbook:
                self.assertTrue((nitido.SKILLS / skill / "playbooks" / f"{playbook}.md").exists(), playbook)
        self.assertTrue((nitido.SKILLS / "poteto-mode/playbooks/autopilot-full.md").exists())

    def test_merge_exige_palabras_del_usuario(self):
        self.assertEqual(correr(x="cierre: merge\n")[0], 1)
        self.assertEqual(correr(x="cierre: merge\npermiso: full send\n")[0], 1)
        self.assertEqual(correr(x="cierre: merge\npermiso: is mergeable\n", c="check if is mergeable")[0], 1)
        self.assertEqual(correr(x="cierre: merge\npermiso: hagas merge\n", c="arregla, no hagas merge")[0], 1)
        self.assertEqual(correr(x="cierre: merge\npermiso: mergealo\n", c="arregla el login y mergealo")[0], 0)
        cod, out, _ = correr(x="para: t3\ncierre: merge\npermiso: full send\n", c="arregla el login, Full  send")
        self.assertEqual(cod, 0)
        self.assertIn("Full send.", out)

    def test_pr_exige_permiso_salvo_si_ya_trata_de_un_pr(self):
        self.assertEqual(correr(x="cierre: pr\n")[0], 1)
        cod, out, _ = correr("rebase", "para: t3\n")
        self.assertEqual(cod, 0)
        self.assertNotIn("Full stop", out)

    def test_dato_inventado_es_error_y_declarado_pasa(self):
        self.assertEqual(correr(x="contexto: Está en /srv/app\n")[0], 1)
        self.assertEqual(correr(x="supongo: Está en /srv/app\n")[0], 0)

    def test_dato_perdido_es_aviso(self):
        cod, _, err = correr(c="arregla https://a.com/x?b=1 pr #42 va 60% [Pasted text #1 +14 lines]")
        self.assertEqual(cod, 0)
        for d in ("https://a.com/x?b=1", "#42", "60%", "[pasted text #1 +14 lines]"):
            self.assertIn(d, err)

    def test_crudo_se_toma_literal(self):
        cod, _, err = correr(c="tipo: raro\n$(rm x) `y`\nmeta: otra")
        self.assertEqual((cod, err), (0, ""))

    def test_errores_de_forma(self):
        self.assertEqual(correr("raro")[0], 1)
        self.assertEqual(correr(x="color: rojo\n")[0], 1)
        self.assertEqual(correr(x="meta: dos\n")[0], 1)
        self.assertEqual(correr(x="pregunta: a\n" * 3)[0], 1)
        self.assertEqual(correr(c="")[0], 1)
        self.assertEqual(correr("bug", "", "", "--a-mano")[0], 0)


if __name__ == "__main__":
    unittest.main()
