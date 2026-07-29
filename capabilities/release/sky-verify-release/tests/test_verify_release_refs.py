from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "verify_release_refs.py"
SPEC = importlib.util.spec_from_file_location("verify_release_refs", SCRIPT)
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


class VerifyReleaseRefsTests(unittest.TestCase):
    def test_peels_tag_and_detects_metadata_only_commit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "QDD Test")
            git(repo, "config", "user.email", "qdd@example.invalid")
            (repo / "feature.ts").write_text("export {};\n", encoding="utf-8")
            git(repo, "add", "feature.ts")
            git(repo, "commit", "-qm", "feature")
            base = git(repo, "rev-parse", "HEAD")
            (repo / "CHANGELOG.md").write_text("## 1.0.0\n", encoding="utf-8")
            git(repo, "add", "CHANGELOG.md")
            git(repo, "commit", "-qm", "release")
            release = git(repo, "rev-parse", "HEAD")
            git(repo, "tag", "-a", "v1.0.0", "-m", "release")

            self.assertEqual(MODULE.peel(repo, "v1.0.0"), release)
            self.assertEqual(MODULE.changed_paths(repo, "v1.0.0"), ["CHANGELOG.md"])
            code, _, _ = MODULE.git(
                repo,
                ["merge-base", "--is-ancestor", base, release],
                required=False,
            )
            self.assertEqual(code, 0)

    def test_functional_path_is_not_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "QDD Test")
            git(repo, "config", "user.email", "qdd@example.invalid")
            (repo / "README.md").write_text("base\n", encoding="utf-8")
            git(repo, "add", "README.md")
            git(repo, "commit", "-qm", "base")
            (repo / "app.ts").write_text("const changed = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "functional")

            paths = MODULE.changed_paths(repo, "HEAD")

            self.assertEqual(paths, ["app.ts"])
            self.assertTrue(set(paths) - MODULE.DEFAULT_METADATA_PATHS)

    def test_functional_root_commit_is_not_metadata_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "QDD Test")
            git(repo, "config", "user.email", "qdd@example.invalid")
            (repo / "app.ts").write_text("export const live = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "functional root")

            paths = MODULE.changed_paths(repo, "HEAD")

            self.assertEqual(paths, ["app.ts"])
            self.assertEqual(
                sorted(set(paths) - MODULE.DEFAULT_METADATA_PATHS),
                ["app.ts"],
            )


if __name__ == "__main__":
    unittest.main()
