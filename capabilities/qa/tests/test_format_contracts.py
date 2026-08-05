from pathlib import Path
import re
import unittest


QA_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ROOT = QA_ROOT.parents[1]
VERIFY_CHANGE_ROOT = PACKAGE_ROOT / "workflows" / "sky-verify-change"


def read(relative_path: str) -> str:
    return (PACKAGE_ROOT / relative_path).read_text(encoding="utf-8")


def assert_in_order(testcase: unittest.TestCase, text: str, values: list[str]) -> None:
    cursor = -1
    for value in values:
        position = text.find(value, cursor + 1)
        testcase.assertNotEqual(position, -1, f"Missing required value: {value}")
        testcase.assertGreater(position, cursor, f"Out-of-order value: {value}")
        cursor = position


class QaFormatContractTests(unittest.TestCase):
    def test_test_plan_is_complete_and_loaded_by_owner(self) -> None:
        template = read("capabilities/qa/sky-plan-tests/templates/test-plan.md")
        assert_in_order(
            self,
            template,
            [
                "# Test Plan - [Feature Name]",
                "Epic:",
                "Environment:",
                "Risk level:",
                "Base URL:",
                "Endpoint under test:",
                "Tool:",
                "Date:",
                "## Environment Profile",
                "## Evidence Conventions",
                "## Test Data Setup",
                "## External Dependencies",
                "## Agent Capabilities",
                "## Case Summary",
                "## Group N - [Name]",
                "### TC-XX - [Case description] [ALL / NO PROD / INFRA]",
                "Preconditions:",
                "Manual steps:",
                "Expected evidence:",
                "Acceptance criteria:",
                "Request (Postman/Insomnia):",
                "Verification script:",
                "Manual-only evidence:",
                "## Execution Checklist",
                "## Environment Variables",
            ],
        )
        self.assertIn("Required real photo/video:", template)
        skill = read("capabilities/qa/sky-plan-tests/SKILL.md")
        self.assertIn("read `templates/test-plan.md` completely", skill)
        self.assertIn("test_plan_[EPIC-KEY]_[feature-slug].md", skill)
        for side_effect in (
            "READ_ONLY",
            "LOCAL_MUTATION",
            "ISOLATED_FIXTURE",
            "SHARED_MUTATION",
            "PAYMENT_OR_EXTERNAL_EFFECT",
        ):
            self.assertIn(side_effect, skill)

    def test_browser_curl_and_summary_templates_preserve_sky_shapes(self) -> None:
        browser = read("capabilities/qa/sky-run-tests/templates/browser-result.md")
        curl = read("capabilities/qa/sky-run-tests/templates/curl-result.md")
        summary = read("capabilities/qa/sky-run-tests/templates/qa-summary.md")
        status_line = (
            "**Estado general:** "
            "[PASS / FAIL / OBSERVATION / PENDING MANUAL / BLOCKED / ERROR]"
        )
        for case_template in (browser, curl):
            self.assertIn(status_line, case_template)
            self.assertIn(
                "**Evidencia Jira:** [NO SOLICITADA / PENDIENTE / DONE]",
                case_template,
            )
            assert_in_order(
                self,
                case_template,
                [
                    "**Épica:**",
                    "**Fecha de ejecución:**",
                    "**Ambiente:**",
                    "**Ejecutado por:**",
                    "**Estado general:**",
                    "**Evidencia Jira:**",
                    "## Precondiciones",
                    "## Criterios de aceptación",
                    "## Observaciones",
                    "## Conclusión",
                ],
            )
        assert_in_order(
            self,
            summary,
            [
                "# QA Summary - [Feature Name]",
                "## Stats",
                "## Results Table",
                "Visual evidence",
                "Jira evidence",
                "## Omitted by Environment",
                "## Blockers and Critical Observations",
                "## Manual Verification Pending",
                "## Recommended Next Steps",
                "## Recommended Next Skill",
            ],
        )

    def test_result_contract_has_exact_local_block_and_lossless_mapping(self) -> None:
        contract = read("capabilities/qa/sky-run-tests/references/result-contract.md")
        exact_block = """**Escenario:** [caso ejecutado]
**Pasos:** 1. [paso] → 2. [paso] → 3. [paso]
**Resultado:** [resultado observado]
**Evidencia:** [ruta a la foto o video real capturado]"""
        self.assertIn(exact_block, contract)
        expected_mapping = {
            "`PASS`": "`PASS`",
            "`FAIL`": "`FAIL`",
            "`OBSERVATION`": "`PASS`",
            "`PENDING MANUAL`": "`BLOCKED`",
            "`BLOCKED`": "`BLOCKED`",
            "`ERROR`": "`BLOCKED`",
            "`OMITTED BY ENVIRONMENT`": "`NOT_RUN`",
        }
        for detailed, normalized in expected_mapping.items():
            self.assertRegex(
                contract,
                rf"\| {re.escape(detailed)} \| {re.escape(normalized)} \|",
            )
        skill = read("capabilities/qa/sky-run-tests/SKILL.md")
        for path in (
            "references/result-contract.md",
            "templates/browser-result.md",
            "templates/curl-result.md",
            "templates/qa-summary.md",
            "templates/bug-report.md",
            "templates/regression-report.md",
            "templates/rollback-report.md",
            "references/test-tooling.md",
        ):
            self.assertIn(f"`{path}`", skill)

    def test_jira_done_contract_is_exact_and_complete(self) -> None:
        contract = read(
            "capabilities/qa/sky-publish-qa-evidence/"
            "references/jira-publication-contract.md"
        )
        exact_block = """**Escenario:**
[caso ejecutado]

**Pasos:**
1. [paso]
2. [paso]
3. [paso]

**Resultado:**
[PASS / FAIL] — [resultado funcional observado]

**Evidencia:**
[imagen o video insertado visualmente dentro del comentario]"""
        self.assertIn(exact_block, contract)
        done_section = contract.split("## DONE validation", 1)[1]
        checks = re.findall(r"(?m)^([1-9])\. ", done_section)
        self.assertEqual(checks, list("123456789"))
        skill = read("capabilities/qa/sky-publish-qa-evidence/SKILL.md")
        self.assertIn("read\n`references/jira-publication-contract.md` completely", skill)
        self.assertIn("Never transition Jira status.", skill)

    def test_evidence_contract_has_exact_matrix_and_independent_dimensions(self) -> None:
        contract = read(
            "capabilities/qa/sky-assess-qa-evidence/references/evidence-contract.md"
        )
        exact_header = """| Afirmación | Evidencia | Cobertura | Brecha |
| --- | --- | --- | --- |"""
        self.assertIn(exact_header, contract)
        assert_in_order(
            self,
            contract,
            [
                "## Veredicto",
                "**Veredicto de evidencia:**",
                "**Evidencia visual:**",
                "## Confirmado",
                "## Inferencia",
                "## Evidencia mínima faltante",
                "## Matriz de cobertura",
            ],
        )
        for verdict in ("PROVES", "PARTIAL", "DOES_NOT_PROVE", "NOT_EVALUABLE"):
            self.assertIn(verdict, contract)
        skill = read("capabilities/qa/sky-assess-qa-evidence/SKILL.md")
        self.assertIn("read `references/evidence-contract.md` completely", skill)
        agent = read(
            "capabilities/qa/sky-assess-qa-evidence/"
            "agent/qa-evidence-auditor/AGENT.md"
        )
        self.assertIn("`../../references/evidence-contract.md` completely", agent)

    def test_deployment_contract_and_handoff_keep_every_state_dimension(self) -> None:
        deployment = read(
            "capabilities/qa/sky-verify-deployment/"
            "references/deployment-result-contract.md"
        )
        for value in ("DEPLOYED_MATCH", "DEPLOYED_MISMATCH", "UNVERIFIED"):
            self.assertIn(value, deployment)
        self.assertIn(
            "| Repositorio/servicio | Identidad esperada | "
            "Workload/namespace resuelto | Identidad observada | Evidencia runtime | Estado |",
            deployment,
        )
        deploy_skill = read("capabilities/qa/sky-verify-deployment/SKILL.md")
        self.assertIn(
            "`references/deployment-result-contract.md` completely",
            deploy_skill,
        )

        handoff = read("workflows/sky-verify-change/references/verification-handoff.md")
        assert_in_order(
            self,
            handoff,
            [
                "**Estado de deployment:**",
                "**Estado de ejecución QDD:**",
                "**Estado detallado Sky:**",
                "**Evidencia visual:**",
                "**Veredicto de evidencia:**",
                "**Estado Jira:**",
                "**Estado terminal:**",
                "**Clase de resultado:**",
            ],
        )
        workflow = read("workflows/sky-verify-change/SKILL.md")
        self.assertIn("read `references/verification-handoff.md` completely", workflow)
        self.assertIn("## Evidencia local por caso", handoff)
        self.assertIn(
            "**Pasos:** 1. [paso] → 2. [paso] → 3. [paso]",
            handoff,
        )

    def test_pnr_output_preserves_canonical_and_qdd_blocks(self) -> None:
        contract = read(
            "capabilities/qa/sky-create-test-pnr/references/result-contract.md"
        )
        canonical = """Resultado PNR:
- Ambiente:
- Ruta / fechas:
- RegistryId:
- PNR:
- Estado payment:
- Evidencia:
- Pendiente / riesgo:"""
        qdd = """Detalle QDD:
- Pasajeros sintéticos:
- Estado terminal:
- Llamadas realizadas:
- Estado parcial:"""
        self.assertIn(canonical, contract)
        self.assertIn(qdd, contract)
        self.assertLess(contract.index(canonical), contract.index(qdd))
        skill = read("capabilities/qa/sky-create-test-pnr/SKILL.md")
        self.assertIn("`references/result-contract.md` completely", skill)
        self.assertIn("no endpoint was called", skill)


if __name__ == "__main__":
    unittest.main()
