import hashlib
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


RUNNER_SCRIPT = Path(__file__).parents[1] / "scripts" / "resolve_test_plan.py"
SPLITTER_SCRIPT = (
    Path(__file__).parents[2]
    / "sky-plan-tests"
    / "scripts"
    / "split_test_plan.py"
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


RUNNER = load_module("resolve_test_plan", RUNNER_SCRIPT)
SPLITTER = load_module("split_test_plan_for_runner", SPLITTER_SCRIPT)


def plan_text(total: int) -> str:
    cases = "".join(
        f"### TC-{index:02d} - Case {index}\nbody {index}\n\n"
        for index in range(1, total + 1)
    )
    return f"# Plan\n\n## Environment Profile\nshared once\n\n{cases}"


class ResolveTestPlanTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.source = self.root / "test_plan.md"
        self.source.write_text(plan_text(5), encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def split(self) -> Path:
        return SPLITTER.split_plan(self.source, self.root / "parts", 2)

    def test_resolves_unsplit_plan(self):
        resolved = RUNNER.resolve_input(self.source)

        self.assertEqual("plan", resolved["input_type"])
        self.assertEqual(5, resolved["total_tcs"])
        self.assertEqual([str(self.source.resolve())], resolved["execution_files"])

    def test_verifies_manifest_and_returns_parts_in_order(self):
        manifest = self.split()

        resolved = RUNNER.resolve_input(manifest)

        self.assertEqual("manifest", resolved["input_type"])
        self.assertEqual(5, resolved["total_tcs"])
        self.assertEqual(
            [
                str((manifest.parent / "part-001.md").resolve()),
                str((manifest.parent / "part-002.md").resolve()),
                str((manifest.parent / "part-003.md").resolve()),
            ],
            resolved["execution_files"],
        )

    def test_rejects_changed_source_hash(self):
        manifest = self.split()
        self.source.write_text(plan_text(5) + "changed\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "source SHA-256"):
            RUNNER.resolve_input(manifest)

    def test_rejects_source_that_escapes_plan_workspace(self):
        manifest = self.split()
        outside = self.root.parent / "outside-test-plan.md"
        outside.write_text(plan_text(5), encoding="utf-8")
        try:
            outside_hash = hashlib.sha256(outside.read_bytes()).hexdigest()
            text = manifest.read_text(encoding="utf-8")
            text = text.replace("Source: ../test_plan.md", "Source: ../../outside-test-plan.md")
            source_hash = next(
                line.split(": ", 1)[1]
                for line in text.splitlines()
                if line.startswith("Source SHA-256:")
            )
            manifest.write_text(text.replace(source_hash, outside_hash), encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "escapes the plan workspace"):
                RUNNER.resolve_input(manifest)
        finally:
            outside.unlink(missing_ok=True)

    def test_rejects_changed_part_hash(self):
        manifest = self.split()
        part = manifest.parent / "part-002.md"
        part.write_text(part.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "SHA-256 does not match part-002"):
            RUNNER.resolve_input(manifest)

    def test_rejects_manifest_range_or_count_drift(self):
        manifest = self.split()
        text = manifest.read_text(encoding="utf-8").replace(
            "| part-002.md | TC-03 | TC-04 | 2 |",
            "| part-002.md | TC-03 | TC-05 | 3 |",
        )
        manifest.write_text(text, encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "TC count does not match part-002"):
            RUNNER.resolve_input(manifest)

    def test_rejects_out_of_order_part_rows(self):
        manifest = self.split()
        lines = manifest.read_text(encoding="utf-8").splitlines()
        first_index = next(
            index for index, line in enumerate(lines) if line.startswith("| part-001.md")
        )
        lines[first_index], lines[first_index + 1] = (
            lines[first_index + 1],
            lines[first_index],
        )
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "ordered consecutively"):
            RUNNER.resolve_input(manifest)

    def test_rejects_rehashed_part_that_differs_from_source(self):
        manifest = self.split()
        part = manifest.parent / "part-002.md"
        part.write_text(
            part.read_text(encoding="utf-8").replace("body 3", "different body"),
            encoding="utf-8",
        )
        new_hash = hashlib.sha256(part.read_bytes()).hexdigest()
        text = manifest.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("| part-002.md"))
        old_hash = row.split("|")[-2].strip()
        manifest.write_text(text.replace(old_hash, new_hash), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "authoritative source"):
            RUNNER.resolve_input(manifest)


if __name__ == "__main__":
    unittest.main()
