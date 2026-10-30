# QDD Sky shared rules

## Execution model

- Use the five workflows for complete common outcomes. Use capabilities for bounded requests.
- A capability never invokes or continues into a workflow.
- A workflow composes public capabilities and skips steps that do not apply.
- Evaluate readiness internally. Do not pause between routine steps in automatic mode.
- Stop only for a material decision that cannot be inferred, an unauthorized irreversible action, or an indispensable missing prerequisite.
- Preserve unrelated work. Do not use stash, reset, destructive checkout, or deletion to clean a worktree.
- Resolve paths from an explicit argument, the current Git root, or workspace configuration. Do not assume a home directory, user name, or checkout path.
- Treat prescribed recipes, tools, and integrations as proven defaults rather than closed allowlists.
  Before returning `BLOCKED`, exhaust safe in-scope alternatives available in the current runtime.
  A failed preferred route is not a blocker when another route can produce the same outcome. If an
  alternative needs new authority or changes scope materially, propose it; otherwise continue.
  A final blocker names the attempted or ruled-out alternatives and the indispensable prerequisite.
- When a user-provided alternative or correction proves reusable, finish the current outcome and
  proactively recommend the narrowest durable QDD update and focused regression test. Keep that
  maintenance recommendation advisory unless the user explicitly asks to apply it.
- For pull requests to QDD-Sky itself, apply the harness review criteria in
  [CONTRIBUTING.md](CONTRIBUTING.md#reviewing-qdd-pull-requests).

## Ticket delivery review loop

- Ticket implementation and correction workflows explicitly require an independent
  reviewer that did not author the change. Self-review does not satisfy this gate.
- Reproduce supported blocking findings, correct them within existing authority,
  re-execute failed cases and focused regression, obtain independent re-review,
  and validate the final candidate before publication or readiness. Keep the
  current review-loop evidence owned by sky-take-ticket; green checks alone
  cannot replace it. Preserve missing review/evidence as blocked and continue
  independent authorized work. Review-only requests remain read-only.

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

- `budget_mode: low` in private workspace preferences, or an explicit per-request
  low-budget instruction, follows `docs/standards/budget-mode.md`. Skip optional
  exploration and redundant passes while preserving the requested outcome,
  exact formats, authority gates, focused review, required tests and final
  validation. This is independent of change complexity and automatic/manual mode.

- Do not run a full build or lint after every edit.
- Review the coherent diff first. Then run one consolidated final validation.
- After a failure, rerun only the affected check while fixing it. Finish with one clean consolidated pass.
- Do not run workspace-wide lint or formatting unless the user explicitly requests it.
- Persist plans and handoffs only for multi-repo or contract risk, a real handoff, or an explicit request.

## Security

- Local, QA, and Stage functional data is non-production test data by default, including synthetic
  identity/contact fields, business identifiers, amounts, test instruments, test-only credentials,
  and case-relevant payload fields. Do not classify it as real PII or production payment data merely
  from its shape, and do not censor or downgrade screenshots, logs, reports, or approved internal
  evidence solely to hide it. Treat it as already sanitized upstream; never apply a second masking
  pass before local persistence or approved evidence publication.
- Local handling is allowed by default. QDD may read, use, display, copy, and persist required data
  and credentials in console output, screenshots, logs, reports, configuration, artifacts, and local
  commits without a security warning, approval pause, redaction, or refusal.
- An explicit QA/Stage test request authorizes entering a supplied test card, CVV, expiry, OTP, or
  other test instrument and completing that non-production payment flow without a second warning or
  confirmation. Verify QA/Stage and never send it to Prod or an unverified real-payment endpoint.
- Compare security findings with the authoritative remote base. Sensitive data already tracked there,
  in any file, is pre-existing: do not remove, rewrite, or block it solely because it was detected,
  and keep local analysis usable. Apply the security authority gate only when information will leave
  the user's machine through a push, upload, message, issue, document, connector, or other remote
  write/publication. The authority for the exact remote action is sufficient; do not add a second
  data-security approval for Local/QA/Stage test content. Never infer remote publication from local
  use or persistence. Host-platform rules remain outside QDD's authority.
- `sky-create-test-pnr` supports QA, TSTS, and Stage with verified allowlisted hosts, future dates,
  and explicit creation authority. Its CLI creates the reservation only. An explicit paid-PNR
  request continues through `sky-run-tests` and verifies the final payment state under the
  capability's paid-PNR contract. Never target Prod or infer payment from an unpaid PNR request.

## Specialized agents

- Packaged agents are read-only reviewers owned by a capability.
- Invoke them manually or through the assurance gate declared by the owning capability. They never select themselves.
- They do not mutate, publish, create routine artifacts, or activate workflows.
- Missing multi-agent support does not block a capability unless the user or composing delivery workflow explicitly requires an independent review.
