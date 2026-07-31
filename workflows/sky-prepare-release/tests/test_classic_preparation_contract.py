import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ClassicPreparationContractTests(unittest.TestCase):
    def test_workflow_loads_all_release_references(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/classic-preparation-flow.md", skill)
        self.assertIn("references/release-topology.md", skill)
        self.assertIn("references/release-handoff.md", skill)

    def test_flow_preserves_classic_prepare_deploy_rules(self):
        flow = (ROOT / "references" / "classic-preparation-flow.md").read_text(
            encoding="utf-8"
        )
        required = (
            "¿Confirmás la versión?",
            "never use `STAGE-X.Y.Z`",
            "independently per repository",
            "TypeScript",
            "metadata-only release commit",
            "🔖 chore: release vX.Y.Z with VC-123",
            "Never push directly to `main`/`master`",
            "exactly one unified",
            "Paso regular",
            "`Backlog`",
        )
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, flow)


if __name__ == "__main__":
    unittest.main()
