---
name: sky-document-repository-architecture
description: 'Create or refresh one repository architecture document from direct code, contract, and runtime or configuration evidence. Use when the user names the repository to document. Do not use to auto-select a backlog, clone or pull implicitly, persist raw secrets or tool output, commit, push, or create personal notes.'
---

# Document Repository Architecture

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own one repository's durable architecture document. Operational queues and
automatic stale-document sweeps are not part of this capability.

## Procedure

1. Require an explicit local repository or a separately resolved checkout.
2. Read repository instructions, README, manifests, entrypoints, controllers,
   handlers/interactors, clients, messaging, persistence, and relevant runtime
   configuration.
3. Prove every material relationship:
   - endpoint: controller plus invoked behavior;
   - publisher/consumer: implementation plus routing/binding/config;
   - service call: invocation plus config key;
   - persistence: schema/gateway plus wiring;
   - frontend/MFE: bootstrap/emitter plus matching consumer where applicable.
4. Separate `Confirmed`, `Inference`, and `Missing evidence`. A repository name,
   URL, dependency, or one-sided config is only a lead.
5. Create/update the repository's configured architecture-document destination,
   preserving supported existing sections.
6. Include business role, callers/callees, main contracts, persistence,
   behavioral main flow, evidence basis, and unresolved gaps.

Never copy secrets, raw logs, credentials, full payloads, or raw MCP output.
The request authorizes the document only, not Git publication.
