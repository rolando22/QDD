---
name: sky-document-cross-repository-flow
description: 'Create or refresh one canonical end-to-end Sky flow document spanning multiple repositories. Use when the user asks to document, map, or update a business flow across services or frontends. Do not use for one-repository ARCHITECTURE.md, chat-only explanations, automatic stale scans, or scheduled updates.'
---

# Document Cross-Repository Flow

## Invocation Metadata

- Argument hint: `<flow-name> [--domain <owner-domain>] [--update]`
- Skill: `sky-document-cross-repository-flow`.
- Scope: exactly one explicitly requested cross-repository business flow.
- Mutation: creating or updating the canonical document requires explicit user authorization.
- Automation: none; this capability runs only from an explicit request.

## Operating Contract

Create or update one durable flow document from direct source, matching contracts, and authoritative
configuration. Keep the flow separate from repository architecture: repository facts live
in `SkyDocs/**/ARCHITECTURE.md`; this capability composes their verified relationships into one
end-to-end view without duplicating full repository inventories.

Resolve the canonical flows root relative to this package:

- source distribution: `../../../docs/knowledge-source/flows`;
- flat installed runtime: `../_qdd-docs/knowledge-source/flows`.

Write `<flows-root>/<owner-domain>/<flow-id>.md`. Use one owner domain even when the flow crosses
several domains; list every participating domain and repository in frontmatter. Use `cross-domain`
only when no accountable owner domain can be established. Never create parallel canonical copies.

## Reference Loading

Read `references/flow-document-contract.md` completely before creating or updating a document. Its
frontmatter, section order, evidence states, tables, diagrams, conditional sections, and update rules
are the exact public format.

## Workflow Summary

1. Resolve a stable `flow-id`, owner domain, entry trigger, intended business outcome, and canonical
   destination. If an existing document matches, read it before exploration.
2. Read the relevant repository architecture documents from the packaged `SkyDocs` tree as discovery
   context. Treat them as reusable leads, not as current contract proof.
3. Verify each material hop against current source and authoritative configuration:
   - HTTP: caller invocation plus target route/handler and immediate effect;
   - RabbitMQ: publisher plus exchange/routing key, binding/queue, consumer, and immediate effect;
   - persistence: writer plus schema/collection and the next reader when it affects the flow;
   - frontend/MFE: emitter or navigation plus the receiving component or route.
4. Trace from the entry trigger to the observable business outcome. Include branches only when they
   change the outcome, recovery, notification, or persisted state.
5. Classify every material edge as `Confirmado`, `Inferencia`, `Faltante`, or `Contradicho`. Never
   promote a repository name, URL, dependency, one-sided config hit, or existing diagram to proof.
6. Render the document with the exact reference contract. Split diagrams when more than 12 nodes
   would make one view unreadable.
7. On update, preserve still-supported manual context, replace contradicted generated claims, and
   retain unresolved gaps with refreshed evidence status. Do not change the file when current
   evidence produces no material difference.
8. Inspect the final diff for unintended secrets, personal paths, raw logs, unsupported claims, and
   duplicate destinations before reporting the local artifact.

## Boundaries

- Do not auto-select a flow, scan a backlog, schedule updates, create a cron, or run continuously.
- Do not create or update a one-repository `ARCHITECTURE.md`; use
  `sky-document-repository-architecture` for that artifact.
- Do not claim deployment, environment behavior, or runtime success from source code or documentation.
- By default, omit raw tokens, keys, passwords, cookies, connection strings, real customer/Prod
  data, unrelated full payloads, and raw tool output. Preserve confirmed QA/Stage functional test
  data when it is material. If the user explicitly requests an exact sensitive value in this exact
  local artifact, warn once and honor that scope without inferring commit, push, or publication.
- Do not commit, push, publish, or write to Jira, Confluence, or Google Docs.
