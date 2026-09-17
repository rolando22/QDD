#!/usr/bin/env python3
"""Contracts for the portable, curated QDD Sky quick-start memory."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUICK_START = ROOT / "docs" / "memory" / "qdd-sky.md"
MANIFEST = ROOT / "docs" / "memory" / "qdd-sky.seed.json"


class QuickStartMemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = QUICK_START.read_text(encoding="utf-8")

    def test_covers_the_reusable_decision_contracts(self) -> None:
        for marker in (
            "Reusable operational knowledge for Sky and Qurable projects.",
            "## Business boundaries",
            "Verify what a feature flag actually controls",
            "Calculate the effective SLA of scheduled processing",
            "Model user-visible states explicitly",
            "Verify runtime use before deprecating a component",
            "## Investigation",
            "Verify external state after changing its declaration",
            "## Testing and measurement",
            "## Durable artifacts",
            "Write durable documents as the final definition",
        ):
            self.assertIn(marker, self.text)

    def test_does_not_duplicate_strict_qdd_contracts(self) -> None:
        for duplicated_contract in (
            "## Keep the evidence ladder separate",
            "producer -> payload -> route/binding -> consumer -> persistence",
            "execution: PASS | FAIL | BLOCKED | NOT_RUN",
            "Jira evidence keeps the owner contract order",
            "## Prepare releases without collapsing gates",
            "## Run automation as a bounded contract",
            "## Respect authority and security",
            "Preserve unavailable evidence as a gap",
            "## Rules intentionally not duplicated here",
            "## Curation boundary",
            "## Memory promotion filter",
            "Rules intentionally not duplicated",
            "## Memory hygiene",
            "shared memory",
            "private context",
        ):
            self.assertNotIn(duplicated_contract, self.text)

    def test_remains_a_quick_start_instead_of_a_second_manual(self) -> None:
        self.assertLess(len(self.text.split()), 1500)
        self.assertEqual(len(re.findall(r"(?m)^### ", self.text)), 18)
        self.assertNotIn("Read this in two minutes", self.text)

    def test_expanded_beta_is_preserved_but_not_the_active_memory(self) -> None:
        beta = ROOT / "docs" / "maintenance" / "memory" / "qdd-sky-beta.md"
        self.assertTrue(beta.is_file())
        self.assertIn("Status: inactive comparison variant", beta.read_text(encoding="utf-8"))
        self.assertNotIn("Status: inactive comparison variant", self.text)

    def test_excludes_personal_and_transient_identifiers(self) -> None:
        forbidden_patterns = {
            "personal absolute path": "/" + "Users/",
            "ticket identifier": r"\b(?:VC|QA)-\d+\b",
            "merge or pull request number": r"\b(?:MR|PR)\s*!?#?\d+\b",
            "commit hash": r"\b[0-9a-f]{7,40}\b",
        }
        for label, pattern in forbidden_patterns.items():
            self.assertIsNone(re.search(pattern, self.text), label)

    def test_repository_and_installer_expose_seed_not_a_workspace_mirror(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        installer = (ROOT / "INSTALL.md").read_text(encoding="utf-8")
        self.assertTrue(MANIFEST.is_file())
        for text in (readme, installer):
            self.assertIn("docs/memory/qdd-sky.md", text)
            self.assertIn("qdd-sky.seed.json", text)
        self.assertNotIn(".sky-ai/memory/qdd-sky.md", installer)
        self.assertNotIn("qdd-sky.index.json", installer)

    def test_workflows_do_not_own_memory_retrieval_or_seeding(self) -> None:
        for workflow in (ROOT / "workflows").glob("*/SKILL.md"):
            text = workflow.read_text(encoding="utf-8")
            dependencies = (workflow.parent / "dependencies.txt").read_text(encoding="utf-8")
            self.assertNotIn("sky-retrieve-memory", dependencies, workflow)
            self.assertNotIn("sky-seed-native-memory", dependencies, workflow)
            self.assertNotIn("## Workspace Memory", text, workflow)

    def test_retired_id_remains_historical_but_is_not_active(self) -> None:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        entries = {entry["id"]: entry for entry in manifest["entries"]}
        self.assertEqual(len(entries), 19)
        self.assertEqual(entries["unavailable-evidence-gap"]["status"], "retired")
        self.assertEqual(sum(entry["status"] == "active" for entry in entries.values()), 18)


if __name__ == "__main__":
    unittest.main()
