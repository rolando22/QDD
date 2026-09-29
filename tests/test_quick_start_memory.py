#!/usr/bin/env python3
"""Contracts for the portable, curated QDD Sky quick-start memory."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUICK_START = ROOT / "docs" / "memory" / "qdd-sky.md"
MANIFEST = ROOT / "docs" / "memory" / "qdd-sky.seed.json"


class QuickStartMemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = QUICK_START.read_text(encoding="utf-8")

    def test_remains_a_quick_start_instead_of_a_second_manual(self) -> None:
        self.assertLess(len(self.text.split()), 1500)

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

if __name__ == "__main__":
    unittest.main()
