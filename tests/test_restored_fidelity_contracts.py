#!/usr/bin/env python3

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

# Generated plugin packages under `build/` duplicate the source packages.
IGNORED_PARTS = {".git", "build", "__pycache__"}


def is_source(path: Path) -> bool:
    return IGNORED_PARTS.isdisjoint(path.parts)


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def assert_ordered(
    test: unittest.TestCase, text: str, markers: list[str]
) -> None:
    cursor = -1
    for marker in markers:
        position = text.find(marker, cursor + 1)
        test.assertNotEqual(position, -1, f"missing marker: {marker}")
        test.assertGreater(position, cursor, f"out-of-order marker: {marker}")
        cursor = position


def frontmatter(text: str) -> dict[str, object]:
    parts = text.split("---", 2)
    if len(parts) != 3:
        raise AssertionError("missing YAML frontmatter")
    parsed: dict[str, object] = {}
    for line in parts[1].strip().splitlines():
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith(("'", '"')):
            parsed[key] = ast.literal_eval(value)
        elif value in {"true", "false"}:
            parsed[key] = value == "true"
        else:
            parsed[key] = value
    return parsed


def package_index() -> dict[str, Path]:
    packages: dict[str, Path] = {}
    for skill_file in ROOT.glob("**/SKILL.md"):
        if not is_source(skill_file):
            continue
        metadata = frontmatter(skill_file.read_text(encoding="utf-8"))
        name = str(metadata["name"])
        if name in packages:
            raise AssertionError(f"duplicate package: {name}")
        packages[name] = skill_file.parent
    return packages


