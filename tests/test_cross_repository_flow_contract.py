#!/usr/bin/env python3

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "capabilities/assurance/sky-document-cross-repository-flow"
PAYMENT_LINK_FLOW = ROOT / "docs/knowledge-source/flows/mdp/payment-link-corpo.md"
RETAIL_CHECKOUT_FLOW = ROOT / "docs/knowledge-source/flows/mdp/retail-checkout-payment.md"
COMBINED_LOYALTY_FLOW = ROOT / "docs/knowledge-source/flows/mdp/combined-payment-loyalty.md"
COMBINED_BILLETERA_FLOW = ROOT / "docs/knowledge-source/flows/mdp/combined-payment-billetera.md"
COMBINED_VOUCHER_FLOW = ROOT / "docs/knowledge-source/flows/mdp/combined-payment-voucher.md"
CANONICAL_HEADINGS = [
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
        self.assertIn("mdp/retail-checkout-payment.md", readme)
        self.assertIn("mdp/combined-payment-loyalty.md", readme)
        self.assertIn("mdp/combined-payment-billetera.md", readme)
        self.assertIn("mdp/combined-payment-voucher.md", readme)
        self.assertIn("mdp/payment-link-corpo.md", readme)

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
        positions = [flow.index(heading) for heading in CANONICAL_HEADINGS]
        self.assertEqual(positions, sorted(positions))

    def test_retail_checkout_payment_documents_wallet_facade_topology(self) -> None:
        flow = RETAIL_CHECKOUT_FLOW.read_text(encoding="utf-8")

        self.assertIn("flow_id: retail-checkout-payment", flow)
        self.assertIn("owner_domain: mdp", flow)
        self.assertIn("status: draft", flow)
        self.assertIn("sky-wallet-api", flow)
        self.assertIn("PaymentGatewayFactory", flow)
        self.assertIn("WALLET_DEUNA_MS_URL_V2", flow)
        self.assertIn("retail-is", flow)
        self.assertIn("El MFE no selecciona el microservicio del medio", flow)
        self.assertNotIn("/" + "Users/", flow)
        self.assertNotIn("amqps://", flow)
        self.assertNotIn("x-api-key:", flow.lower())

    def test_retail_checkout_payment_keeps_the_canonical_section_order(self) -> None:
        flow = RETAIL_CHECKOUT_FLOW.read_text(encoding="utf-8")
        positions = [flow.index(heading) for heading in CANONICAL_HEADINGS]
        self.assertEqual(positions, sorted(positions))

    def test_combined_payment_loyalty_documents_points_then_gateway(self) -> None:
        flow = COMBINED_LOYALTY_FLOW.read_text(encoding="utf-8")

        self.assertIn("flow_id: combined-payment-loyalty", flow)
        self.assertIn("LoyaltyPartialPaymentUseCase", flow)
        self.assertIn("wallet-loyalty-payment-management-ms", flow)
        self.assertIn("/v2/orders", flow)
        self.assertNotIn("/" + "Users/", flow)
        self.assertNotIn("amqps://", flow)

    def test_combined_payment_billetera_maps_skycash_wallet_use_case(self) -> None:
        flow = COMBINED_BILLETERA_FLOW.read_text(encoding="utf-8")

        self.assertIn("flow_id: combined-payment-billetera", flow)
        self.assertIn("Billetera SKY", flow)
        self.assertIn("SkyCashPaymentUseCase", flow)
        self.assertIn("partial_payment_method_name", flow)
        self.assertIn("travel-bank-account-management-ms", flow)
        self.assertNotIn("/" + "Users/", flow)
        self.assertNotIn("amqps://", flow)

    def test_combined_payment_voucher_documents_check_then_consume(self) -> None:
        flow = COMBINED_VOUCHER_FLOW.read_text(encoding="utf-8")

        self.assertIn("flow_id: combined-payment-voucher", flow)
        self.assertIn("check/voucher-giftcard", flow)
        self.assertIn("create-order", flow)
        self.assertIn("consumeGiftcards", flow)
        self.assertIn("wallet-giftcard-ms", flow)
        self.assertNotIn("/" + "Users/", flow)
        self.assertNotIn("amqps://", flow)

    def test_combined_payment_flows_keep_the_canonical_section_order(self) -> None:
        for path in (COMBINED_LOYALTY_FLOW, COMBINED_BILLETERA_FLOW, COMBINED_VOUCHER_FLOW):
            flow = path.read_text(encoding="utf-8")
            positions = [flow.index(heading) for heading in CANONICAL_HEADINGS]
            self.assertEqual(positions, sorted(positions), msg=path.name)


if __name__ == "__main__":
    unittest.main()
