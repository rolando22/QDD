from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "create-mr.sh"


def git(repo: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class CreateMergeRequestTests(unittest.TestCase):
    def make_repo(self, root: Path) -> tuple[Path, Path, dict[str, str]]:
        repo = root / "repo"
        remote = root / "remote.git"
        bin_dir = root / "bin"
        repo.mkdir()
        bin_dir.mkdir()
        git(repo, "init", "-q")
        git(repo, "config", "user.name", "QDD Test")
        git(repo, "config", "user.email", "qdd@example.invalid")
        (repo / "app.ts").write_text("export {};\n", encoding="utf-8")
        git(repo, "add", "app.ts")
        git(repo, "commit", "-qm", "base")
        git(repo, "checkout", "-qb", "feature/vc-1")
        subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
        git(repo, "remote", "add", "origin", str(remote))
        git(repo, "push", "-qu", "origin", "feature/vc-1")

        glab = bin_dir / "glab"
        glab.write_text(
            "#!/bin/sh\n"
            "if [ \"$1\" = \"mr\" ] && [ \"$2\" = \"list\" ]; then\n"
            "  printf '[]\\n'\n"
            "else\n"
            "  printf 'MR_CREATED\\n'\n"
            "fi\n",
            encoding="utf-8",
        )
        glab.chmod(0o755)
        description = root / "description.md"
        description.write_text("Implements the requested behavior.\n", encoding="utf-8")
        environment = dict(os.environ)
        environment["PATH"] = f"{bin_dir}{os.pathsep}{environment.get('PATH', '')}"
        environment["SKY_JIRA_BROWSE_BASE_URL"] = "https://jira.example.invalid/browse"
        return repo, description, environment

    def run_script(
        self,
        repo: Path,
        description: Path,
        environment: dict[str, str],
        *extra: str,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                str(SCRIPT),
                "--title",
                "VC-1 Implement behavior",
                "--description-file",
                str(description),
                "--target",
                "main",
                *extra,
            ],
            cwd=repo,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_creates_mr_only_for_clean_same_named_remote_branch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))

            result = self.run_script(
                repo,
                description,
                environment,
                "--ticket",
                "vc-1",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("MR_CREATED", result.stdout)

    def test_returns_existing_open_mr_without_creating_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            glab = Path(environment["PATH"].split(os.pathsep)[0]) / "glab"
            glab.write_text(
                "#!/bin/sh\n"
                "if [ \"$1\" = \"mr\" ] && [ \"$2\" = \"list\" ]; then\n"
                "  printf '[{\"web_url\":\"https://gitlab.example/mr/1\"}]\\n'\n"
                "else\n"
                "  printf 'UNEXPECTED_CREATE\\n'\n"
                "fi\n",
                encoding="utf-8",
            )

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("https://gitlab.example/mr/1", result.stdout)
            self.assertNotIn("UNEXPECTED_CREATE", result.stdout)

    def test_rejects_upstream_with_different_branch_name(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            git(repo, "push", "-q", "origin", "HEAD:other-branch")
            git(repo, "branch", "--set-upstream-to=origin/other-branch")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("same-named remote branch", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)

    def test_rejects_dirty_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "uncommitted.ts").write_text("export const dirty = true;\n", encoding="utf-8")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("worktree is not clean", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)

    def test_rejects_committed_but_unpushed_source_sha(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "app.ts").write_text("export const newer = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "new local commit")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("not synchronized", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)

    def test_rejects_ticket_markup_injection(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))

            result = self.run_script(
                repo,
                description,
                environment,
                "--ticket",
                "VC-1](https://example.invalid)",
            )

            self.assertEqual(result.returncode, 3)
            self.assertIn("ticket must match", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)


if __name__ == "__main__":
    unittest.main()
