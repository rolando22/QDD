# Handoff contract

## Principle

Workflows orchestrate. Capabilities execute one operation. A result may
recommend the next entry point, but a capability never executes it implicitly.

An internal handoff never substitutes for an exact public artifact format. When
a workflow composes a capability that owns an MR body, Jira evidence comment,
Jira deploy Step, QA result, architecture document, or release document,
preserve that capability's referenced format unchanged and attach the handoff
separately.

Ticket delivery and correction require the independent review loop packaged by
`sky-review-code-change/references/review-loop.md`. The workflow orchestrates
correction and validation; the review capability remains read-only. Its checker
blocks incomplete or stale evidence, never certifies semantic correctness or QA.

## Operation ownership

| Operation | Single owner | Workflow responsibility |
|---|---|---|
| Ticket readiness and ambiguity | `sky-refine-ticket` | `sky-take-ticket` decides whether refinement is required and continues when ready. |
| Implementation plan | `sky-plan-change` | `sky-take-ticket` preserves the plan order or performs bounded in-context planning when no durable artifact is justified. |
| Normal ticket branch | `sky-create-ticket-branch` | `sky-take-ticket` selects it only for a clean branch from a confirmed base. |
| Mixed-history ticket reconstruction | `sky-reconstruct-ticket-branch` | `sky-take-ticket` selects it instead of normal branch creation; release preparation never selects it. |
| Production edit | `sky-implement-change` | Delivery/remediation workflows route only production findings here. |
| Code-test edit | `sky-write-code-tests` | Delivery/remediation workflows route only test findings here. |
| Code review | `sky-review-code-change` | Use an independent reviewer; preserve finding IDs, reproduce/fix/re-test blockers, obtain re-review and current review-loop evidence before final readiness. |
| Local validation | `sky-run-local-validation` | The workflow requests one consolidated realizable pass and retains any unavailable check as a blocker or explicit residual verification. |
| Commit | `sky-commit-changes` | The workflow supplies the exact reviewed paths and required subject. |
| Standalone branch publication | `sky-push-branch` | Used directly when the outcome is an updated existing branch/MR, such as QA remediation. |
| MR creation | `sky-create-mr` | Owns the explicit same-named source-branch push, exact MR body, idempotent lookup, and read-back. Workflows pass their prepared SHA and do not repeat readiness evidence. |
| Repository architecture document | `sky-document-repository-architecture` | Owns one repository `ARCHITECTURE.md`; it does not create a cross-repository flow artifact. |
| Cross-repository flow document | `sky-document-cross-repository-flow` | Owns one explicitly requested durable end-to-end flow; no workflow creates or refreshes it implicitly. |
| QA planning artifact | `sky-plan-tests` | `sky-verify-change` selects the smallest strategy and uses the durable owner only when a plan artifact is justified. |
| QA execution record | `sky-run-tests` | `sky-verify-change` supplies a file plan/manifest or the internal composed envelope and preserves execution states. |
| QA evidence verdict | `sky-assess-qa-evidence` | `sky-verify-change` keeps it independent from execution and publication. |
| QA assessment audit | `qa_evidence_auditor` | Challenges the proposed owner assessment; never emits a second primary assessment. |
| Jira QA publication | `sky-publish-qa-evidence` | `sky-verify-change` invokes it only with current `PROVES` and exact approval. |
| Dynatrace query | `sky-query-dynatrace` | Investigation/verification supplies the exact service, window, and correlator. |
| Kubernetes evidence | `sky-inspect-k8s-workload` | Investigation/verification correlates its runtime result with other owner outputs. |
| Grafana application logs | `sky-query-grafana` | Investigation/verification supplies environment, service, UTC window and correlator; pod health remains with Kubernetes. |
| SABRE classification | `sky-triage-sabre` | Investigation/verification routes any required DQL or Kubernetes read to its specialized owner. |
| Release branch | `sky-create-release-branch` | `sky-prepare-release` supplies the confirmed base, manifest, order, and exclusions. |
| Release metadata | `sky-update-release-metadata` | `sky-prepare-release` confirms version and later delegates commit/tag operations. |

