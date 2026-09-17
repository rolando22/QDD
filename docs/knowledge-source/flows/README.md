# QDD Sky cross-repository flows

This directory is the single versioned location for durable end-to-end business-flow documents.
Repository-specific architecture remains under `../SkyDocs`; flows compose verified relationships
between repositories without duplicating their complete architecture.

## Canonical layout

```text
flows/
└── <owner-domain>/
    └── <flow-id>.md
```

Examples of owner domains include `mdp`, `corporativo`, `orden`, and `ancillaries`. A flow that
crosses several domains stays under the domain accountable for its business outcome and lists every
participating domain in frontmatter. Use `cross-domain` only when no owner can be established.

Each flow has one canonical file. Do not mirror it under every participating repository, domain, or
ticket. Create and update these documents through `sky-document-cross-repository-flow`, which owns
their exact format and evidence rules.

## Current baseline

- Canonical flow documents: 5 (`mdp/retail-checkout-payment.md`, `mdp/combined-payment-loyalty.md`, `mdp/combined-payment-billetera.md`, `mdp/combined-payment-voucher.md`, `mdp/payment-link-corpo.md`).
- Automation: not enabled; creation and refresh require an explicit request.
- Repository architecture documents remain the discovery layer, not proof of current deployment or
  runtime behavior.
- Wallet topology: the retail checkout MFE talks to the public `/wallet` surface; `sky-ms-wallet`
  dispatches by payment-method slug. Do not treat provider adapter repositories as MFE callers.
