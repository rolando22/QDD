from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "inspect_release_tag.py"
SPEC = importlib.util.spec_from_file_location("inspect_release_tag", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def git(repo: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class InspectReleaseTagTests(unittest.TestCase):
    def test_rejects_non_release_tag_name(self) -> None:
        with self.assertRaisesRegex(MODULE.TagInspectionError, "vX.Y.Z"):
            MODULE.validate_release_tag("foo")

    def test_reports_annotated_object_and_peeled_commit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "QDD Test")
            git(repo, "config", "user.email", "qdd@example.invalid")
            (repo / "file.txt").write_text("content\n", encoding="utf-8")
            git(repo, "add", "file.txt")
            git(repo, "commit", "-qm", "initial")
            commit = git(repo, "rev-parse", "HEAD")
            git(repo, "tag", "-a", "v1.2.3", "-m", "release v1.2.3")

            result = MODULE.local_tag(repo, "v1.2.3")

            self.assertTrue(result["annotated"])
            self.assertEqual(result["peeled_sha"], commit)
            self.assertNotEqual(result["object_sha"], commit)

    def test_missing_tag_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git(repo, "init", "-q")

            self.assertEqual(MODULE.local_tag(repo, "v9.9.9"), {"exists": False})


if __name__ == "__main__":
    unittest.main()