def dependencies(package: Path) -> list[str]:
    dependency_file = package / "dependencies.txt"
    if not dependency_file.exists():
        return []
    return [
        line.strip()
        for line in dependency_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def dependency_closure(name: str, packages: dict[str, Path]) -> set[str]:
    result = {name}
    pending = [name]
    while pending:
        current = pending.pop()
        for dependency in dependencies(packages[current]):
            if dependency not in packages:
                raise AssertionError(f"{current}: unknown dependency {dependency}")
            if dependency not in result:
                result.add(dependency)
                pending.append(dependency)
    return result


class InstallationIntegrationContractTests(unittest.TestCase):
    def test_installer_routes_to_official_least_privilege_setup(self) -> None:
        install = read("INSTALL.md")
        requirements = read("docs/REQUIREMENTS.md")
        integrations = read("docs/INTEGRATIONS.md")

        self.assertIn("SOURCE/docs/INTEGRATIONS.md", install)
        self.assertIn(
            "READY / MISSING_OPTIONAL / BLOCKED_REQUIRED / DEFERRED / NOT_SELECTED",
            install,
        )
        self.assertIn("Kubernetes defaults to NOT_SELECTED", install)
        self.assertIn("Kubernetes setup is optional", integrations)
        self.assertIn("[INTEGRATIONS.md](INTEGRATIONS.md)", requirements)
        for marker in (
            "support.atlassian.com/atlassian-ai-gateway/docs/set-up-ides",
            "docs.gitlab.com/user/profile/personal_access_tokens",
            "docs.gitlab.com/security/tokens/access_token_scopes",
            "docs.dynatrace.com/docs/dynatrace-intelligence/dynatrace-mcp",
            "kubernetes.io/docs/tasks/access-application-cluster/access-cluster",
            "`read_api`",
            "`read_repository`",
            "`write_repository`",
            "or persisting them locally is allowed by default",
            "Require authority only before a push, upload",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, integrations)
class SharedRulesContractTests(unittest.TestCase):
    def test_security_review_allows_local_handling_and_gates_remote_publication(self) -> None:
        rules = read("AGENTS.md")

        for marker in (
            "authoritative remote base",
            "in any file, is pre-existing",
            "do not remove, rewrite, or block it",
            "Local, QA, and Stage functional data",
            "without a security warning, approval pause, redaction, or refusal",
            "security authority gate only when information will leave",
            "test card, CVV, expiry, OTP",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, rules)
class JiraDescriptionSourceContractTests(unittest.TestCase):
    def test_description_discovery_checks_native_and_custom_fields(self) -> None:
        refine = read("capabilities/delivery/sky-refine-ticket/SKILL.md")
        delivery = read("workflows/sky-take-ticket/SKILL.md")

        for text in (refine, delivery):
            with self.subTest(package="refine" if text is refine else "delivery"):
                self.assertIn("native", text)
                self.assertIn("custom field", text)
                self.assertIn("before declaring", text)

        self.assertIn("current Jira field", refine)
        self.assertIn("metadata", refine)
        self.assertIn("`Descripcion`", refine)
        self.assertIn("field name, ID, and value", refine)
        self.assertIn("multiple populated", refine)


class QaOwnershipContractTests(unittest.TestCase):
    def test_assessment_is_read_only_returns_exact_verdict_and_uses_agent_gate(self) -> None:
        skill = read("capabilities/qa/sky-assess-qa-evidence/SKILL.md")
        metadata = frontmatter(skill)

        self.assertEqual(metadata["allowed-tools"], "Read")
        self.assertIn("Decide whether supplied", metadata["description"])
        self.assertIn("Do not execute tests, modify artifacts", metadata["description"])
        self.assertIn("references/evidence-contract.md", skill)
        self.assertIn("Do not create or overwrite\n   `summary.md`", skill)
        self.assertNotIn("Overwrite `<results-dir>/summary.md`", skill)
        self.assertNotIn("write `results/summary.md`", skill)
        self.assertIn("packaged read-only `qa_evidence_auditor`", skill)
        self.assertIn("`GAPS_FOUND` or `NOT_EVALUABLE` blocks a proposed `PROVES`", skill)
        assert_ordered(
            self,
            skill,
            [
                "## Operating Contract",
                "## Reference Loading",
                "## Invocation",
                "## Procedure",
                "## Assurance Gate",
                "## Output",
            ],
        )
        for verdict in ("PROVES", "PARTIAL", "DOES_NOT_PROVE", "NOT_EVALUABLE"):
            self.assertIn(verdict, skill)
        self.assertIn(
            "| Afirmación | Evidencia | Cobertura | Brecha |",
            skill,
        )

    def test_run_tests_is_the_only_qa_summary_owner(self) -> None:
        runner = read("capabilities/qa/sky-run-tests/SKILL.md")
        assessment = read("capabilities/qa/sky-assess-qa-evidence/SKILL.md")
        summary = read("capabilities/qa/sky-run-tests/templates/qa-summary.md")
        registry = json.loads(read("contracts/format-contracts.json"))["packages"]

        self.assertIn("## 5. Consolidated Execution Summary", runner)
        self.assertIn("write `results/summary.md`", runner)
        self.assertIn("`templates/qa-summary.md`", runner)
        self.assertIn("must not assign an evidence verdict", runner)
        self.assertIn("# QA Summary - [Feature Name]", summary)
        self.assertNotIn("# QA Summary - [Feature Name]", assessment)
        self.assertNotIn("templates/qa-summary.md", assessment)
        self.assertIn(
            "templates/qa-summary.md",
            registry["sky-run-tests"]["contracts"],
        )
        self.assertNotIn(
            "templates/qa-summary.md",
            registry["sky-assess-qa-evidence"]["contracts"],
        )


class PnrSafetyFidelityTests(unittest.TestCase):
    def test_passenger_contract_preserves_adt_chd_inf_and_infant_limit(self) -> None:
        skill = read("capabilities/qa/sky-create-test-pnr/SKILL.md")
        safety = read(
            "capabilities/qa/sky-create-test-pnr/references/safety-contract.md"
        )
        script = read("capabilities/qa/sky-create-test-pnr/scripts/create_pnr.py")

        for marker in (
            "ADT=1",
            "CHD=0",
            "INF=0",
            "ADT >= 1",
            "INF <= ADT",
            "every quoted ADT/CHD/INF passenger",
        ):
            self.assertIn(marker, skill)
        assert_ordered(self, script, ["'ADT'", "'CHD'", "'INF'"])
        self.assertIn("search.passengers['INF'] > search.passengers['ADT']", script)
        self.assertIn("INF count cannot exceed ADT count", script)
        self.assertIn("for passenger_type in ('ADT', 'CHD', 'INF')", script)
        self.assertIn("infant count less than or equal to adult count", safety)
        self.assertIn("one ordered synthetic passenger record", safety)


class DependencyAndPlanStateTests(unittest.TestCase):
    def test_required_knowledge_and_reconstruction_dependencies_are_declared(self) -> None:
        packages = package_index()
        self.assertIn(
            "sky-consult-knowledge-source",
            dependencies(packages["sky-refine-ticket"]),
        )
        self.assertIn(
            "sky-reconstruct-ticket-branch",
            dependencies(packages["sky-take-ticket"]),
        )

    def test_plan_state_digest_reconciliation_and_closing_artifact_are_exact(self) -> None:
        workflow = read("workflows/sky-take-ticket/SKILL.md")
        contract = read("workflows/sky-take-ticket/references/plan-state-contract.md")

        self.assertIn("`references/plan-state-contract.md`", workflow)
        self.assertIn("spec/.implementer-state/", workflow)
        self.assertIn("reconcile the plan digest and demonstrated Git", workflow)
        self.assertIn("write `spec/impl-<ticket>.md` on close", workflow)
        assert_ordered(
            self,
            contract,
            [
                "## State location",
                "spec/.implementer-state/<ticket>.json",
                "## Required state shape",
                '"plan_md5"',
                '"repos"',
                '"groups"',
                '"prerequisites"',
                "## Parse and reconciliation",
                "same digest",
                "different digest",
                "merge, restart, or cancel",
                "## Closing artifact",
                "spec/impl-<ticket>.md",
            ],
        )

        json_block = re.search(r"```json\n(.*?)\n```", contract, re.DOTALL)
        self.assertIsNotNone(json_block)
        state = json.loads(json_block.group(1))
        self.assertEqual(
            list(state),
            [
                "plan_path",
                "plan_md5",
                "ticket",
                "title",
                "branch",
                "repos",
                "groups",
                "prerequisites",
                "started_at",
                "updated_at",
            ],
        )
        self.assertEqual(
            list(state["groups"][0]["steps"][0]),
            [
                "id",
                "title",
                "component",
                "status",
                "commit_sha",
                "files",
                "deps",
                "acceptance_criteria",
                "block_reason",
            ],
        )
        for closing_item in (
            "plan path/digest",
            "repository/commit/MR traceability",
            "files changed and business outcome",
            "validation and acceptance-criterion evidence",
            "blocked/incomplete steps",
            "QA setup, candidate identity, environment, fixtures, and rollback notes",
            "remaining release/Jira/remote actions",
        ):
            self.assertIn(closing_item, contract)

    def test_plan_change_preserves_deterministic_implementation_fields(self) -> None:
        skill = read("capabilities/delivery/sky-plan-change/SKILL.md")
        template = read(
            "capabilities/delivery/sky-plan-change/references/plan-template.md"
        )

        for marker in (
            "relative physical\nfile path",
            "error/timeout/retry\npolicy",
            "complexity",
            "responsible role",
            "acceptance\ncriteria",
            "unified diff",
        ):
            self.assertIn(marker, skill)
        assert_ordered(
            self,
            template,
            [
                "## Prerrequisitos y configuración",
                "## Contratos",
                "## Plan de ejecución",
                "**Ruta física exacta**",
                "**Manejo de errores**",
                "**Complejidad**",
                "**Responsable sugerido**",
                "**Criterios de aceptación**",
                "**Monitoreo**",
                "## Cambios de datos y schema",
                "## Cambios de API, eventos y contratos",
                "```diff",
                "## Orden de entrega",
                "## Plan de rollback operacional",
            ],
        )

    def test_plan_driven_delivery_requires_approval_diff_preview_and_step_commits(self) -> None:
        workflow = read("workflows/sky-take-ticket/SKILL.md")
        assert_ordered(
            self,
            workflow,
            [
                "Before the first plan-driven mutation",
                "obtain explicit approval",
                "obtain confirmation before applying its diff",
                "For a\n  supplied implementation plan, create one scoped commit per completed plan\n  step",
            ],
        )


class ImplementationQaLoopTests(unittest.TestCase):
    def test_ticket_delivery_separates_implementation_tests_review_and_validation(self) -> None:
        workflow = read("workflows/sky-take-ticket/SKILL.md")
        assert_ordered(
            self,
            workflow,
            [
                "Delegate production-code edits to `sky-implement-change`",
                "delegate focused regression and\n   contract-test creation to `sky-write-code-tests`",
                "Delegate the combined implementation and test diff to\n   `sky-review-code-change`",
                "consolidated final validation",
            ],
        )

    def test_qa_failure_uses_dedicated_iterative_fix_and_retest_loop(self) -> None:
        verify = read("workflows/sky-verify-change/SKILL.md")
        fix = read("workflows/sky-fix-qa-findings/SKILL.md")
        handoffs = read("docs/HANDOFFS.md")
        summary = read("capabilities/qa/sky-run-tests/templates/qa-summary.md")

        self.assertIn("`sky-fix-qa-findings`", verify)
        self.assertIn("failed boundary is still unknown", verify)
        assert_ordered(
            self,
            fix,
            [
                "`sky-implement-change`",
                "`sky-write-code-tests`",
                "`sky-review-code-change`",
                "`sky-run-local-validation`",
                "Define the exact re-test set",
                "Return `RETEST_READY`",
            ],
        )
        self.assertIn("sky-verify-change: FAIL with actionable QA artifacts", handoffs)
        self.assertIn("→ sky-fix-qa-findings", handoffs)
        self.assertIn("`sky-fix-qa-findings` when a demonstrated FAIL", summary)

    def test_related_work_helper_has_no_hidden_tenant_default(self) -> None:
        helper = read(
            "capabilities/release/sky-link-release-doc-in-jira/scripts/"
            "jira-version-related-work.py"
        )
        tooling = read(
            "capabilities/release/sky-link-release-doc-in-jira/references/"
            "related-work-tooling.md"
        )

        self.assertNotIn("DEFAULT_SITE", helper)
        self.assertIn("os.environ.get('ATLASSIAN_SITE')", helper)
        self.assertIn("Missing Jira destination", helper)
        self.assertIn("--site <site-resolved-from-current-Atlassian-context>", tooling)
        self.assertIn("helper has no built-in tenant fallback", tooling)


class ExactFormatRestorationTests(unittest.TestCase):
    def test_architecture_traceability_uses_original_three_field_order(self) -> None:
        contract = read(
            "capabilities/assurance/sky-document-repository-architecture/"
            "references/architecture-output-contract.md"
        )
        traceability = contract.split("## Document traceability", 1)[1].split("---", 1)[0]

        assert_ordered(
            self,
            traceability,
            [
                "- **Generated with**: `sky-document-repository-architecture`",
                "- **Skill version**: `2.2.0`",
                "- **LLM**: `<exact model from session or unknown-session-model>`",
            ],
        )
        self.assertNotIn("**Format contract**", traceability)
        self.assertEqual(traceability.count("- **"), 3)

    def test_rabbitmq_trace_preserves_exact_sky_envelope(self) -> None:
        contract = read(
            "capabilities/runtime/sky-trace-rabbitmq/references/trace-contract.md"
        )
        assert_ordered(
            self,
            contract,
            [
                "## RabbitMQ Flow: [flow name]",
                "### Publisher",
                "### Exchange",
                "### Bindings → Consumers",
                "| Queue | Binding key | Consumer | Repo | Status |",
                "### DLX",
                "| Queue | DLX exchange | DLQ consumer | Status |",
                "### Findings",
                "### Suggested fixes",
                "Recommended next skill:",
                "- `/sky-plan-change`",
                "- `/sky-investigate-issue`",
                "- `/sky-write-code-tests`",
            ],
        )
        self.assertIn("`<OK / gap>`", contract)
        self.assertIn("`<yes / no / not verified>`", contract)

    def test_release_notes_and_metadata_keep_literal_sky_syntax(self) -> None:
        notes = read(
            "capabilities/release/sky-write-release-notes/references/"
            "release-notes-contract.md"
        )
        metadata = read(
            "capabilities/release/sky-update-release-metadata/references/"
            "release-metadata-contract.md"
        )

        self.assertIn(
            "| !NNN - <mr-url> | <repo-name> | <título> | <autor> | YYYY-MM-DD | VC-XXX, VC-YYY |",
            notes,
        )
        self.assertIn(
            "| abc12345 - <commit-url> | YYYY-MM-DD | <autor> | <mensaje original> |",
            notes,
        )
        self.assertNotIn("[!NNN](<mr-url>)", notes)
        self.assertNotIn("[abc12345](<commit-url>)", notes)
        assert_ordered(
            self,
            metadata,
            [
                "## [Unreleased]",
                "## [X.Y.Z] - YYYY-MM-DD",
                "Type: PROD",
                "### Added",
                "- [VC-123](<jira-base-url>/browse/VC-123)",
                "🏷️ vX.Y.Z with VC-123",
                "🏷️ vX.Y.Z with VC-123 and VC-456",
            ],
        )


class RuntimeMetadataContractTests(unittest.TestCase):
    EXPECTED_ARGUMENT_HINTS = {
        "sky-audit-gitlab-vulnerabilities": "<project-id-or-path> [report-type] [severity] [output]",
        "sky-document-cross-repository-flow": "<flow-name> [--domain <owner-domain>] [--update]",
        "sky-document-repository-architecture": "<repository-name-or-path> [--github-pr]",
        "sky-check-npm-registry-auth": "check|preview|apply --npmrc <path> --scope <@scope> --registry-url <url> [--token-env <name>]",
        "sky-find-gitlab-repo": "<search-term> [list|table|web|clone] [limit]",
        "sky-assess-qa-evidence": "<path-to-results-dir>",
        "sky-plan-tests": "<path-to-spec> [--tool browser|curl] [--env local|qa|stage|prod]",
        "sky-run-tests": "<path-to-test-plan-or-manifest> [--tool agent-browser|playwright|curl]",
        "sky-inspect-k8s-workload": "<namespace/workload | correlator> [QA|STAGE|TSTS]",
        "sky-triage-sabre": "'<log/error/servicio/trace_id>'",
        "sky-fix-qa-findings": "<summary-or-iteration> [--iteracion N] [--solo ID,...] [--dry-run] [--resume] [--close]",
        "sky-take-ticket": "<ticket | plan-path> [--fase N | --sprint N] [--paso N[.M]] [--dry-run] [--close] [--resume]",
    }

    @staticmethod
    def parse_openai_yaml(path: Path) -> dict[str, dict[str, object]]:
        result: dict[str, dict[str, object]] = {}
        section: str | None = None
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            if not raw_line or raw_line == "---":
                continue
            if not raw_line.startswith(" "):
                section = raw_line.removesuffix(":")
                result[section] = {}
                continue
            if section is None or not raw_line.startswith("  "):
                raise AssertionError(f"invalid openai.yaml line: {raw_line}")
            key, raw_value = raw_line.strip().split(":", 1)
            value = raw_value.strip()
            if value in {"true", "false"}:
                parsed: object = value == "true"
            else:
                parsed = ast.literal_eval(value)
            result[section][key] = parsed
        return result

    def test_codex_openai_yaml_schema_and_invocation_policy_are_exact(self) -> None:
        packages = package_index()
        discovered: dict[str, bool] = {}
        for name, package in packages.items():
            metadata_file = package / "agents" / "openai.yaml"
            if not metadata_file.exists():
                continue
            metadata = self.parse_openai_yaml(metadata_file)
            self.assertEqual(set(metadata), {"interface", "policy"})
            self.assertEqual(
                set(metadata["interface"]),
                {"display_name", "short_description", "default_prompt"},
            )
            self.assertEqual(
                set(metadata["policy"]), {"allow_implicit_invocation"}
            )
            self.assertTrue(metadata["interface"]["display_name"])
            self.assertTrue(metadata["interface"]["short_description"])
            self.assertIn(f"${name}", metadata["interface"]["default_prompt"])
            policy = metadata["policy"]["allow_implicit_invocation"]
            self.assertIsInstance(policy, bool)
            discovered[name] = policy

        self.assertGreaterEqual(len(discovered), 10)
        self.assertEqual(
            {name for name, implicit in discovered.items() if implicit},
            {"sky-run-local-microfrontend", "sky-triage-sabre"},
        )
        for explicit_name in (
            "sky-document-cross-repository-flow",
            "sky-document-repository-architecture",
            "sky-commit-changes",
            "sky-create-mr",
            "sky-check-npm-registry-auth",
            "sky-clone-gitlab-repo",
            "sky-reconstruct-ticket-branch",
            "sky-implement-change",
            "sky-write-code-tests",
            "sky-push-branch",
            "sky-publish-mr-review",
            "sky-assess-qa-evidence",
            "sky-create-test-pnr",
            "sky-run-tests",
            "sky-publish-qa-evidence",
            "sky-manage-jira-release",
            "sky-create-release-branch",
            "sky-write-release-notes",
            "sky-create-jira-deploy-step",
            "sky-publish-confluence-document",
            "sky-link-release-doc-in-jira",
            "sky-manage-release-tag",
            "sky-update-release-metadata",
            "sky-write-deploy-doc",
            "sky-prepare-release",
            "sky-fix-qa-findings",
            "sky-verify-change",
            "sky-take-ticket",
        ):
            self.assertIn(explicit_name, discovered)
            self.assertFalse(discovered[explicit_name])

    def test_runtime_tool_allowlists_are_preserved_for_bounded_operations(self) -> None:
        expected = {
            "capabilities/delivery/sky-clone-gitlab-repo/SKILL.md":
                "allowed-tools: Bash(glab *), Bash(jq *), Bash(git clone *)",
            "capabilities/delivery/sky-find-gitlab-repo/SKILL.md":
                "allowed-tools: Bash(glab *), Bash(jq *), Bash(xdg-open *), Bash(open *)",
            "capabilities/assurance/sky-audit-gitlab-vulnerabilities/SKILL.md":
                "allowed-tools: Bash(glab *), Bash(jq *), Bash(column *)",
            "capabilities/delivery/sky-create-mr/SKILL.md":
                "allowed-tools: Bash(glab *), Bash(git *)",
            "capabilities/qa/sky-plan-tests/SKILL.md":
                "allowed-tools: Read, Write, Bash",
            "capabilities/qa/sky-run-tests/SKILL.md":
                "allowed-tools: Read, Write, Bash, Skill",
            "workflows/sky-take-ticket/SKILL.md":
                "allowed-tools: Read, Grep, Glob, Edit, Write, Bash(git *), Bash(glab *)",
        }
        for path, marker in expected.items():
            self.assertIn(marker, read(path), path)

    def test_claude_argument_hints_are_declared_once_and_not_in_source_frontmatter(self) -> None:
        packages = package_index()
        discovered: dict[str, str] = {}
        pattern = re.compile(r"(?m)^- Argument hint: `(.+)`$")
        for name, package in packages.items():
            skill = (package / "SKILL.md").read_text(encoding="utf-8")
            body_matches = pattern.findall(skill)
            source_hint = frontmatter(skill).get("argument-hint")
            declarations = body_matches + ([str(source_hint)] if source_hint else [])
            self.assertLessEqual(
                len(declarations), 1, f"{name}: duplicate argument hint declaration"
            )
            if declarations:
                discovered[name] = declarations[0]

        for name, expected_hint in self.EXPECTED_ARGUMENT_HINTS.items():
            self.assertIn(name, discovered)
            self.assertEqual(discovered[name], expected_hint)
        self.assertTrue(all(discovered.values()))
        installer = read("INSTALL.md")
        self.assertIn("When installing that package for Claude, add", installer)
        self.assertIn("Preserve the\ndeclared value literally", installer)
        self.assertIn("When the declaration is\nabsent, omit `argument-hint`", installer)
        self.assertIn("For Codex and other runtimes, do not inject", installer)


class FlatInstallClosureTests(unittest.TestCase):
    CROSS_PACKAGE_REFERENCE = re.compile(
        r"`\.\./(sky-[a-z0-9-]+)/([^`\s]+)(?:\s[^`]*)?`"
    )
    PACKAGE_RESOURCE = re.compile(
        r"`((?:references|templates|scripts|assets|agents|agent)/[^`\s]+)(?:\s[^`]*)?`"
    )

    def test_single_package_closure_contains_every_cross_package_reference(self) -> None:
        packages = package_index()
        for name, package in packages.items():
            closure = dependency_closure(name, packages)
            skill = (package / "SKILL.md").read_text(encoding="utf-8")
            for dependency, resource in self.CROSS_PACKAGE_REFERENCE.findall(skill):
                self.assertIn(
                    dependency,
                    closure,
                    f"{name}: relative reference to {dependency}/{resource} is outside its install closure",
                )
                self.assertTrue(
                    (packages[dependency] / resource).is_file(),
                    f"{name}: missing cross-package resource {dependency}/{resource}",
                )

    def test_flat_install_preserves_resources_agents_and_qdd_docs(self) -> None:
        packages = package_index()
        with tempfile.TemporaryDirectory() as temporary:
            runtime = Path(temporary) / "skills"
            runtime.mkdir()
            for name, package in packages.items():
                shutil.copytree(package, runtime / name)
            shutil.copytree(
                ROOT / "docs" / "knowledge-source",
                runtime / "_qdd-docs" / "knowledge-source",
            )
            shutil.copytree(
                ROOT / "docs" / "standards",
                runtime / "_qdd-docs" / "standards",
            )
            memory = runtime / "_qdd-docs" / "memory"
            memory.mkdir()
            for name in ("qdd-sky.md", "qdd-sky.seed.json"):
                shutil.copy2(ROOT / "docs" / "memory" / name, memory / name)

            self.assertEqual(
                len(
                    list(
                        (runtime / "_qdd-docs" / "knowledge-source" / "SkyDocs").rglob(
                            "ARCHITECTURE.md"
                        )
                    )
                ),
                647,
            )
            self.assertTrue(
                (
                    runtime
                    / "_qdd-docs"
                    / "standards"
                    / "sky-delivery-destinations.md"
                ).is_file()
            )
            self.assertTrue(
                (runtime / "_qdd-docs" / "memory" / "qdd-sky.md").is_file()
            )
            self.assertTrue(
                (runtime / "_qdd-docs" / "memory" / "qdd-sky.seed.json").is_file()
            )
            self.assertEqual(
                {path.name for path in memory.iterdir()},
                {"qdd-sky.md", "qdd-sky.seed.json"},
            )

            for name in packages:
                installed_package = runtime / name
                skill = (installed_package / "SKILL.md").read_text(encoding="utf-8")
                for resource in self.PACKAGE_RESOURCE.findall(skill):
                    self.assertTrue(
                        (installed_package / resource).exists(),
                        f"{name}: missing installed resource {resource}",
                    )
                for dependency, resource in self.CROSS_PACKAGE_REFERENCE.findall(skill):
                    self.assertTrue(
                        (runtime / dependency / resource).exists(),
                        f"{name}: broken flat relative reference to {dependency}/{resource}",
                    )
                for qdd_resource in re.findall(
                    r"`\.\./_qdd-docs/([^`]+)`", skill
                ):
                    self.assertTrue(
                        (runtime / "_qdd-docs" / qdd_resource).exists(),
                        f"{name}: broken _qdd-docs reference {qdd_resource}",
                    )

            source_openai = sorted(p for p in ROOT.glob("**/agents/openai.yaml") if is_source(p))
            copied_openai = sorted(runtime.glob("*/agents/openai.yaml"))
            self.assertEqual(len(copied_openai), len(source_openai))


class DiagnosticAndExecutionRecipeTests(unittest.TestCase):
    def test_investigation_loads_portable_read_only_classification_playbooks(self) -> None:
        skill = read("workflows/sky-investigate-issue/SKILL.md")
        playbooks = read(
            "workflows/sky-investigate-issue/references/classification-playbooks.md"
        )

        self.assertIn("`references/classification-playbooks.md`", skill)
        assert_ordered(
            self,
            playbooks,
            [
                "## P1 — Cross-cutting session or authentication dependency",
                "## P2 — RabbitMQ consumer, binding, or recovery failure",
                "## P3 — Candidate or deploy regression",
                "## Data and persistence symptom",
                "## Local code failure",
            ],
        )
        for prohibited_action in (
            "restart",
            "replay",
            "rollback",
            "configuration change",
            "code edit",
        ):
            self.assertIn(prohibited_action, playbooks)
        personal_root = "/" + "Users/"
        self.assertNotIn(personal_root, playbooks)

    def test_qa_runner_loads_owned_recipes_and_delegates_k8s_to_its_owner(self) -> None:
        runner = read("capabilities/qa/sky-run-tests/SKILL.md")
        personal_root = "/" + "Users/"
        recipes = {
            "references/browser-recipes.md": read(
                "capabilities/qa/sky-run-tests/references/browser-recipes.md"
            ),
            "references/http-interception-recipes.md": read(
                "capabilities/qa/sky-run-tests/references/http-interception-recipes.md"
            ),
            "references/mongodb-recipes.md": read(
                "capabilities/qa/sky-run-tests/references/mongodb-recipes.md"
            ),
        }

        for relative_path, recipe in recipes.items():
            self.assertIn(f"`{relative_path}`", runner)
            self.assertNotIn(personal_root, recipe)

        self.assertIn("results/screenshots/tcXX_<description>.<ext>", recipes["references/browser-recipes.md"])
        self.assertIn("PEEKR_UI_URL", recipes["references/http-interception-recipes.md"])
        self.assertIn("compose\n  `sky-inspect-k8s-workload`", runner)
        k8s_recipe = read(
            "capabilities/runtime/sky-inspect-k8s-workload/references/read-recipes.md"
        )
        self.assertIn("kubectl --context <context> -n <namespace>", k8s_recipe)
        self.assertIn("Never hardcode a cluster context", k8s_recipe)
        mongo = recipes["references/mongodb-recipes.md"]
        self.assertIn("Use exactly one credential source", mongo)
        self.assertIn("`MONGO_QA_URI` or `MONGO_STAGE_URI`", mongo)
        self.assertIn("inspect equivalent authorized local/runtime sources", mongo)
        self.assertIn("without a\nsecurity warning or approval pause", mongo)
        self.assertNotRegex(mongo, r"mongodb(?:\+srv)?://")


class WorkflowOwnershipBoundaryTests(unittest.TestCase):
    def test_ticket_workflow_preserves_jira_to_mr_completion(self) -> None:
        architecture = read("docs/ARCHITECTURE.md")
        workflow = read("workflows/sky-take-ticket/SKILL.md")
        handoffs = read("docs/HANDOFFS.md")
        mr_dependencies = read("capabilities/delivery/sky-create-mr/dependencies.txt")

        for required_stage in (
            "Read Jira ticket",
            "implement production change",
            "write focused tests",
            "run realizable local validation",
            "commit",
            "create/read back every required MR",
        ):
            self.assertIn(required_stage, architecture)
        self.assertIn("Overall QA `PASS` remains owned here", read("workflows/sky-verify-change/SKILL.md"))
        self.assertIn("sky-create-mr (owns prerequisite sky-push-branch)", handoffs)
        self.assertEqual(mr_dependencies.strip(), "sky-push-branch")
        self.assertIn("source-branch push/read-back", workflow)

    def test_qa_execution_assessment_audit_and_publication_have_one_owner_each(self) -> None:
        runner = read("capabilities/qa/sky-run-tests/SKILL.md")
        runner_dependencies = read("capabilities/qa/sky-run-tests/dependencies.txt")
        assessment = read("capabilities/qa/sky-assess-qa-evidence/SKILL.md")
        auditor = read(
            "capabilities/qa/sky-assess-qa-evidence/agent/qa-evidence-auditor/AGENT.md"
        )
        verification = read("workflows/sky-verify-change/SKILL.md")

        self.assertEqual(runner_dependencies.strip(), "")
        self.assertIn("It never assesses evidence sufficiency", runner)
        self.assertIn("references/composed-execution-envelope.md", runner)
        self.assertIn("does not produce a second assessment", assessment)
        self.assertIn("Veredicto de auditoría:** CLEAR | GAPS_FOUND | NOT_EVALUABLE", auditor)
        self.assertIn("Do not recreate or replace the primary assessment", auditor)
        self.assertIn("resume this workflow at candidate identity verification", verification)

    def test_runtime_owners_do_not_duplicate_dql_kubectl_or_functional_execution(self) -> None:
        sabre_skill = read("capabilities/runtime/sky-triage-sabre/SKILL.md")
        sabre_script = read(
            "capabilities/runtime/sky-triage-sabre/scripts/sabre_triage_agent.py"
        )
        k8s = read("capabilities/runtime/sky-inspect-k8s-workload/SKILL.md")

        self.assertIn("never\ngenerates a second DQL or kubectl recipe", sabre_skill)
        self.assertNotIn("def build_dql", sabre_script)
        self.assertNotIn("def kubectl_hints", sabre_script)
        self.assertNotIn("fetch logs, from:", sabre_script)
        self.assertIn("Own only Kubernetes workload identity", k8s)
        self.assertIn("do not execute a frontend case", k8s)

    def test_release_and_qa_remediation_stop_at_their_declared_boundaries(self) -> None:
        release_dependencies = read("workflows/sky-prepare-release/dependencies.txt")
        fix_dependencies = read("workflows/sky-fix-qa-findings/dependencies.txt")
        fix_workflow = read("workflows/sky-fix-qa-findings/SKILL.md")
        handoffs = read("docs/HANDOFFS.md")

        self.assertNotIn("sky-reconstruct-ticket-branch", release_dependencies)
        self.assertNotIn("sky-run-tests", fix_dependencies)
        for runtime_owner in (
            "sky-verify-deployment",
            "sky-inspect-k8s-workload",
            "sky-query-dynatrace",
            "sky-trace-rabbitmq",
            "sky-triage-sabre",
        ):
            self.assertNotIn(runtime_owner, fix_dependencies)
        self.assertIn("sky-trace-contract", fix_dependencies)
        self.assertIn("Do not turn this\n   remediation workflow into a second runtime investigation", fix_workflow)
        self.assertIn("QA execution remains owned by `sky-verify-change`", fix_workflow)
        self.assertIn("RETEST_READY with failed cases + targeted regression", handoffs)


class TagChainRestorationTests(unittest.TestCase):
    PACKAGE = ROOT / "optional" / "advanced" / "sky-rebuild-tag-chain"

    def test_restored_references_script_and_dependencies_are_loaded(self) -> None:
        skill = (self.PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        expected_resources = [
            "references/handoff-and-clarification.md",
            "references/snapshot-and-rebuild.md",
            "references/merge-verify-push-output.md",
            "references/tag-chain-output-contract.md",
            "scripts/verify-tag-chain.sh",
        ]
        for resource in expected_resources:
            self.assertIn(f"`{resource}`", skill)
            self.assertTrue((self.PACKAGE / resource).is_file())
        self.assertTrue((self.PACKAGE / "scripts/verify-tag-chain.sh").stat().st_mode & 0o111)
        self.assertEqual(
            dependencies(self.PACKAGE),
            ["sky-manage-release-tag", "sky-create-mr"],
        )
        rebuild = read("optional/advanced/sky-rebuild-tag-chain/references/snapshot-and-rebuild.md")
        self.assertIn("ls-remote", rebuild)
        self.assertIn("refs/qdd/remote-tag-snapshots", rebuild)
        self.assertIn("never chooses the source", rebuild)
        self.assertNotIn("git fetch origin --tags", rebuild)

    def test_strict_verifier_accepts_required_shape_and_rejects_lightweight_tag(self) -> None:
        script = self.PACKAGE / "scripts" / "verify-tag-chain.sh"
        syntax = subprocess.run(
            ["bash", "-n", str(script)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "repo"
            repo.mkdir()

            def git(*args: str) -> subprocess.CompletedProcess[str]:
                result = subprocess.run(
                    ["git", *args],
                    cwd=repo,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(
                    result.returncode,
                    0,
                    f"git {' '.join(args)} failed:\n{result.stdout}\n{result.stderr}",
                )
                return result

            git("init", "-q")
            git("config", "user.name", "QDD Test")
            git("config", "user.email", "qdd-test@example.invalid")
            (repo / "service.txt").write_text("base\n", encoding="utf-8")
            git("add", "service.txt")
            git("commit", "-q", "-m", "feat: base")
            base_commit = git("rev-parse", "HEAD").stdout.strip()
            git("tag", "-a", "v1.0.0", "-m", "Type: PROD\n\nVC-100 Base")

            git("switch", "-q", "-c", "rebuilt")
            (repo / "service.txt").write_text("base\nfeature\n", encoding="utf-8")
            git("add", "service.txt")
            git("commit", "-q", "-m", "feat(VC-123): restored behavior")
            (repo / "CHANGELOG.md").write_text(
                "# Changelog\n\n## [1.1.0]\n- VC-123 restored behavior\n",
                encoding="utf-8",
            )
            git("add", "CHANGELOG.md")
            git("commit", "-q", "-m", "🏷️ v1.1.0 with VC-123")
            release_commit = git("rev-parse", "HEAD").stdout.strip()
            git(
                "tag",
                "-a",
                "v1.1.0",
                "-m",
                "Type: PROD\n\n- [VC-123](https://jira.invalid/browse/VC-123) Restored behavior",
            )

            git("switch", "-q", "-c", "integration-source", base_commit)
            (repo / "mainline.txt").write_text("mainline\n", encoding="utf-8")
            git("add", "mainline.txt")
            git("commit", "-q", "-m", "chore: mainline change")
            git("switch", "-q", "rebuilt")
            git(
                "merge",
                "--no-ff",
                "integration-source",
                "-m",
                "chore: merge main after rebuilt release tags",
            )

            valid = subprocess.run(
                ["bash", str(script), "--strict", str(repo), "v1.0.0", "v1.1.0", "HEAD"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)
            self.assertIn("Result: OK", valid.stdout)
            self.assertIn("OK   v1.0.0 -> v1.1.0", valid.stdout)

            git("tag", "v1.0.1-light", release_commit)
            invalid = subprocess.run(
                [
                    "bash",
                    str(script),
                    "--strict",
                    str(repo),
                    "v1.0.0",
                    "v1.0.1-light",
                    "HEAD",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn("rebuilt releases must use annotated tags", invalid.stdout)
            self.assertIn("Result: FAIL", invalid.stdout)

    def test_strict_verifier_accepts_one_combined_commit_per_tag(self) -> None:
        script = self.PACKAGE / "scripts" / "verify-tag-chain.sh"

        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "repo"
            repo.mkdir()

            def git(*args: str) -> subprocess.CompletedProcess[str]:
                result = subprocess.run(
                    ["git", *args],
                    cwd=repo,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(
                    result.returncode,
                    0,
                    f"git {' '.join(args)} failed:\n{result.stdout}\n{result.stderr}",
                )
                return result

            git("init", "-q")
            git("config", "user.name", "QDD Test")
            git("config", "user.email", "qdd-test@example.invalid")
            (repo / "service.txt").write_text("base\n", encoding="utf-8")
            (repo / "package.json").write_text(
                '{"name":"release-contract","version":"1.0.0"}\n',
                encoding="utf-8",
            )
            (repo / "package-lock.json").write_text(
                '{"name":"release-contract","version":"1.0.0",'
                '"lockfileVersion":3,"packages":{"":{"name":"release-contract",'
                '"version":"1.0.0"}}}\n',
                encoding="utf-8",
            )
            git("add", ".")
            git("commit", "-q", "-m", "feat: base")
            base_commit = git("rev-parse", "HEAD").stdout.strip()
            rebuild_branch = git("branch", "--show-current").stdout.strip()
            git("tag", "-a", "v1.0.0", "-m", "Type: PROD\n\nVC-100 Base")

            (repo / "service.txt").write_text("base\nfixed\n", encoding="utf-8")
            (repo / "CHANGELOG.md").write_text(
                "# Changelog\n\n## [1.1.0]\nType: HOTFIX\n"
                "- VC-123 fixed\n- VC-456 covered\n",
                encoding="utf-8",
            )
            (repo / "package.json").write_text(
                '{"name":"release-contract","version":"1.1.0"}\n',
                encoding="utf-8",
            )
            (repo / "package-lock.json").write_text(
                '{"name":"release-contract","version":"1.1.0",'
                '"lockfileVersion":3,"packages":{"":{"name":"release-contract",'
                '"version":"1.1.0"}}}\n',
                encoding="utf-8",
            )
            git("add", ".")
            git("commit", "-q", "-m", "🏷️ v1.1.0 with VC-123 and VC-456")
            git(
                "tag",
                "-a",
                "v1.1.0",
                "-m",
                "Type: HOTFIX\n\n"
                "- [VC-123](https://jira.invalid/browse/VC-123) Fixed behavior\n"
                "- [VC-456](https://jira.invalid/browse/VC-456) Covered behavior",
            )

            git("switch", "-q", "-c", "integration-source", base_commit)
            (repo / "mainline.txt").write_text("mainline\n", encoding="utf-8")
            git("add", "mainline.txt")
            git("commit", "-q", "-m", "chore: mainline change")
            git("switch", "-q", rebuild_branch)
            git(
                "merge",
                "--no-ff",
                "integration-source",
                "-m",
                "chore: merge main after rebuilt release tags",
            )

            valid = subprocess.run(
                [
                    "bash",
                    str(script),
                    "--strict",
                    "--single-commit",
                    str(repo),
                    "v1.0.0",
                    "v1.1.0",
                    "HEAD",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(valid.returncode, 0, valid.stdout + valid.stderr)
            self.assertIn("1 first-parent commit(s)", valid.stdout)
            self.assertIn(
                "package.json and package-lock.json version are 1.1.0",
                valid.stdout,
            )

            git("tag", "-d", "v1.1.0")
            git(
                "tag",
                "-a",
                "v1.1.0",
                "-m",
                "Type: HOTFIX\n\n"
                "- [VC-999](https://jira.invalid/browse/VC-999) Wrong ticket",
            )
            mismatched_ticket = subprocess.run(
                [
                    "bash",
                    str(script),
                    "--strict",
                    "--single-commit",
                    str(repo),
                    "v1.0.0",
                    "v1.1.0",
                    "HEAD",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(mismatched_ticket.returncode, 0)
            self.assertIn(
                "subject tickets and annotated-tag tickets must match exactly and in order",
                mismatched_ticket.stdout,
            )

            invalid_mode = subprocess.run(
                [
                    "bash",
                    str(script),
                    "--single-commit",
                    str(repo),
                    "v1.0.0",
                    "v1.1.0",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(invalid_mode.returncode, 2)
            self.assertIn("--single-commit requires --strict", invalid_mode.stderr)


if __name__ == "__main__":
    unittest.main()