Transitive installation does not transfer ownership. A capability may depend on
another capability only when it actually composes that bounded prerequisite;
the parent workflow remains responsible for completing its declared outcome.

## Common result and terminal state

Every handoff declares one common result class:

- `DONE`: the intent was completed and verified within its scope.
- `PARTIAL`: the result is useful, but a non-blocking part is missing.
- `BLOCKED`: a concrete precondition, authority, or piece of evidence is missing.
- `FAILED`: the operation ran and did not achieve the expected result.

It also declares the workflow-specific terminal state, such as `MR_READY`,
`INVESTIGATED`, `RELEASE_READY`, or `TAG_PUBLISHED`. QA keeps execution,
evidence, and publication states separate. The common class never replaces or
contradicts those specific states.

Default mapping:

- `DONE`: `MR_READY`, `INVESTIGATED`, `RELEASE_READY`, `TAG_PUBLISHED`, or an overall `PASS`;
- `FAILED`: an overall `FAIL` or another executed operation that did not achieve its expected result;
- `BLOCKED`: workflow or verification blocked by a precondition, authority, or indispensable evidence;
- `PARTIAL`: explicitly reduced scope with a useful result, without presenting the full objective as complete.

The emitted handoff uses neutral Spanish:

```text
Estado:
Último salto confirmado:
Primer salto fallido: ninguno confirmado | salto y evidencia
Primer salto no verificado: ninguno | salto y prueba faltante
Confirmado:
Inferencias:
Faltante:
Artefactos:
Mutaciones realizadas:
Siguiente capacidad sugerida:
Autoridad adicional requerida:
```

Do not combine a proven failure with a boundary that has not been verified. If
there is no confirmed failure, use `ninguno confirmado`. If the flow is proven
end to end, use `ninguno` for the first unverified hop.

A recommendation does not grant authority.

Readiness is not a gate. The workflow evaluates it internally and continues
automatically. It does not request confirmation between routine stages. It
stops only for:

- a material decision that cannot be inferred;
- an unauthorized irreversible action;
- an indispensable precondition or access.

Do not write one Markdown file per stage. Persist a plan or handoff only for
multi-repository or contract-risk work, a real handoff, or an explicit request.

### Manual mode

Manual mode does not add a confirmation for every capability. It groups work
and pauses at only two boundaries:

1. before the first local mutation, with scope, repositories, and a compact plan;
2. after consolidated validation and before the first commit or remote effect.

Actions with separate authority, including PNR creation, Jira or Confluence
writes, tag publication or rewrite, merge, deploy, and PROD, retain their
explicit gate. A manual pause returns the full envelope in the active context.
It does not create a Markdown file unless a persistence rule applies.

## Workflow: `sky-take-ticket`

```text
sky-refine-ticket?
→ sky-plan-change?
→ [sky-verify-deployment / sky-inspect-k8s-workload / sky-query-dynatrace /
   sky-trace-rabbitmq / sky-triage-sabre]? (runtime bug only)
→ sky-create-ticket-branch
→ sky-implement-change
→ sky-write-code-tests
→ sky-trace-contract?
→ sky-review-code-change
→ correct findings
→ sky-run-local-validation (consolidated final pass)
→ sky-commit-changes
→ sky-create-mr (owns prerequisite sky-push-branch)
```

- A clear, low-risk ticket may skip refinement and a durable plan.
- An HTTP, RabbitMQ, or shared-persistence contract requires `sky-trace-contract`.
- Multi-repository work repeats branch, validation, commit, push, and MR for
  each required repository in the traced compatibility order.
- A request to complete a ticket with `sky-take-ticket` includes its `MR_READY`
  promise. The workflow composes `sky-create-mr`, which owns the prerequisite
  `sky-push-branch` and creates the MR without an extra readiness pause. A real access restriction,
  repository policy, or explicit exclusion returns `PARTIAL` or `BLOCKED`; it
  does not turn a routine stage into a checkpoint.
- The workflow ends before environment acceptance QA and release preparation.
- Positive readiness continues without a checkpoint. Incomplete readiness
  blocks only when it reveals a material decision or indispensable precondition.

## Workflow: `sky-investigate-issue`

