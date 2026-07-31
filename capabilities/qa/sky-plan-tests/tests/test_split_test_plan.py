import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "split_test_plan.py"
SPEC = importlib.util.spec_from_file_location("split_test_plan", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


class SplitTestPlanTest(unittest.TestCase):
    def test_preserves_complete_cases_and_writes_hash_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "test_plan.md"
            source.write_text(
                "# Plan\n\n### TC-01 - One\nbody one\n\n### TC-02 - Two\nbody two\n\n### TC-03 - Three\nbody three\n",
                encoding="utf-8",
            )
            output = root / "parts"
            manifest = MODULE.split_plan(source, output, 2)

            self.assertIn("TC-01", (output / "part-001.md").read_text())
            self.assertNotIn("TC-03", (output / "part-001.md").read_text())
            self.assertIn("TC-03", (output / "part-002.md").read_text())
            manifest_text = manifest.read_text()
            self.assertIn("Source SHA-256:", manifest_text)
            self.assertIn("| part-001.md | TC-01 | TC-02 | 2 |", manifest_text)

    def test_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "test_plan.md"
            source.write_text("### TC-01 - One\na\n### TC-01 - Again\nb\n")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                MODULE.split_plan(source, root / "parts", 2)

    def test_rejects_missing_global_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "test_plan.md"
            source.write_text("### TC-01 - One\na\n### TC-03 - Three\nb\n### TC-04 - Four\nc\n")
            with self.assertRaisesRegex(ValueError, "without gaps"):
                MODULE.split_plan(source, root / "parts", 2)

    def test_rejects_noncanonical_tc_padding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "test_plan.md"
            source.write_text(
                "### TC-1 - One\na\n### TC-2 - Two\nb\n### TC-3 - Three\nc\n"
            )
            with self.assertRaisesRegex(ValueError, "from TC-01"):
                MODULE.split_plan(source, root / "parts", 2)

    def test_rejects_output_directory_that_is_not_a_direct_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_dir = root / "plan"
            plan_dir.mkdir()
            source = plan_dir / "test_plan.md"
            source.write_text(
                "### TC-01 - One\na\n### TC-02 - Two\nb\n### TC-03 - Three\nc\n"
            )
            with self.assertRaisesRegex(ValueError, "direct child"):
                MODULE.split_plan(source, plan_dir / "nested" / "parts", 2)


if __name__ == "__main__":
    unittest.main()
