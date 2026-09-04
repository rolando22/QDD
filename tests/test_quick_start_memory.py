#!/usr/bin/env python3
"""Contracts for the portable, curated QDD Sky quick-start memory."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUICK_START = ROOT / "docs" / "memory" / "qdd-sky.md"


class QuickStartMemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = QUICK_START.read_text(encoding="utf-8")

    def test_covers_the_reusable_decision_contracts(self) -> None:
        for marker in (
            "This QDD-managed file adds reusable operational knowledge",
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
            "## Owner map",
            "## Rules intentionally not duplicated here",
            "## Curation boundary",
            "## Memory promotion filter",
            "residual decision memory",
            "Rules intentionally not duplicated",
            "## Memory hygiene",
            "shared memory",
            "private context",
        ):
            self.assertNotIn(duplicated_contract, self.text)

    def test_remains_a_quick_start_instead_of_a_second_manual(self) -> None:
        self.assertLess(len(self.text.split()), 1600)
        self.assertNotIn("Read this in two minutes", self.text)

    def test_expanded_beta_is_preserved_but_not_the_active_memory(self) -> None:
        beta = ROOT / "docs" / "memory" / "qdd-sky-beta.md"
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

    def test_repository_and_installer_expose_the_quick_start(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        installer = (ROOT / "INSTALL.md").read_text(encoding="utf-8")
        relative_path = "docs/memory/qdd-sky.md"
        index_path = "docs/memory/qdd-sky.index.json"
        installed_path = "_qdd-docs/memory/qdd-sky.md"
        workspace_path = ".sky-ai/memory/qdd-sky.md"

        self.assertIn(relative_path, readme)
        self.assertIn(relative_path, installer)
        self.assertIn(index_path, installer)
        self.assertIn(installed_path, installer)
        self.assertIn(workspace_path, installer)

    def test_every_workflow_retrieves_the_managed_memory_selectively(self) -> None:
        for workflow in (ROOT / "workflows").glob("*/SKILL.md"):
            text = workflow.read_text(encoding="utf-8")
            dependencies = (workflow.parent / "dependencies.txt").read_text(encoding="utf-8")
            self.assertIn("sky-retrieve-memory", dependencies, workflow)
            self.assertIn("invoke `sky-retrieve-memory` exactly once", text, workflow)
            self.assertIn("never open the complete QDD memory", text, workflow)
            self.assertIn("runtime-provided personal memory without replacing it", text, workflow)


if __name__ == "__main__":
    unittest.main()