Common capabilities:

```text
sky-explore-code
→ sky-verify-deployment?
→ sky-inspect-k8s-workload?
→ sky-query-grafana? (application logs when Kubernetes is unavailable or Grafana is configured)
→ sky-query-dynatrace?
→ sky-trace-contract / sky-trace-rabbitmq?
→ sky-triage-sabre?
```

The workflow is read-only. It ends with the first failed hop, blast radius,
evidence, and fix path. Recommending `sky-take-ticket` does not authorize
implementation.

## Workflow: `sky-verify-change`

```text
sky-verify-deployment?
→ sky-plan-tests?
→ sky-create-test-pnr?
→ sky-run-tests
→ [sky-inspect-k8s-workload / sky-query-grafana / sky-query-dynatrace /
   sky-trace-rabbitmq / sky-triage-sabre / sky-trace-contract]?
→ sky-assess-qa-evidence?
→ sky-publish-qa-evidence?
```

When QA returns a demonstrated failure, continue through the dedicated
correction loop rather than opening a second ticket-delivery path:

```text
sky-verify-change: FAIL with actionable QA artifacts
→ sky-fix-qa-findings
  → sky-implement-change
  → sky-write-code-tests
  → sky-review-code-change
  → correct code/test findings through their owning capability
  → sky-run-local-validation
  → RETEST_READY with failed cases + targeted regression
→ sky-verify-change resumes candidate verification and focused execution
→ PASS | next QA iteration | BLOCKED
```

When the failed boundary or cause is unknown, hand off first to
`sky-investigate-issue`. Once diagnosis is complete, a source QA iteration
returns to `sky-fix-qa-findings`; a non-QA implementation scope may use
`sky-take-ticket`.

Select browser, API, async, or mixed testing based on the observable side
effect. Keep these states separate:

- execution state;
- evidence completeness;
- Jira publication.

Publication requires explicit approval and read-back. A local `PASS` does not
prove QA or Stage behavior.

## Workflow: `sky-prepare-release`

```text
sky-write-release-notes?
→ sky-create-release-branch?
→ sky-update-release-metadata?
→ sky-run-local-validation
→ sky-commit-changes?
→ sky-create-mr?
→ sky-manage-release-tag?
→ sky-verify-release
→ sky-create-jira-deploy-step?
```

`sky-rebuild-tag-chain` is an explicit exceptional path, never a continuation
of a normal release. `sky-create-jira-deploy-step` owns the compact routine
promotion artifact and requires exact approval before a Jira write.
`sky-write-deploy-doc`,
`sky-publish-confluence-document`, and `sky-link-release-doc-in-jira` are used
only when a complex deliverable and its authority require them. Preparing a
release does not authorize a PROD deploy, merge, or Jira change.

## Authority gates

| Boundary | Behavior |
|---|---|
| Read-only to write | Continue automatically when the original intent already included that exact write |
| Local to push or MR in `sky-take-ticket` | The `MR_READY` intent covers source-branch push and MR creation; continue without a routine pause |
| Local to push or MR outside that promise | Require prior intent naming the target or explicit authority |
| Analysis-only investigation to fix | Stop and return the fix path |
| Bug whose correction was authorized in the original request | Runtime investigation is internal to `sky-take-ticket`; continue to the fix without a checkpoint |
| QA to Jira | Require approval for the exact content and ticket |
| Release to tag publication | Require approval for the exact refs |
| Test reservation to payment | PNR authority never grants payment authority; an explicit QA/Stage payment-test request, including use of a supplied test instrument, satisfies the separate payment authority and routes to a payment-safe execution owner without a second confirmation. |

## Optional packages

Core packages do not depend on `optional/` and cannot activate it automatically.
`sky-rebuild-tag-chain` is an advanced operation selected explicitly.
`sky-create-html-explainer` is a separate local artifact capability. Missing
optional packages never block a core handoff.

## Runtime compatibility

Handoffs use public names, not grouped source paths. An agent installed in
Codex or Claude must be able to resolve:

```text
<runtime>/<skill-name>/SKILL.md
```

No handoff may depend on a user's home directory, global runtime folders,
personal memory, or assets outside its package.
