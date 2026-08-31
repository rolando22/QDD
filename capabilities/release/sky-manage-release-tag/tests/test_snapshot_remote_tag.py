from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "snapshot_remote_tag.py"


def git(repo: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class SnapshotRemoteTagTests(unittest.TestCase):
    def test_remote_tag_is_source_even_when_same_named_local_tag_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            publisher = root / "publisher"
            consumer = root / "consumer"
            remote = root / "remote.git"
            publisher.mkdir()
            git(publisher, "init", "-q")
            git(publisher, "config", "user.name", "QDD Test")
            git(publisher, "config", "user.email", "qdd@example.invalid")
            (publisher / "service.ts").write_text("old\n", encoding="utf-8")
            git(publisher, "add", "service.ts")
            git(publisher, "commit", "-qm", "old release")
            old_commit = git(publisher, "rev-parse", "HEAD")
            git(publisher, "tag", "-a", "v4.0.0", "-m", "old v4.0.0")
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            git(publisher, "remote", "add", "origin", str(remote))
            git(publisher, "push", "-q", "origin", "HEAD:main", "v4.0.0")

            subprocess.run(["git", "clone", "-q", str(remote), str(consumer)], check=True)
            self.assertEqual(git(consumer, "rev-parse", "v4.0.0^{}"), old_commit)

            (publisher / "service.ts").write_text("old\nmissing-change\n", encoding="utf-8")
            git(publisher, "add", "service.ts")
            git(publisher, "commit", "-qm", "complete release")
            current_commit = git(publisher, "rev-parse", "HEAD")
            git(publisher, "tag", "-f", "-a", "v4.0.0", "-m", "current v4.0.0")
            git(publisher, "push", "-q", "origin", "HEAD:main")
            git(publisher, "push", "-q", "--force", "origin", "v4.0.0")

            stale_selection = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(consumer),
                    "--tag",
                    "v4.0.0",
                    "--source-ref",
                    "refs/tags/v4.0.0",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(stale_selection.returncode, 0, stale_selection.stderr)
            stale_report = json.loads(stale_selection.stdout)
            self.assertEqual(stale_report["source_ref"], old_commit)
            self.assertEqual(
                stale_report["source_relationship"], "remote_contains_selected_source"
            )
            self.assertTrue(stale_report["requires_exclusion_confirmation"])

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(consumer),
                    "--tag",
                    "v4.0.0",
                    "--source-remote",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["status"], "PASS")
            self.assertTrue(report["local_stale"])
            self.assertFalse(report["local_matches_remote"])
            self.assertEqual(report["local"]["peeled_sha"], old_commit)
            self.assertEqual(report["remote_peeled_sha"], current_commit)
            self.assertEqual(report["source_ref"], current_commit)
            self.assertEqual(report["source_kind"], "remote_published_tag")
            self.assertEqual(report["source_relationship"], "same_commit")
            self.assertFalse(report["requires_exclusion_confirmation"])
            self.assertEqual(
                git(consumer, "rev-parse", f"{report['tracking_ref']}^{{}}"),
                current_commit,
            )
            self.assertEqual(git(consumer, "rev-parse", "v4.0.0^{}"), old_commit)

    def test_explicit_local_source_is_preserved_when_it_contains_remote(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            publisher = root / "publisher"
            consumer = root / "consumer"
            remote = root / "remote.git"
            publisher.mkdir()
            git(publisher, "init", "-q")
            git(publisher, "config", "user.name", "QDD Test")
            git(publisher, "config", "user.email", "qdd@example.invalid")
            (publisher / "service.ts").write_text("remote baseline\n", encoding="utf-8")
            git(publisher, "add", "service.ts")
            git(publisher, "commit", "-qm", "remote release")
            remote_commit = git(publisher, "rev-parse", "HEAD")
            git(publisher, "tag", "-a", "v4.0.0", "-m", "remote v4.0.0")
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            git(publisher, "remote", "add", "origin", str(remote))
            git(publisher, "push", "-q", "origin", "HEAD:main", "v4.0.0")

            subprocess.run(["git", "clone", "-q", str(remote), str(consumer)], check=True)
            git(consumer, "config", "user.name", "QDD Test")
            git(consumer, "config", "user.email", "qdd@example.invalid")
            git(consumer, "switch", "-q", "-c", "rebuild", remote_commit)
            (consumer / "service.ts").write_text(
                "remote baseline\nnew rebuild work\n", encoding="utf-8"
            )
            git(consumer, "add", "service.ts")
            git(consumer, "commit", "-qm", "new local rebuild")
            local_commit = git(consumer, "rev-parse", "HEAD")
            git(consumer, "tag", "-f", "-a", "v4.0.0", "-m", "local v4.0.0")

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--repo",
                    str(consumer),
                    "--tag",
                    "v4.0.0",
                    "--source-ref",
                    "refs/tags/v4.0.0",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["remote_peeled_sha"], remote_commit)
            self.assertEqual(report["source_ref"], local_commit)
            self.assertEqual(report["source_kind"], "explicit_local_ref")
            self.assertEqual(
                report["source_relationship"], "selected_source_contains_remote"
            )
            self.assertFalse(report["requires_exclusion_confirmation"])
            self.assertEqual(git(consumer, "rev-parse", "v4.0.0^{}"), local_commit)


if __name__ == "__main__":
    unittest.main()
