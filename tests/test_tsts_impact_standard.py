#!/usr/bin/env python3

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "docs/standards/tsts-configuration-impact.md"


class TstsImpactStandardTests(unittest.TestCase):
    def test_delivery_capabilities_resolve_the_packaged_standard(self) -> None:
        self.assertTrue(STANDARD.is_file())
        for name in ("sky-plan-change", "sky-implement-change", "sky-review-code-change"):
            with self.subTest(capability=name):
                package = ROOT / "capabilities/delivery" / name
                skill = (package / "SKILL.md").read_text(encoding="utf-8")
                source = "../../../docs/standards/tsts-configuration-impact.md"
                runtime = "../_qdd-docs/standards/tsts-configuration-impact.md"
                self.assertEqual((package / source).resolve(), STANDARD)
                self.assertIn(source, skill)
                self.assertIn(runtime, skill)

    def test_standard_keeps_incremental_and_backlog_scopes_separate(self) -> None:
        standard = STANDARD.read_text(encoding="utf-8")
        self.assertIn("git diff --name-only <base>...<head>", standard)
        self.assertIn("## One-time historical review", standard)
        self.assertIn("Do not scan every Sky repository", standard)
        self.assertIn("never copy QA values blindly", standard)
        self.assertIn("A code-only diff may still affect TSTS", standard)
        self.assertIn("A passing QA test alone never proves TSTS behavior", standard)
        self.assertIn("APIM is one possible dependency", standard)
        self.assertIn("not a universal delivery gate", standard)
        self.assertIn("they do not block an authorized QA/Stage implementation", standard)


if __name__ == "__main__":
    unittest.main()
