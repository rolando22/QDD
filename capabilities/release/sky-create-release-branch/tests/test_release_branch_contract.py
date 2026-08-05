import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ReleaseBranchContractTests(unittest.TestCase):
    def test_skill_loads_flow_and_exact_summary(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/release-branch-flow.md", skill)
        self.assertIn("references/release-branch-summary.md", skill)
        self.assertIn("release_notes.md", skill)
        self.assertIn("Promotable: yes", skill)

    def test_flow_preserves_release_branch_safety_and_order(self):
        flow = (ROOT / "references" / "release-branch-flow.md").read_text(
            encoding="utf-8"
        )
        required = (
            "oldest to newest",
            "release/vX.Y.Z",
            "independent",
            "isolated worktree",
            "force-push the branch",
            "metadata-only release commit",
            "squash disabled",
        )
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, flow)


if __name__ == "__main__":
    unittest.main()
