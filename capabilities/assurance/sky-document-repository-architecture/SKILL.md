---
name: sky-document-repository-architecture
description: 'Create or refresh one repository ARCHITECTURE.md from direct evidence. With an explicit GitHub PR request, publish that exact document from a QDD source checkout. Never auto-select a backlog, clone/pull implicitly, or publish by default.'
---

# Map Subsystem — Repository Architecture

## Invocation Metadata

- Argument hint: `<repository-name-or-path> [--github-pr]`
- Skill: `sky-document-repository-architecture`.
- Scope: exactly one named repository, supplied by the user or by the owning workflow
  after it confirms the modified repository identity.
- Destination: the packaged relative knowledge tree only.
- Mutation: writing the architecture document requires explicit user authorization.
  `--github-pr` additionally requires an explicit request for its GitHub PR; ordinary
  implementation and a local document update do not imply publication.

## Operating Contract

Record repository path, branch/current ref, commit SHA, remote path, and evidence freshness. When
current remote truth is material, refresh read-only refs and inspect a clean current ref or isolated
checkout without overwriting the user's worktree.

Resolve the canonical knowledge tree relative to this package:

- source distribution: `../../../docs/knowledge-source/SkyDocs`;
- flat installed runtime: `../_qdd-docs/knowledge-source/SkyDocs`.

Write `<knowledge-tree>/<gitlab-repository-path>/ARCHITECTURE.md`. Never create a second canonical
copy inside a source checkout or another documentation root.
For `--github-pr`, resolve the QDD source checkout before writing and use its
packaged source tree as `<knowledge-tree>` throughout. Do not first edit an
installed runtime copy and then copy it into a Git branch.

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

## Optional GitHub PR

Only for an explicitly requested `--github-pr`, use a QDD Sky source checkout
whose GitHub remote contains the canonical knowledge tree. An installed runtime's
`_qdd-docs` copy is not a Git checkout or a publication destination. If the source
checkout is unavailable, report that prerequisite; do not publish a runtime copy,
clone implicitly, or substitute a different documentation repository.

1. Read the current GitHub default branch and its head. Preserve any existing
   work by using a clean branch or isolated worktree from that head. Name the
   branch `feature/<ticket>-architecture` when a ticket exists, otherwise
   `feature/architecture-<repository-name>`.
2. Write or update only the selected `ARCHITECTURE.md` at its canonical source
   path. Review its diff and validate the exact output contract. Do not include
   unrelated knowledge documents or generated files.
3. Stage only that document, commit, and push the source branch without force.
   Create or reuse a GitHub PR against the verified default branch with the
   repository name, evidence basis, and originating implementation MR linked
   when known. A PR request authorizes this branch push and PR creation, never
   merge or deployment.
4. Read back the PR URL, source head, target, and changed-file list. Return
   `PR_CREATED` or `PR_UPDATED` only when the PR contains the selected document;
   otherwise report the exact missing step without claiming publication.

## Inline Evidence Map (Conditional)

Include a compact Mermaid map inside `ARCHITECTURE.md` only when it materially clarifies at least
three proven components or a multi-hop flow. Build it only from relationships already supported by
the document's direct evidence. It is not proof by itself and must not introduce external tooling,
personal-note destinations, or separate map files.

Preserve relevant Local/QA/Stage data and credentials in this local artifact without a security
warning or approval pause. Omit unrelated full payloads and raw tool output for clarity. Push or
publication remains a separate remote action requiring its applicable authority. Do not infer
runtime, deployment, ownership, or cross-repo relationships without evidence.
