from __future__ import annotations

import re
import unittest
from pathlib import Path


PACKAGE = Path(__file__).parents[1]
REPO_ROOT = PACKAGE.parents[2]
SKILL = PACKAGE / "SKILL.md"
RUN_CONTRACT = PACKAGE / "references" / "backlog-run-contract.md"
SEQUENCING = PACKAGE / "references" / "sequencing-rules.md"
DEPENDENCIES = PACKAGE / "dependencies.txt"
OPENAI_YAML = PACKAGE / "agents" / "openai.yaml"


class BacklogSkillContractTests(unittest.TestCase):
    def test_frontmatter_parses_and_name_matches_directory(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        match = re.match(r"^---\n(.*?)\n---\n", content, flags=re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md must start with YAML frontmatter")

        frontmatter = match.group(1)
        name_match = re.search(r"^name:\s*(\S+)\s*$", frontmatter, flags=re.MULTILINE)
        self.assertIsNotNone(name_match, "frontmatter must declare a name")
        self.assertEqual(name_match.group(1), PACKAGE.name)

        description_match = re.search(
            r"^description:\s*'(.+)'\s*$", frontmatter, flags=re.MULTILINE
        )
        self.assertIsNotNone(
            description_match, "frontmatter must declare a single-quoted description"
        )

    def test_argument_hint_is_declared(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        self.assertIn(
            "- Argument hint: `<backlog-path-or-ticket-list> "
            "[--dry-run] [--resume] [--solo KEY,...] [--autonomous]`",
            content,
        )

    def test_every_referenced_markdown_file_exists(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        references = set(re.findall(r"references/[\w\-]+\.md", content))
        self.assertTrue(references, "SKILL.md must mention its references")
        for reference in sorted(references):
            self.assertTrue(
                (PACKAGE / reference).is_file(),
                f"missing referenced file: {reference}",
            )

    def test_dependencies_resolve_to_package_directories(self) -> None:
        entries = [
            line.strip()
            for line in DEPENDENCIES.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(entries, ["sky-take-ticket", "sky-consult-knowledge-source"])

        search_roots = ("workflows", "capabilities", "optional")
        for entry in entries:
            matches = [
                path
                for root in search_roots
                for path in (REPO_ROOT / root).glob(f"**/{entry}")
                if path.is_dir() and (path / "SKILL.md").is_file()
            ]
            self.assertTrue(
                matches,
                f"dependency {entry} does not resolve to a package directory",
            )

    def test_terminal_states_are_consistent(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        contract = RUN_CONTRACT.read_text(encoding="utf-8")

        for state in ("BATCH_COMPLETE", "BATCH_PARTIAL", "BLOCKED"):
            self.assertIn(f"`{state}`", skill)
            self.assertIn(f"`{state}`", contract)
        for state in ("MR_READY", "VERIFIED", "FAILED"):
            self.assertIn(f"`{state}`", skill)
            self.assertIn(f"`{state}`", contract)

    def test_run_contract_has_required_spanish_sections(self) -> None:
        contract = RUN_CONTRACT.read_text(encoding="utf-8")

        for heading in (
            "## Resumen",
            "## Estados por ticket",
            "## Pares de conflicto",
            "## Decisiones pendientes",
            "## Artefactos",
            "## Aislamiento",
        ):
            self.assertIn(heading, contract)

        self.assertIn(
            "| Ticket | Repositorio | Rama | Estado terminal | Validación |",
            contract,
        )
        for note in (
            "alcance-<TICKET>.md",
            "pregunta-<TICKET>.md",
            "verificacion-<TICKET>.md",
        ):
            self.assertIn(note, contract)
        self.assertIn(".sky-ai/artifacts/backlog/<run-id>/", contract)

    def test_sequencing_rules_cover_required_topics(self) -> None:
        rules = SEQUENCING.read_text(encoding="utf-8")

        for marker in (
            "Read everything first",
            "An image is scope",
            "author-declared order",
            "sequentially",
            "in parallel",
            "Isolation verification",
            "sky-consult-knowledge-source",
        ):
            self.assertIn(marker, rules.replace("\n   ", " "))

    def test_contract_table_rows_match_their_header_column_count(self) -> None:
        contract = RUN_CONTRACT.read_text(encoding="utf-8")

        lines = contract.splitlines()
        tables: list[list[str]] = []
        current: list[str] = []
        for line in lines:
            if line.lstrip().startswith("|"):
                current.append(line.strip())
            elif current:
                tables.append(current)
                current = []
        if current:
            tables.append(current)

        self.assertTrue(tables, "the run contract must contain markdown tables")
        for table in tables:
            header_columns = table[0].count("|")
            for row in table[1:]:
                self.assertEqual(
                    row.count("|"),
                    header_columns,
                    f"row has a different column count than its header: {row}",
                )

    def test_material_decisions_ask_by_default_with_autonomous_opt_in(self) -> None:
        skill = SKILL.read_text(encoding="utf-8")
        contract = RUN_CONTRACT.read_text(encoding="utf-8")

        self.assertNotIn("Never pause mid-ticket", skill)
        self.assertIn("ask before modifying", skill)
        self.assertIn("`--autonomous`", skill)
        self.assertIn("explicit", skill)
        # An ambiguous ticket stays pending without stopping the batch.
        self.assertIn("does not stop the whole batch", skill)
        self.assertIn("--autonomous", contract)

    def test_openai_yaml_disallows_implicit_invocation(self) -> None:
        content = OPENAI_YAML.read_text(encoding="utf-8")

        self.assertIn('display_name: "Sky Process Ticket Backlog"', content)
        self.assertRegex(
            content,
            re.compile(r"^\s*allow_implicit_invocation:\s*false\s*$", re.MULTILINE),
        )


if __name__ == "__main__":
    unittest.main()
