#!/usr/bin/env python3

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "capabilities/assurance/sky-document-cross-repository-flow"
PAYMENT_LINK_FLOW = ROOT / "docs/knowledge-source/flows/mdp/payment-link-corpo.md"


class CrossRepositoryFlowContractTests(unittest.TestCase):
    def test_description_has_positive_and_negative_routing_boundaries(self) -> None:
        skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        description = skill.split("description:", 1)[1].split("\n---", 1)[0]

        for positive in ("Create or refresh", "business flow", "multiple repositories"):
            self.assertIn(positive, description)
        for negative in ("one-repository", "chat-only", "automatic stale scans"):
            self.assertIn(negative, description)

    def test_skill_is_manual_portable_and_owns_one_canonical_destination(self) -> None:
        skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("../../../docs/knowledge-source/flows", skill)
        self.assertIn("../_qdd-docs/knowledge-source/flows", skill)
        self.assertIn("explicit user authorization", skill)
        self.assertIn("Automation: none", skill)
        self.assertIn("Never create parallel canonical copies", skill)
        self.assertNotIn("/" + "Users/", skill)

    def test_contract_keeps_the_canonical_section_order(self) -> None:
        contract = (PACKAGE / "references/flow-document-contract.md").read_text(
            encoding="utf-8"
        )
        headings = [
            "## Trazabilidad del documento",
            "## Estado de la evidencia",
            "## Vista general",
            "## Alcance",
            "## Repositorios y roles",
            "## Lectura por fases",
            "## Contratos entre componentes",
            "## Persistencia y estados",
            "## Happy path",
            "## Flujos alternativos y errores",
            "## Efectos observables",
            "## Gaps y preguntas abiertas",
            "## Fuentes verificadas",
            "## Notas manuales",
        ]
        positions = [contract.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))

    def test_contract_requires_evidence_status_and_scoped_data_handling(self) -> None:
        contract = (PACKAGE / "references/flow-document-contract.md").read_text(
            encoding="utf-8"
        )
        for marker in ("Confirmado", "Inferencia", "Faltante", "Contradicho"):
            self.assertIn(marker, contract)
        for marker in (
            "API keys",
            "authorization headers",
            "connection strings",
            "Local artifacts may include relevant tokens",
            "Omit unrelated material for clarity",
            "applicable remote authority",
        ):
            self.assertIn(marker, contract)
        self.assertIn("leave the file byte-for-byte", contract)
        self.assertIn("unchanged and report `no-op`", contract)

    def test_flow_root_documents_single_owner_domain_layout(self) -> None:
        readme = (ROOT / "docs/knowledge-source/flows/README.md").read_text(encoding="utf-8")

        self.assertIn("flows/\n└── <owner-domain>/", readme)
        self.assertIn("one canonical file", readme)
        self.assertIn("Automation: not enabled", readme)

    def test_payment_link_corpo_is_sanitized_and_scoped_to_qa_stage(self) -> None:
        flow = PAYMENT_LINK_FLOW.read_text(encoding="utf-8")

        self.assertIn("flow_id: payment-link-corpo", flow)
        self.assertIn("owner_domain: mdp", flow)
        self.assertIn("status: blocked", flow)
        self.assertIn("wallet-order-settled / payment_link-is", flow)
        self.assertIn("business-movements", flow)
        self.assertIn("initial-sale-registry-management", flow)
        self.assertIn("exchange no confirmado", flow)
        self.assertIn("Método sin caller vigente", flow)
        self.assertNotIn("Confirmado en caller/config/consumer", flow)
        self.assertIn("POST /v1/order/cc", flow)
        self.assertIn("NotifyOrder.corpo", flow)
        self.assertIn("Divergencia de configuración entre QA y Stage", flow)
        self.assertIn("CREATE_ORDER_LINK_testing", flow)
        self.assertIn("limitado a QA y Stage", flow)
        self.assertNotIn("configuration-tsts-k8s", flow)
        self.assertNotIn("TSTS", flow)
        self.assertNotIn("/" + "Users/", flow)
        self.assertNotIn("amqps://", flow)
        self.assertNotIn("x-api-key:", flow.lower())

    def test_payment_link_corpo_keeps_the_canonical_section_order(self) -> None:
        flow = PAYMENT_LINK_FLOW.read_text(encoding="utf-8")
        headings = [
            "## Trazabilidad del documento",
            "## Estado de la evidencia",
            "## Vista general",
            "## Alcance",
            "## Repositorios y roles",
            "## Lectura por fases",
            "## Contratos entre componentes",
            "## Persistencia y estados",
            "## Happy path",
            "## Flujos alternativos y errores",
            "## Efectos observables",
            "## Gaps y preguntas abiertas",
            "## Fuentes verificadas",
            "## Notas manuales",
        ]
        positions = [flow.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))


if __name__ == "__main__":
    unittest.main()
