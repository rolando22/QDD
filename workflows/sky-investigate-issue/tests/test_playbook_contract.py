from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
DQL = ROOT.parents[1] / "capabilities" / "runtime" / "sky-query-dynatrace" / "references" / "dql-recipes.md"
SABRE = ROOT.parents[1] / "capabilities" / "runtime" / "sky-triage-sabre" / "references" / "output-contract.md"


class InvestigationPlaybookContractTests(unittest.TestCase):
    def test_handoffs_use_current_kubernetes_capability(self) -> None:
        content = (ROOT / "references" / "classification-playbooks.md").read_text(
            encoding="utf-8"
        ) + SABRE.read_text(encoding="utf-8")

        self.assertIn("sky-inspect-k8s-workload", content)
        self.assertNotIn("sky-read-k8s-logs", content)

    def test_session_and_recovery_recipes_are_present(self) -> None:
        content = DQL.read_text(encoding="utf-8")

        self.assertIn("## Cross-service session/auth signature", content)
        self.assertIn("## Post-recovery session/auth check", content)
        self.assertIn("expected traffic or a successful", content)


if __name__ == "__main__":
    unittest.main()
