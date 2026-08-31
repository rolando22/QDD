import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TagContractLoadingTests(unittest.TestCase):
    def test_skill_loads_operation_and_output_contracts(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/tag-operation-flow.md", skill)
        self.assertIn("references/release-tag-contract.md", skill)

    def test_flow_preserves_annotated_tag_gates(self):
        flow = (ROOT / "references" / "tag-operation-flow.md").read_text(
            encoding="utf-8"
        )
        required = (
            "--cleanup=verbatim",
            "semantic-scope",
            "metadata-only release commit",
            "object and peeled",
            "explicit approval",
            "force-push a branch",
            "remote refs: OK",
            "snapshot_remote_tag.py",
            "literal `source_ref`",
        )
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, flow)


if __name__ == "__main__":
    unittest.main()
