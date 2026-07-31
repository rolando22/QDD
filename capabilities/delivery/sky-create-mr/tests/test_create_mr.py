from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "create-mr.sh"
SKILL = Path(__file__).parents[1] / "SKILL.md"


def git(repo: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class CreateMergeRequestTests(unittest.TestCase):
    def test_skill_documents_portable_invocation_and_identity_gate(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        for marker in (
            "[target-branch] [--title <text>] [--description-file <path>]",
            "git config --get user.name",
            "git config --get user.email",
            "Never set `user.name`",
            "it does not authorize automatic configuration",
        ):
            self.assertIn(marker, content)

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
            "  printf '%s\\0' \"$@\" > \"$GLAB_ARGS_FILE\"\n"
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
        environment["GLAB_ARGS_FILE"] = str(root / "glab.args")
        return repo, description, environment

    def created_arguments(self, environment: dict[str, str]) -> list[str]:
        raw = Path(environment["GLAB_ARGS_FILE"]).read_bytes()
        return [item.decode("utf-8") for item in raw.split(b"\0") if item]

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
            arguments = self.created_arguments(environment)
            description_index = arguments.index("--description") + 1
            self.assertEqual(
                arguments[description_index],
                "## 📌 Descripción\n"
                "Implements the requested behavior.\n\n"
                "## 🔗 Enlace a la incidencia\n"
                "[Jira - VC-1](https://jira.example.invalid/browse/VC-1)",
            )

    def test_uses_exact_description_contract_without_ticket(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            arguments = self.created_arguments(environment)
            description_index = arguments.index("--description") + 1
            self.assertEqual(
                arguments[description_index],
                "## 📌 Descripción\nImplements the requested behavior.",
            )
            self.assertNotIn("## 🔗 Enlace a la incidencia", arguments[description_index])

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

    def test_rejects_empty_description_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            description.write_text("  \n", encoding="utf-8")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("must not be empty", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)


if __name__ == "__main__":
    unittest.main()
