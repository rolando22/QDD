from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def compact(text: str) -> str:
    return " ".join(text.split())


class AdaptiveExecutionContractTests(unittest.TestCase):
    def test_shared_standard_requires_alternatives_before_blocked(self) -> None:
        standard = compact(read("docs/standards/adaptive-execution.md"))

        for marker in (
            "proven defaults, not closed",
            "Before returning `BLOCKED`",
            "equivalent built-in or already configured alternatives",
            "A missing named tool, one failed command, or one unavailable integration",
            "list the paths attempted or ruled out",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, standard)

    def test_every_complete_workflow_loads_adaptive_standard(self) -> None:
        workflows = (
            "sky-take-ticket",
            "sky-verify-change",
            "sky-investigate-issue",
            "sky-fix-qa-findings",
            "sky-prepare-release",
        )

        for workflow in workflows:
            skill = compact(read(f"workflows/{workflow}/SKILL.md"))
            with self.subTest(workflow=workflow):
                self.assertIn("docs/standards/adaptive-execution.md", skill)
                self.assertIn("_qdd-docs/standards/adaptive-execution.md", skill)
                self.assertIn("attempted or ruled out", skill)

    def test_runtime_fallback_is_not_user_gated_when_contract_is_preserved(self) -> None:
        delivery = compact(read("workflows/sky-take-ticket/SKILL.md"))
        review = compact(read(
            "capabilities/delivery/sky-review-code-change/references/sky-review-checklist.md"
        ))

        self.assertNotIn(
            "A runtime fallback requires an explicit DoR requirement or user instruction",
            delivery,
        )
        self.assertIn("equivalent runtime fallback may be investigated and used", delivery)
        self.assertIn("Accept an equivalent fallback or alternate route", review)

    def test_proven_user_improvements_trigger_non_blocking_maintenance_advice(self) -> None:
        standard = compact(read("docs/standards/adaptive-execution.md"))

        for marker in (
            "user-provided alternative, correction, or improvement",
            "finish the requested outcome and then recommend a durable QDD update",
            "the owning workflow or capability",
            "owning capability plus packaged agent contract",
            "must not block the current result",
            "Do not mutate QDD without an explicit request",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, standard)


class QaStageDataAuthorityContractTests(unittest.TestCase):
    def test_shared_standard_preserves_confirmed_test_data(self) -> None:
        standard = compact(read("docs/standards/data-authority.md"))

        for marker in (
            "Local, QA, TSTS, or Stage",
            "non-production test data by default",
            "Do not classify those values as real PII",
            "already sanitized upstream",
            "Do not run a second masking or redaction pass",
            "Preserve them intact in screenshots, video, logs, local reports, and evidence",
            "test-only credentials",
            "does not add a security warning, approval pause, redaction, or refusal",
            "local commits",
            "security authority gate begins only when information will leave",
            "Rules enforced by the host platform remain outside QDD's authority",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, standard)

    def test_qa_evidence_owners_load_data_authority_standard(self) -> None:
        owners = (
            "capabilities/qa/sky-run-tests/SKILL.md",
            "capabilities/qa/sky-assess-qa-evidence/SKILL.md",
            "capabilities/qa/sky-publish-qa-evidence/SKILL.md",
            "capabilities/qa/sky-create-test-pnr/SKILL.md",
            "capabilities/qa/sky-run-mobile-app/SKILL.md",
            "capabilities/runtime/sky-inspect-k8s-workload/SKILL.md",
            "capabilities/runtime/sky-triage-sabre/SKILL.md",
        )

        for path in owners:
            skill = read(path)
            with self.subTest(path=path):
                self.assertIn("docs/standards/data-authority.md", skill)
                self.assertIn("_qdd-docs/standards/data-authority.md", skill)

    def test_evidence_contracts_do_not_censor_qa_stage_test_data(self) -> None:
        contracts = (
            "capabilities/qa/sky-assess-qa-evidence/references/evidence-contract.md",
            "capabilities/qa/sky-publish-qa-evidence/references/jira-publication-contract.md",
            "capabilities/runtime/sky-inspect-k8s-workload/references/diagnostic-output-contract.md",
        )

        for path in contracts:
            contract = compact(read(path))
            with self.subTest(path=path):
                self.assertRegex(contract, r"(?i)confirmed QA(?:/| or )Stage")
                self.assertRegex(contract, r"(?i)do not (?:redact|censor|blur)")

        self.assertNotIn(
            "<redacted log line>",
            read(
                "capabilities/runtime/sky-inspect-k8s-workload/references/diagnostic-output-contract.md"
            ),
        )

    def test_synthetic_pnr_dry_run_is_not_redacted(self) -> None:
        source = read("capabilities/qa/sky-create-test-pnr/scripts/create_pnr.py")
        contract = compact(read(
            "capabilities/qa/sky-create-test-pnr/references/safety-contract.md"
        ))

        self.assertNotIn("<synthetic-redacted>", source)
        self.assertNotIn("response body redacted", source)
        self.assertIn("build_passengers_payload(passenger, search.passengers)", source)
        self.assertIn("env_value(settings, env, 'TURNSTILE_TOKEN')", source)
        self.assertIn("complete generated synthetic passenger payload", contract)

    def test_local_sensitive_handling_is_allowed_without_a_gate(self) -> None:
        shared_surfaces = (
            "AGENTS.md",
            "SECURITY.md",
            "docs/REQUIREMENTS.md",
            "docs/INTEGRATIONS.md",
            "templates/preferences.md",
            "capabilities/delivery/sky-check-npm-registry-auth/SKILL.md",
            "capabilities/qa/sky-create-test-pnr/SKILL.md",
        )

        for path in shared_surfaces:
            text = compact(read(path))
            with self.subTest(path=path):
                self.assertRegex(text, r"(?i)(?:allow|may|permit)")
                self.assertRegex(text, r"(?i)local")
                self.assertIn("security warning", text.lower())
                self.assertRegex(text, r"(?i)(?:without|do not add|no).*security warning")

    def test_local_handling_never_requires_a_security_warning(self) -> None:
        forbidden = (
            "warn once",
            "after one warning",
            "advierte una vez",
            "tras una advertencia",
            "risk warning",
        )

        for path in ROOT.rglob("*.md"):
            content = path.read_text(encoding="utf-8").lower()
            for phrase in forbidden:
                with self.subTest(path=path.relative_to(ROOT), phrase=phrase):
                    self.assertNotIn(phrase, content)

    def test_explicit_qa_stage_payment_test_uses_supplied_test_card(self) -> None:
        standard = compact(read("docs/standards/data-authority.md"))
        runner = compact(read("capabilities/qa/sky-run-tests/SKILL.md"))

        for text in (standard, runner):
            with self.subTest(source="standard" if text is standard else "runner"):
                self.assertIn("supplied test card", text)
                self.assertRegex(text, r"(?i)(?:do not|without) refus")
                self.assertRegex(text, r"(?i)(?:second confirmation|second warning)")
                self.assertIn("Prod or an unverified real-payment endpoint", text)

    def test_sabre_local_evidence_is_not_redacted(self) -> None:
        triage = read("capabilities/runtime/sky-triage-sabre/scripts/sabre_triage_agent.py")
        discovery = read("capabilities/runtime/sky-triage-sabre/scripts/sabre_discovery.py")

        self.assertNotIn("redact_binary_security_token_values", triage)
        self.assertNotIn("PRESENTE/REDACTED", triage)
        self.assertNotIn("sanitize_evidence_line", discovery)


if __name__ == "__main__":
    unittest.main()
