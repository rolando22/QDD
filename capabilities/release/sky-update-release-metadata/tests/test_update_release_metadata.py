from __future__ import annotations

import importlib.util
import json
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "update_release_metadata.py"
SPEC = importlib.util.spec_from_file_location("update_release_metadata", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class UpdateReleaseMetadataTests(unittest.TestCase):
    def test_rejects_non_semantic_version(self) -> None:
        with self.assertRaisesRegex(MODULE.MetadataError, "X.Y.Z"):
            MODULE.update_json_versions(
                '{"version":"1.0.0"}\n',
                {("version",): "not-semver"},
            )

    def test_updates_only_selected_json_values_and_preserves_formatting(self) -> None:
        original = (
            '{\n'
            '  "name" : "service",\n'
            '  "version" : "1.0.0",\n'
            '  "coverageThreshold": { "global": { "lines": 90 } }\n'
            '}\n'
        )

        updated, found = MODULE.update_json_versions(
            original,
            {("version",): "1.1.0"},
        )

        self.assertEqual(found, {("version",)})
        self.assertEqual(json.loads(updated)["version"], "1.1.0")
        self.assertIn('"coverageThreshold": { "global": { "lines": 90 } }', updated)
        self.assertEqual(
            original.replace('"1.0.0"', '"1.1.0"'),
            updated,
        )

    def test_package_lock_root_and_workspace_versions_are_targeted(self) -> None:
        original = (
            '{"name":"service","version":"1.0.0","packages":'
            '{"":{"name":"service","version":"1.0.0"},'
            '"node_modules/x":{"version":"9.9.9"}}}\n'
        )

        updated, found = MODULE.update_json_versions(
            original,
            {
                ("version",): "1.1.0",
                ("packages", "", "version"): "1.1.0",
            },
        )

        payload = json.loads(updated)
        self.assertEqual(
            found,
            {("version",), ("packages", "", "version")},
        )
        self.assertEqual(payload["version"], "1.1.0")
        self.assertEqual(payload["packages"][""]["version"], "1.1.0")
        self.assertEqual(payload["packages"]["node_modules/x"]["version"], "9.9.9")

    def test_planning_changes_does_not_write_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            package = repo / "package.json"
            package.write_text('{"version":"1.0.0"}\n', encoding="utf-8")

            changes = MODULE.build_changes(repo, "2.0.0", None)

            self.assertIn(package, changes)
            self.assertEqual(package.read_text(encoding="utf-8"), '{"version":"1.0.0"}\n')

    def test_duplicate_changelog_version_is_rejected(self) -> None:
        with self.assertRaisesRegex(MODULE.MetadataError, "already contains"):
            MODULE.add_changelog_entry(
                "# Changelog\n\n## [1.2.3]\n",
                "1.2.3",
                "## [1.2.3]\n\n- change",
            )

    def test_changelog_entry_must_name_the_requested_version(self) -> None:
        with self.assertRaisesRegex(MODULE.MetadataError, "no level-two heading"):
            MODULE.add_changelog_entry(
                "# Changelog\n",
                "1.2.3",
                "## [9.9.9]\n\n- wrong release",
            )

    def test_release_section_is_inserted_after_unreleased(self) -> None:
        updated = MODULE.add_changelog_entry(
            "# Changelog\n\n## [Unreleased]\n\n## [1.0.0]\n\n- old\n",
            "1.1.0",
            "## [1.1.0] - 2026-07-31\nType: PROD\n### Added\n- change",
        )

        self.assertLess(updated.index("## [Unreleased]"), updated.index("## [1.1.0]"))
        self.assertLess(updated.index("## [1.1.0]"), updated.index("## [1.0.0]"))

    def test_pending_unreleased_tickets_do_not_enter_the_new_release(self) -> None:
        pending = (
            "# Changelog\n\n## [Unreleased]\n\n### Added\n"
            "- [VC-1801](https://jira.example/browse/VC-1801) Pending calendar\n"
            "- [VC-1827](https://jira.example/browse/VC-1827) Pending reader\n\n"
        )
        entry = "## [1.1.0]\nType: HOTFIX\n### Fixed\n- Only the approved ticket"
        for history in ("## [1.0.0]\n\n- Released history\n", ""):
            with self.subTest(history=bool(history)):
                updated = MODULE.add_changelog_entry(pending + history, "1.1.0", entry)
                self.assertTrue(updated.startswith(pending))
                self.assertEqual(updated[len(pending):].split("\n## ", 1)[0].strip(), entry)
                if history:
                    self.assertTrue(updated.endswith(history))

    def test_missing_changelog_is_created_when_entry_is_required(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            (repo / "package.json").write_text('{"version":"1.0.0"}\n', encoding="utf-8")

            changes = MODULE.build_changes(
                repo,
                "1.1.0",
                "## [1.1.0] - 2026-07-31\nType: PROD\n### Added\n- change",
            )

            changelog = repo / "CHANGELOG.md"
            self.assertIn(changelog, changes)
            self.assertIn("## [Unreleased]\n\n## [1.1.0]", changes[changelog])

    def test_write_rejects_dirty_worktree_without_touching_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.name", "QDD Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email", "qdd@example.invalid"],
                check=True,
            )
            package = repo / "package.json"
            package.write_text('{"version":"1.0.0"}\n', encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "package.json"], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "commit", "-qm", "base"],
                check=True,
            )
            (repo / "uncommitted.txt").write_text("local work\n", encoding="utf-8")

            with contextlib.redirect_stderr(io.StringIO()):
                status = MODULE.main(
                    ["--repo", str(repo), "--version", "2.0.0", "--write"]
                )

            self.assertEqual(status, 2)
            self.assertEqual(package.read_text(encoding="utf-8"), '{"version":"1.0.0"}\n')

    def test_symlinked_metadata_target_is_rejected_without_escape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()
            victim = root / "victim.json"
            victim.write_text('{"version":"1.0.0"}\n', encoding="utf-8")
            (repo / "package.json").symlink_to(victim)

            with self.assertRaisesRegex(MODULE.MetadataError, "symlink"):
                MODULE.build_changes(repo, "2.0.0", None)

            self.assertEqual(victim.read_text(encoding="utf-8"), '{"version":"1.0.0"}\n')


if __name__ == "__main__":
    unittest.main()
