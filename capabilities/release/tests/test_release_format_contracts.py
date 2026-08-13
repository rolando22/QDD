from __future__ import annotations

import unittest
from pathlib import Path


RELEASE_ROOT = Path(__file__).parents[1]
QDD_ROOT = Path(__file__).parents[3]


class ReleaseFormatContractTests(unittest.TestCase):
    def test_every_specific_release_output_loads_its_reference(self) -> None:
        references = {
            "sky-update-release-metadata": "release-metadata-contract.md",
            "sky-write-release-notes": "release-notes-contract.md",
            "sky-write-deploy-doc": "deploy-document-contract.md",
            "sky-manage-release-tag": "release-tag-contract.md",
            "sky-verify-release": "release-verification-report.md",
            "sky-create-release-branch": "release-branch-summary.md",
            "sky-link-release-doc-in-jira": "jira-release-documentation-contract.md",
            "sky-create-jira-deploy-step": "jira-step-contract.md",
            "sky-manage-jira-release": "jira-release-contract.md",
        }

        for skill_name, reference_name in references.items():
            with self.subTest(skill=skill_name):
                skill_dir = RELEASE_ROOT / skill_name
                skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
                reference = skill_dir / "references" / reference_name

                self.assertIn("## Reference Loading", skill)
                self.assertIn(f"`references/{reference_name}`", skill)
                self.assertTrue(reference.is_file())
                self.assertGreater(len(reference.read_text(encoding="utf-8")), 400)

    def test_tag_chain_loads_preview_and_report_contract(self) -> None:
        skill_dir = (
            QDD_ROOT / "optional" / "advanced" / "sky-rebuild-tag-chain"
        )
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        contract = (
            skill_dir / "references" / "tag-chain-output-contract.md"
        ).read_text(encoding="utf-8")

        self.assertIn("`references/tag-chain-output-contract.md`", skill)
        self.assertIn("## Expected-final-state preview", contract)
        self.assertIn("## Publication-batch preview", contract)
        self.assertIn("## Final report", contract)
        self.assertIn("Importante: merge sin squash", contract)

    def test_tag_operations_record_previous_refs_without_backup_tags(self) -> None:
        relative_paths = (
            "capabilities/release/sky-manage-release-tag/SKILL.md",
            "capabilities/release/sky-manage-release-tag/references/release-tag-contract.md",
            "capabilities/release/sky-manage-release-tag/references/tag-operation-flow.md",
            "optional/advanced/sky-rebuild-tag-chain/SKILL.md",
            "optional/advanced/sky-rebuild-tag-chain/references/handoff-and-clarification.md",
            "optional/advanced/sky-rebuild-tag-chain/references/merge-verify-push-output.md",
            "optional/advanced/sky-rebuild-tag-chain/references/snapshot-and-rebuild.md",
            "optional/advanced/sky-rebuild-tag-chain/references/tag-chain-output-contract.md",
        )
        package_text = "\n".join(
            (QDD_ROOT / relative_path).read_text(encoding="utf-8")
            for relative_path in relative_paths
        )

        self.assertNotIn("backup/", package_text)
        self.assertNotIn("Backups to push:", package_text)
        self.assertNotIn("Backup to publish:", package_text)
        self.assertIn("object and peeled SHAs", package_text)
        self.assertIn("Never create or publish backup tags", package_text)

    def test_jira_step_contract_preserves_exact_table_and_backlog_gate(self) -> None:
        skill_dir = RELEASE_ROOT / "sky-create-jira-deploy-step"
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        contract = (
            skill_dir / "references" / "jira-step-contract.md"
        ).read_text(encoding="utf-8")
        package_text = f"{skill}\n{contract}"

        self.assertIn("| Repo | Tag para ticket <VC-XXX or initiative> |", contract)
        self.assertIn("](<gitlab-repository-url>)", contract)
        self.assertIn("](<gitlab-direct-tag-url>) 🟢", contract)
        self.assertIn("🟡 → <motivo/estado breve>", contract)
        self.assertIn("Estado inicial: Backlog", contract)
        self.assertIn("BLOCKED_CONFIG", contract)
        self.assertIn("<workspace>/.sky-ai/preferences.md", package_text)
        self.assertIn("QA-728", package_text)
        self.assertIn("customfield_11013", package_text)
        self.assertIn("skyagile.atlassian.net", package_text)
        self.assertIn("Paso Urgente", package_text)
        self.assertIn("Paso Hotfix", package_text)
        self.assertIn("Media` (`10909`)", contract)
        self.assertIn("Alta` (`10908`)", contract)
        self.assertNotRegex(package_text, r"(?i)er" + "ick")

    def test_prepare_release_composes_step_and_keeps_qa_states_separate(self) -> None:
        workflow_dir = QDD_ROOT / "workflows" / "sky-prepare-release"
        dependencies = (workflow_dir / "dependencies.txt").read_text(
            encoding="utf-8"
        ).splitlines()
        skill = (workflow_dir / "SKILL.md").read_text(encoding="utf-8")
        handoff = (
            workflow_dir / "references" / "release-handoff.md"
        ).read_text(encoding="utf-8")

        self.assertIn("sky-create-jira-deploy-step", dependencies)
        self.assertIn("sky-manage-jira-release", dependencies)
        self.assertIn("`references/release-handoff.md`", skill)
        self.assertIn("`references/release-topology.md`", skill)
        self.assertIn("A routine one-table Step does not justify", skill)
        self.assertIn(
            "- Estado de ejecución: PASS | FAIL | BLOCKED | NOT_RUN",
            handoff,
        )
        self.assertIn(
            "- Veredicto de evidencia: PROVES | PARTIAL | DOES_NOT_PROVE | NOT_EVALUABLE",
            handoff,
        )
        self.assertIn(
            "- Estado Jira: NOT_REQUESTED | PENDING | DONE",
            handoff,
        )

    def test_release_contracts_keep_required_public_markers(self) -> None:
        expected_markers = {
            "sky-update-release-metadata/references/release-metadata-contract.md": [
                "## [X.Y.Z] - YYYY-MM-DD",
                "🏷️ vX.Y.Z with VC-123",
                "Release metadata:",
            ],
            "sky-write-release-notes/references/release-notes-contract.md": [
                "## Tickets incluidos",
                "⚠️ **Hay MRs pendientes de mergear**",
                "| SHA | Fecha | Autor | Descripción |",
            ],
            "sky-write-deploy-doc/references/deploy-document-contract.md": [
                "# Issues Relacionados",
                "# Microservicios Involucrados",
                "# Orden de Deploy",
                "# Colas RabbitMQ Afectadas",
            ],
            "sky-manage-release-tag/references/release-tag-contract.md": [
                "Tag:",
                "Message:",
                "Validation:",
            ],
            "sky-verify-release/references/release-verification-report.md": [
                "## Confirmado",
                "## Contradicho",
                "## Evidencia faltante",
                "RELEASE_READY | NOT_READY | BLOCKED",
            ],
            "sky-create-release-branch/references/release-branch-summary.md": [
                "| Repository | Branch | Tag | Main merged | Status |",
            ],
            "sky-link-release-doc-in-jira/references/jira-release-documentation-contract.md": [
                "### Documentación de deploy - Jira Release",
                "Documentation ledger: Jira epic comment",
                "Documentation ledger: Jira Release Related Work",
            ],
            "sky-manage-jira-release/references/jira-release-contract.md": [
                "## Exact record",
                "## Exact final alert",
                "## Partial-release manifest",
                "## Write boundary and report",
            ],
        }

        for relative_path, markers in expected_markers.items():
            with self.subTest(contract=relative_path):
                text = (RELEASE_ROOT / relative_path).read_text(encoding="utf-8")
                for marker in markers:
                    self.assertIn(marker, text)


if __name__ == "__main__":
    unittest.main()
