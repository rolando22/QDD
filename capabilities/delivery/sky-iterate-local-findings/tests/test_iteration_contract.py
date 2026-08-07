from __future__ import annotations

import re
import unittest
from pathlib import Path


PACKAGE = Path(__file__).parents[1]
ROOT = PACKAGE.parents[2]
SKILL = PACKAGE / "SKILL.md"
CONTRACT = PACKAGE / "references" / "local-iteration-contract.md"
RITUAL = PACKAGE / "references" / "rebase-ritual.md"
DEPENDENCIES = PACKAGE / "dependencies.txt"
OPENAI_YAML = PACKAGE / "agents" / "openai.yaml"


class IterationContractTests(unittest.TestCase):
    def test_frontmatter_name_matches_directory(self) -> None:
        content = SKILL.read_text(encoding="utf-8")
        match = re.search(r"^name:\s*(\S+)\s*$", content, flags=re.MULTILINE)
        self.assertIsNotNone(match, "SKILL.md frontmatter must declare a name")
        self.assertEqual(match.group(1), PACKAGE.name)

    def test_argument_hint_is_declared(self) -> None:
        content = SKILL.read_text(encoding="utf-8")
        self.assertIn(
            "- Argument hint: `<ticket-or-branch> "
            "[--repos <name,...>] [--rebase-only | --run-only]`",
            content,
        )

    def test_referenced_files_exist(self) -> None:
        content = SKILL.read_text(encoding="utf-8")
        for relative in re.findall(r"\]\((references/[^)]+)\)", content):
            self.assertTrue(
                (PACKAGE / relative).is_file(),
                f"SKILL.md references missing file {relative}",
            )
        self.assertTrue(RITUAL.is_file())
        self.assertTrue(CONTRACT.is_file())

    def test_dependencies_resolve_to_real_packages(self) -> None:
        declared = [
            line.strip()
            for line in DEPENDENCIES.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertIn("sky-microfrontends", declared)
        self.assertIn("sky-run-local-validation", declared)
        search_roots = [ROOT / "workflows", ROOT / "capabilities", ROOT / "optional"]
        for name in declared:
            found = any(
                candidate.is_dir() and (candidate / "SKILL.md").is_file()
                for base in search_roots
                if base.is_dir()
                for candidate in base.glob(f"**/{name}")
            )
            self.assertTrue(found, f"dependency {name} does not resolve to a package")

    def test_spanish_handoff_headings_are_exact(self) -> None:
        content = CONTRACT.read_text(encoding="utf-8")
        for heading in (
            "# Handoff de iteración local",
            "## Repositorios y ramas",
            "## Hallazgos",
            "## Inventario de cambios sin commit",
            "## Próximos pasos del desarrollador",
            "## Confirmado",
            "## Inferencia",
            "## Faltante",
        ):
            self.assertIn(heading, content)
        self.assertIn(
            "| Repositorio | Rama | Ahead/Behind vs remoto "
            "| Push --force-with-lease requerido |",
            content,
        )

    def test_finding_status_vocabulary_is_exact(self) -> None:
        content = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("`CORREGIDO`", content)
        self.assertIn("`PENDIENTE`", content)
        self.assertIn("`NO_REPRODUCIDO`", content)
        self.assertIn("CORREGIDO / PENDIENTE / NO_REPRODUCIDO", content)

    def test_terminal_states_shared_by_skill_and_contract(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        contract = CONTRACT.read_text(encoding="utf-8")
        for state in ("ITERATION_READY", "HANDED_OFF", "BLOCKED"):
            self.assertIn(state, skill)
            self.assertIn(state, contract)

    def test_rebase_ritual_never_forces_the_local_base_branch(self) -> None:
        content = RITUAL.read_text(encoding="utf-8")

        # No executable step may move the local base pointer.
        bash_blocks = re.findall(r"```bash\n(.*?)```", content, flags=re.DOTALL)
        self.assertTrue(bash_blocks, "the ritual must keep its bash steps")
        for block in bash_blocks:
            self.assertNotIn("branch -f", block)
            self.assertNotIn("branch --force", block)
            self.assertNotIn("reset", block)
            self.assertNotIn("push", block)

        # The rebase target is the fetched remote ref, not the local branch.
        self.assertIn("git fetch origin <DEFAULT_BRANCH>", content)
        self.assertIn("Rebase `<TICKET_BRANCH>` onto `origin/<DEFAULT_BRANCH>`", content)
        self.assertIn("never move the", content)

    def test_skill_contains_no_personal_absolute_path(self) -> None:
        # Pattern is concatenated so this file never contains the literal
        # forbidden path prefixes the repository-wide scanner rejects.
        forbidden = re.compile("/" + "Users/" + "|/" + "home/")
        content = SKILL.read_text(encoding="utf-8")
        self.assertIsNone(forbidden.search(content))

    def test_openai_yaml_disallows_implicit_invocation(self) -> None:
        content = OPENAI_YAML.read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", content)
        self.assertIn("short_description:", content)


if __name__ == "__main__":
    unittest.main()
