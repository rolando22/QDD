from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "create-mr.sh"
READBACK_SCRIPT = Path(__file__).parents[1] / "scripts" / "verify-readback.sh"
SKILL = Path(__file__).parents[1] / "SKILL.md"
ROOT = Path(__file__).parents[4]


def git(repo: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *arguments],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class CreateMergeRequestTests(unittest.TestCase):
    def test_readback_validator_emits_normalized_verified_result(self) -> None:
        payload = (
            '{"iid":1,"web_url":"https://gitlab.example/mr/1",'
            '"source_branch":"feature/vc-1","target_branch":"main",'
            '"state":"opened","sha":"abc123","title":"VC-1 Implement behavior",'
            '"description":"## 📌 Descripción\\nImplements behavior.","draft":false,"squash":false,'
            '"should_remove_source_branch":true,"pipeline":null}'
        )

        result = subprocess.run(
            [
                "bash",
                str(READBACK_SCRIPT),
                "--source",
                "feature/vc-1",
                "--target",
                "main",
                "--sha",
                "abc123",
                "--title",
                "VC-1 Implement behavior",
                "--description",
                "## 📌 Descripción\nImplements behavior.",
                "--squash",
                "false",
                "--delete-source-branch",
                "true",
                "--state-label",
                "opened",
            ],
            input=payload,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            '{"url":"https://gitlab.example/mr/1","source":"feature/vc-1",'
            '"target":"main","state":"opened","squash":false,'
            '"delete_source_branch":true,"source_sha":"abc123",'
            '"read_back":"OK","pipeline":null}',
        )

    def test_readback_validator_rejects_mismatched_sha_or_settings(self) -> None:
        payloads = {
            "sha": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"different","title":"VC-1 Implement behavior",'
                '"description":"## 📌 Descripción\\nImplements behavior.","draft":false,"squash":false,'
                '"should_remove_source_branch":true}'
            ),
            "squash": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"abc123","title":"VC-1 Implement behavior",'
                '"description":"## 📌 Descripción\\nImplements behavior.","draft":false,"squash":true,'
                '"should_remove_source_branch":true}'
            ),
            "cleanup": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"abc123","title":"VC-1 Implement behavior",'
                '"description":"## 📌 Descripción\\nImplements behavior.","draft":false,"squash":false,'
                '"should_remove_source_branch":false}'
            ),
            "description": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"abc123","title":"VC-1 Implement behavior",'
                '"description":"changed","draft":false,"squash":false,'
                '"should_remove_source_branch":true}'
            ),
            "title": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"abc123","title":"changed",'
                '"description":"## 📌 Descripción\\nImplements behavior.","draft":false,"squash":false,'
                '"should_remove_source_branch":true}'
            ),
            "draft": (
                '{"web_url":"https://gitlab.example/mr/1",'
                '"source_branch":"feature/vc-1","target_branch":"main",'
                '"state":"opened","sha":"abc123","title":"VC-1 Implement behavior",'
                '"description":"## 📌 Descripción\\nImplements behavior.","draft":true,"squash":false,'
                '"should_remove_source_branch":true}'
            ),
        }

        for mismatch, payload in payloads.items():
            with self.subTest(mismatch=mismatch):
                result = subprocess.run(
                    [
                        "bash",
                        str(READBACK_SCRIPT),
                        "--source",
                        "feature/vc-1",
                        "--target",
                        "main",
                        "--sha",
                        "abc123",
                        "--title",
                        "VC-1 Implement behavior",
                        "--description",
                        "## 📌 Descripción\nImplements behavior.",
                        "--squash",
                        "false",
                        "--delete-source-branch",
                        "true",
                        "--state-label",
                        "opened",
                    ],
                    input=payload,
                    check=False,
                    capture_output=True,
                    text=True,
                )

                self.assertEqual(result.returncode, 3)
                self.assertIn("read-back does not match", result.stderr)

    def test_skill_routes_modes_without_redundant_git_ceremony(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        for marker in (
            "## Direct invocation",
            "## Workflow invocation",
            "`--prepared-sha <sha>`",
            "`--push-policy verify-only`",
            "`scripts/render-description.sh`",
            "`scripts/verify-readback.sh`",
            "closed or merged",
        ):
            self.assertIn(marker, content)
        for ceremony in (
            "git config --get user.name",
            "git config --get user.email",
            "git log -1 --format=%B",
            "local `HEAD`, the tracking ref",
        ):
            self.assertNotIn(ceremony, content)

    def test_callers_pass_prepared_sha_and_own_only_their_push_policy(self) -> None:
        take_ticket = (ROOT / "workflows/sky-take-ticket/SKILL.md").read_text(encoding="utf-8")
        prepare_release = (ROOT / "workflows/sky-prepare-release/SKILL.md").read_text(encoding="utf-8")
        rebuild_chain = (
            ROOT / "optional/advanced/sky-rebuild-tag-chain/SKILL.md"
        ).read_text(encoding="utf-8")
        take_ticket = " ".join(take_ticket.split())
        prepare_release = " ".join(prepare_release.split())
        rebuild_chain = " ".join(rebuild_chain.split())

        self.assertIn("pass its committed `HEAD` as `--prepared-sha`", take_ticket)
        self.assertIn("default `ensure` push policy", take_ticket)
        self.assertIn("pass the prepared release commit as `--prepared-sha`", prepare_release)
        self.assertIn("default `ensure` push policy", prepare_release)
        self.assertIn("`--push-policy verify-only`", rebuild_chain)
        self.assertIn("final rebuilt branch `HEAD` as `--prepared-sha`", rebuild_chain)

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

        description = root / "description.md"
        description.write_text("Implements the requested behavior.\n", encoding="utf-8")
        environment = dict(os.environ)
        environment["PATH"] = f"{bin_dir}{os.pathsep}{environment.get('PATH', '')}"
        environment["SKY_JIRA_BROWSE_BASE_URL"] = "https://jira.example.invalid/browse"
        environment["GLAB_ARGS_FILE"] = str(root / "glab.args")
        environment["GLAB_STATE_FILE"] = str(root / "glab.state")
        environment["GLAB_LIST_JSON_FILE"] = ""
        environment["EXPECTED_SHA"] = git(repo, "rev-parse", "HEAD")
        environment["EXPECTED_TITLE"] = "VC-1 Implement behavior"
        environment["EXPECTED_DESCRIPTION"] = "## 📌 Descripción\nImplements the requested behavior."
        self.install_readback_glab(environment)
        return repo, description, environment

    def created_arguments(self, environment: dict[str, str]) -> list[str]:
        raw = Path(environment["GLAB_ARGS_FILE"]).read_bytes()
        return [item.decode("utf-8") for item in raw.split(b"\0") if item]

    def install_readback_glab(
        self,
        environment: dict[str, str],
        *,
        state: str = "opened",
        sha: str | None = None,
        squash: bool = False,
        remove_source_branch: bool = True,
        create_exit: int = 0,
    ) -> None:
        glab = Path(environment["PATH"].split(os.pathsep)[0]) / "glab"
        glab.write_text(
            "#!/bin/sh\n"
            "if [ \"$1\" = \"mr\" ] && [ \"$2\" = \"list\" ]; then\n"
            "  if [ -n \"$GLAB_LIST_JSON_FILE\" ]; then\n"
            "    cat \"$GLAB_LIST_JSON_FILE\"\n"
            "  elif [ -f \"$GLAB_STATE_FILE\" ]; then\n"
            "    printf '[{\"iid\":1,\"source_branch\":\"feature/vc-1\","
            "\"target_branch\":\"main\",\"state\":\"%s\"}]\\n'\n"
            "  else\n"
            "    printf '[]\\n'\n"
            "  fi\n"
            "elif [ \"$1\" = \"mr\" ] && [ \"$2\" = \"create\" ]; then\n"
            "  printf '%%s\\0' \"$@\" > \"$GLAB_ARGS_FILE\"\n"
            "  : > \"$GLAB_STATE_FILE\"\n"
            "  if [ %s -ne 0 ]; then exit %s; fi\n"
            "  printf 'created\\n'\n"
            "elif [ \"$1\" = \"mr\" ] && [ \"$2\" = \"view\" ]; then\n"
            "  jq -cn --arg state '%s' --arg sha '%s' "
            "--arg title \"$EXPECTED_TITLE\" --arg description \"$EXPECTED_DESCRIPTION\" "
            "--argjson squash %s --argjson cleanup %s "
            "'{iid:1,web_url:\"https://gitlab.example/mr/1\","
            "source_branch:\"feature/vc-1\",target_branch:\"main\",state:$state,sha:$sha,"
            "title:$title,description:$description,draft:false,squash:$squash,"
            "should_remove_source_branch:$cleanup,pipeline:null}'\n"
            "else\n"
            "  printf 'unexpected glab call: %%s\\n' \"$*\" >&2\n"
            "  exit 9\n"
            "fi\n"
            % (
                state,
                create_exit,
                create_exit,
                state,
                sha or environment["EXPECTED_SHA"],
                str(squash).lower(),
                str(remove_source_branch).lower(),
            ),
            encoding="utf-8",
        )
        glab.chmod(0o755)

    def run_script(
        self,
        repo: Path,
        description: Path,
        environment: dict[str, str],
        *extra: str,
    ) -> subprocess.CompletedProcess[str]:
        summary = description.read_text(encoding="utf-8").rstrip("\n")
        expected_description = f"## 📌 Descripción\n{summary}"
        if "--ticket" in extra:
            ticket = extra[extra.index("--ticket") + 1].upper()
            expected_description += (
                "\n\n## 🔗 Enlace a la incidencia\n"
                f"[Jira - {ticket}]({environment['SKY_JIRA_BROWSE_BASE_URL']}/{ticket})"
            )
        environment["EXPECTED_DESCRIPTION"] = expected_description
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
            self.assertIn('"read_back":"OK"', result.stdout)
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
            Path(environment["GLAB_STATE_FILE"]).touch()

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("https://gitlab.example/mr/1", result.stdout)
            self.assertIn('"state":"existing-open"', result.stdout)
            self.assertFalse(Path(environment["GLAB_ARGS_FILE"]).exists())

    def test_explicit_push_corrects_an_upstream_with_a_different_branch_name(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            git(repo, "push", "-q", "origin", "HEAD:other-branch")
            git(repo, "branch", "--set-upstream-to=origin/other-branch")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"),
                "origin/feature/vc-1",
            )

    def test_resolves_the_only_remote_when_source_has_no_upstream(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            git(repo, "branch", "--unset-upstream")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"),
                "origin/feature/vc-1",
            )

    def test_rejects_dirty_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "uncommitted.ts").write_text("export const dirty = true;\n", encoding="utf-8")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("worktree is not clean", result.stderr)
            self.assertNotIn("MR_CREATED", result.stdout)

    def test_workflow_prepared_sha_allows_preserved_unrelated_dirty_state(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            prepared_sha = git(repo, "rev-parse", "HEAD")
            unrelated = repo / "unrelated.local"
            unrelated.write_text("preserve me\n", encoding="utf-8")
            environment["EXPECTED_SHA"] = prepared_sha
            environment["GLAB_STATE_FILE"] = str(Path(directory) / "glab.state")
            self.install_readback_glab(environment)

            result = self.run_script(
                repo,
                description,
                environment,
                "--prepared-sha",
                prepared_sha,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "preserve me\n")
            self.assertIn("?? unrelated.local", git(repo, "status", "--short"))

    def test_workflow_prepared_sha_must_equal_current_head(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "unrelated.local").write_text("preserve me\n", encoding="utf-8")

            result = self.run_script(
                repo,
                description,
                environment,
                "--prepared-sha",
                "0" * 40,
            )

            self.assertEqual(result.returncode, 3)
            self.assertIn("prepared SHA does not match current HEAD", result.stderr)

    def test_rejects_additional_heading_before_pushing_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "app.ts").write_text("export const newer = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "new local commit")
            remote_before = git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1")
            description.write_text("Implements behavior.\n\n## Internal details\nNothing else.\n", encoding="utf-8")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("must not contain headings", result.stderr)
            self.assertEqual(
                git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1"),
                remote_before,
            )

    def test_allows_business_summary_that_mentions_a_processing_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            description.write_text("Optimiza el pipeline de procesamiento de pagos.\n", encoding="utf-8")
            environment["EXPECTED_SHA"] = git(repo, "rev-parse", "HEAD")
            environment["GLAB_STATE_FILE"] = str(Path(directory) / "glab.state")
            self.install_readback_glab(environment)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)

    def test_pushes_committed_source_head_and_reads_back_exact_sha(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "app.ts").write_text("export const newer = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "new local commit")

            environment["EXPECTED_SHA"] = git(repo, "rev-parse", "HEAD")
            environment["GLAB_STATE_FILE"] = str(Path(directory) / "glab.state")
            self.install_readback_glab(environment)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1"),
                environment["EXPECTED_SHA"],
            )
            self.assertIn('"source_sha":"%s"' % environment["EXPECTED_SHA"], result.stdout)
            self.assertIn('"read_back":"OK"', result.stdout)

    def test_verify_only_blocks_when_remote_source_sha_does_not_match(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            (repo / "app.ts").write_text("export const newer = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "new local commit")
            local_sha = git(repo, "rev-parse", "HEAD")
            remote_sha = git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1")

            result = self.run_script(
                repo,
                description,
                environment,
                "--push-policy",
                "verify-only",
            )

            self.assertEqual(result.returncode, 3)
            self.assertIn("remote source SHA does not match expected HEAD", result.stderr)
            self.assertEqual(git(repo, "rev-parse", "HEAD"), local_sha)
            self.assertEqual(
                git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1"),
                remote_sha,
            )

    def test_passes_explicit_false_defaults_for_squash_and_true_for_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            environment["EXPECTED_SHA"] = git(repo, "rev-parse", "HEAD")
            environment["GLAB_STATE_FILE"] = str(Path(directory) / "glab.state")
            self.install_readback_glab(environment)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            arguments = self.created_arguments(environment)
            self.assertIn("--squash-before-merge=false", arguments)
            self.assertIn("--remove-source-branch=true", arguments)
            self.assertIn(str(Path(repo).parent / "remote.git"), arguments)

    def test_passes_requested_true_squash_and_false_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            self.install_readback_glab(
                environment,
                squash=True,
                remove_source_branch=False,
            )

            result = self.run_script(
                repo,
                description,
                environment,
                "--squash",
                "--keep-source-branch",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            arguments = self.created_arguments(environment)
            self.assertIn("--squash-before-merge=true", arguments)
            self.assertIn("--remove-source-branch=false", arguments)

    def test_blocks_ambiguous_multiple_open_mrs_for_exact_pair(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            lookup = Path(directory) / "lookup.json"
            lookup.write_text(
                '[{"iid":1,"source_branch":"feature/vc-1",'
                '"target_branch":"main","state":"opened"},'
                '{"iid":2,"source_branch":"feature/vc-1",'
                '"target_branch":"main","state":"opened"}]\n',
                encoding="utf-8",
            )
            environment["GLAB_LIST_JSON_FILE"] = str(lookup)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("multiple open", result.stderr)
            self.assertFalse(Path(environment["GLAB_ARGS_FILE"]).exists())

    def test_rejects_lookup_entry_outside_exact_source_target_pair(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            lookup = Path(directory) / "lookup.json"
            lookup.write_text(
                '[{"iid":1,"source_branch":"feature/vc-1",'
                '"target_branch":"develop","state":"opened"}]\n',
                encoding="utf-8",
            )
            environment["GLAB_LIST_JSON_FILE"] = str(lookup)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("exact source/target pair", result.stderr)

    def test_rejects_malformed_lookup_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            lookup = Path(directory) / "lookup.json"
            lookup.write_text("not-json\n", encoding="utf-8")
            environment["GLAB_LIST_JSON_FILE"] = str(lookup)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("invalid JSON", result.stderr)

    def test_blocks_when_exact_pair_has_closed_or_merged_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            remote_sha = git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1")
            (repo / "app.ts").write_text("export const newer = true;\n", encoding="utf-8")
            git(repo, "add", "app.ts")
            git(repo, "commit", "-qm", "new local commit")
            environment["EXPECTED_SHA"] = git(repo, "rev-parse", "HEAD")
            environment["GLAB_STATE_FILE"] = str(Path(directory) / "glab.state")
            Path(environment["GLAB_STATE_FILE"]).touch()
            self.install_readback_glab(environment, state="merged")

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 3)
            self.assertIn("closed or merged", result.stderr)
            self.assertFalse(Path(environment["GLAB_ARGS_FILE"]).exists())
            self.assertEqual(
                git(repo, "rev-parse", "refs/remotes/origin/feature/vc-1"),
                remote_sha,
            )

    def test_reuses_one_open_mr_even_when_pair_has_older_merged_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            lookup = Path(directory) / "lookup.json"
            lookup.write_text(
                '[{"iid":1,"source_branch":"feature/vc-1",'
                '"target_branch":"main","state":"opened"},'
                '{"iid":2,"source_branch":"feature/vc-1",'
                '"target_branch":"main","state":"merged"}]\n',
                encoding="utf-8",
            )
            environment["GLAB_LIST_JSON_FILE"] = str(lookup)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"state":"existing-open"', result.stdout)

    def test_recovers_idempotently_when_create_races_with_another_creator(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo, description, environment = self.make_repo(Path(directory))
            self.install_readback_glab(environment, create_exit=1)

            result = self.run_script(repo, description, environment)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"state":"existing-open"', result.stdout)
            self.assertIn('"read_back":"OK"', result.stdout)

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
