# QDD Sky shared rules

## Execution model

- Use the five workflows for complete common outcomes. Use capabilities for bounded requests.
- A capability never invokes or continues into a workflow.
- A workflow composes public capabilities and skips steps that do not apply.
- Evaluate readiness internally. Do not pause between routine steps in automatic mode.
- Stop only for a material decision that cannot be inferred, an unauthorized irreversible action, or an indispensable missing prerequisite.
- Preserve unrelated work. Do not use stash, reset, destructive checkout, or deletion to clean a worktree.
- Resolve paths from an explicit argument, the current Git root, or workspace configuration. Do not assume a home directory, user name, or checkout path.

## Git and publication

- Never push directly to `main` or `master`.
- Use `feature/<ticket>` or `fix/<ticket>` when a ticket exists.
- An MR request authorizes the required push of the exact source branch and MR creation. It does not authorize merge.
- A commit request authorizes selective staging and a local commit only.
- Tag rewrites require exact old and new object/peeled refs, semantic verification,
  and explicit remote approval. They never create or publish backup tags.

## Evidence and contracts

- Separate `Confirmado`, `Inferencia`, and `Faltante` in emitted Spanish results.
- For contract changes, trace producer, payload, routing or binding, consumer, persistence, and observable side effect.
- An incompatible consumer blocks `MR_READY` and `RELEASE_READY`.
- Local PASS, successful deployment, and QA PASS are separate claims.

## Output format contracts

- Treat every explicitly declared output template as a public compatibility
  contract. Preserve its headings, order, labels, tables, statuses, links,
  icons, conditional sections, and artifact name.
- Before generating or updating a contracted artifact, read the exact
  `references/` or `templates/` file named by the owning capability. A summary
  of required fields is not a substitute for the referenced format.
- A workflow delegates formatting to the capability that owns the output and
  carries that result forward without renaming fields, collapsing states, or
  inventing a parallel template.
- Additive internal metadata may accompany a contracted output only outside
  the artifact or in fields explicitly allowed by its contract.
- Repository-native templates take precedence only when the repository
  requires them. Record the deviation and preserve every compatible Sky
  standard field.
- When a public format changes intentionally, update its owner reference,
  consumers, catalog, and deterministic format-contract tests together.

## External writes

- Jira, Confluence, and Google Docs require a preview and explicit approval for the exact content and destination.
- Required remote reads are part of the request when access is available.
- Never infer authority for merge, PROD, payment, restart, rollback, or replay.

## Efficient validation

- Do not run a full build or lint after every edit.
- Review the coherent diff first. Then run one consolidated final validation.
- After a failure, rerun only the affected check while fixing it. Finish with one clean consolidated pass.
- Do not run workspace-wide lint or formatting unless the user explicitly requests it.
- Persist plans and handoffs only for multi-repo or contract risk, a real handoff, or an explicit request.

## Security

- By default, never expose or introduce tokens, API keys, bearer tokens, cookies, PII, or `BinarySecurityToken`.
- Compare security findings with the authoritative remote base. Sensitive data already tracked there,
  in any file, is pre-existing: do not remove, rewrite, or block it solely because it was detected,
  and keep its value redacted from output. Apply the default restriction only to newly introduced or
  changed data. If the user explicitly requests the exact addition or change, honor that scoped
  decision after making the risk clear.
- `sky-create-test-pnr` supports QA and Stage only, with an allowlisted host, future dates, and exact authorization. It never performs payment or targets Prod.

## Specialized agents

- Packaged agents are read-only reviewers owned by a capability.
- Invoke them manually or through the assurance gate declared by the owning capability. They never select themselves.
- They do not mutate, publish, create routine artifacts, or activate workflows.
- Missing multi-agent support does not block a capability unless the user explicitly requires an independent review.
