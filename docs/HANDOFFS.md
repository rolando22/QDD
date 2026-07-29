# Handoff contract

## Principle

Workflows orchestrate. Capabilities execute one operation. A result may
recommend the next entry point, but a capability never executes it implicitly.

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
→ sky-push-branch
→ sky-create-mr
```

- A clear, low-risk ticket may skip refinement and a durable plan.
- An HTTP, RabbitMQ, or shared-persistence contract requires `sky-trace-contract`.
- Multi-repository work repeats branch, validation, commit, push, and MR for
  each required repository in the traced compatibility order.
- A request to complete a ticket with `sky-take-ticket` includes its `MR_READY`
  promise. The workflow composes `sky-push-branch` before `sky-create-mr` and
  creates the MR without an extra readiness pause. A real access restriction,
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
→ [sky-inspect-k8s-workload / sky-query-dynatrace /
   sky-trace-rabbitmq / sky-triage-sabre / sky-trace-contract]?
→ sky-assess-qa-evidence?
→ sky-publish-qa-evidence?
```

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
→ sky-reconstruct-ticket-branch?
→ sky-run-local-validation
→ sky-commit-changes?
→ sky-create-mr?
→ sky-manage-release-tag?
→ sky-verify-release
```

`sky-rebuild-tag-chain` is an explicit exceptional path, never a continuation
of a normal release. `sky-write-deploy-doc`,
`sky-publish-confluence-document`, and `sky-link-release-doc-in-jira` are used
only when the deliverable and its authority require them. Preparing a release
does not authorize a PROD deploy, merge, or Jira change.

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
| Test reservation to payment | Always out of scope. PNR authority never grants payment authority; payment testing requires a separate owner or system not distributed by this library |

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
