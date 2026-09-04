---
name: sky-document-repository-architecture
description: 'Create or refresh one repository ARCHITECTURE.md from direct code, contract, and authoritative configuration evidence. Use when the user names the repository to document. Do not auto-select a backlog, clone/pull implicitly, commit, push, or create personal notes; sensitive local content requires exact user scope.'
---

# Map Subsystem — Repository Architecture

## Invocation Metadata

- Argument hint: `<repository-name-or-path>`
- Skill: `sky-document-repository-architecture`.
- Scope: exactly one explicitly named local repository or separately resolved checkout.
- Destination: the packaged relative knowledge tree only.
- Mutation: writing the architecture document requires explicit user authorization; Git
  publication is never implied.

## Operating Contract

Record repository path, branch/current ref, commit SHA, remote path, and evidence freshness. When
current remote truth is material, refresh read-only refs and inspect a clean current ref or isolated
checkout without overwriting the user's worktree.

Resolve the canonical knowledge tree relative to this package:

- source distribution: `../../../docs/knowledge-source/SkyDocs`;
- flat installed runtime: `../_qdd-docs/knowledge-source/SkyDocs`.

Write `<knowledge-tree>/<gitlab-repository-path>/ARCHITECTURE.md`. Never create a second canonical
copy inside a source checkout or another documentation root.

## Reference Loading

Read `references/architecture-output-contract.md` completely before creating or updating a file.
Its section order, labels, tables, conditional sections, traceability fields, and omission rules are
the exact public format. Preserve supported confirmed sections from an existing document and update
only contradicted, expanded, or missing content.

## Workflow Summary

1. Read repository instructions, README, manifests, package/runtime metadata, and entrypoints.
2. Inspect controllers/routes, handlers/interactors, clients, messaging, persistence, feature
   flags, cron jobs, and frontend bootstrap/events when applicable.
3. Resolve runtime/configuration from the authoritative QA configuration repository
   `configuration-qa-k8s`. Do not document `configuration-development-k8s` values as target runtime
   truth. Label any other environment source explicitly.
4. Prove every material relationship on both sides:
   - endpoint: controller plus invoked behavior;
   - publisher/consumer: implementation plus exchange/routing/binding/queue and side effect;
   - service call: invocation plus config key and authoritative non-secret destination;
   - persistence: schema/gateway plus wiring;
   - MFE: bootstrap/emitter plus matching consumer where applicable.
5. Separate `Confirmed`, `Inference`, and `Missing evidence`. A repository name, URL, dependency,
   package metadata, one-sided config, or generated graph is only a lead.
6. Include business role, callers/callees, contracts, persistence, main behavior flow, evidence
   basis, current traceability, and unresolved gaps.
7. Validate the rendered document against the loaded contract before writing.

## Inline Evidence Map (Conditional)

Include a compact Mermaid map inside `ARCHITECTURE.md` only when it materially clarifies at least
three proven components or a multi-hop flow. Build it only from relationships already supported by
the document's direct evidence. It is not proof by itself and must not introduce external tooling,
personal-note destinations, or separate map files.

By default, omit secrets, credentials, raw logs, real customer/Prod data, unrelated full payloads,
and raw tool output. Preserve material confirmed QA/Stage test data. If the user explicitly requests
an exact sensitive value in this exact local artifact, warn once and honor that scope without
inferring commit, push, or publication. Do not infer runtime, deployment, ownership, or cross-repo
relationships without evidence.
