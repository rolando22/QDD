# QDD Sky knowledge source

This directory is the versioned, portable knowledge source used by QDD Sky:

- `SkyDocs/` contains one `ARCHITECTURE.md` per documented repository while preserving the GitLab
  hierarchy that identifies that repository.
- `flows/` contains one end-to-end cross-repository document per business flow, grouped by its
  owner domain.

## Relative paths

- From a capability in this source distribution:
  `../../../docs/knowledge-source/SkyDocs` or `../../../docs/knowledge-source/flows`.
- From a capability installed in a flat runtime:
  `../_qdd-docs/knowledge-source/SkyDocs` or `../_qdd-docs/knowledge-source/flows`.

`INSTALL.md` copies this directory without changing its internal hierarchy.
Skills must not replace it with an environment variable, absolute path,
personal checkout convention, workspace search, or repository-local document.

## Current baseline

- Architecture documents: 647.
- Cross-repository flow documents: 5 (`flows/mdp/retail-checkout-payment.md`, `flows/mdp/combined-payment-loyalty.md`, `flows/mdp/combined-payment-billetera.md`, `flows/mdp/combined-payment-voucher.md`, `flows/mdp/payment-link-corpo.md`).
- Repository artifact name: `ARCHITECTURE.md`.
- Flow artifact name: `<flow-id>.md` under its owner domain.
- Identity: full relative repository hierarchy first; document traceability is
  required before accepting a basename-only match.
- Duplicate logical paths are resolved to one document using the most recent
  available source version; repeated container segments are not part of the
  repository identity.

Repository architecture and flow documents are reusable context, not current release, deployment,
or runtime truth. Contract-critical and freshness-sensitive claims still require direct
verification. `sky-document-cross-repository-flow` owns the flow format and manual updates.
