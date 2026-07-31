import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class TechnicalSpecContractTest(unittest.TestCase):
    def test_persistence_and_diff_rules_are_explicit(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        template = (ROOT / "templates" / "technical-spec.md").read_text(encoding="utf-8")
        for marker in ("unified diff", "--- a/<path>", "+++ b/<path>"):
            self.assertIn(marker, skill)
        for marker in ("Cambios de schema", "Índices y constraints", "Migración", "Backfill"):
            self.assertIn(marker, template)


if __name__ == "__main__":
    unittest.main()
