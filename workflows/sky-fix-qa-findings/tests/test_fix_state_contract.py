import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class FixStateContractTest(unittest.TestCase):
    def test_resume_contract_keeps_required_identity_and_flags(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        contract = (ROOT / "references" / "fix-state-contract.md").read_text(encoding="utf-8")
        for flag in ("--iteracion", "--solo", "--dry-run", "--resume", "--close"):
            self.assertIn(flag, skill)
            self.assertIn(flag, contract)
        for marker in ("summary_md5", "source_path", "schema_version", "atomic"):
            self.assertIn(marker, contract)


if __name__ == "__main__":
    unittest.main()
