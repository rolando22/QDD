---
name: sky-verify-change
description: 'Verify a known candidate change with a risk-based local or QA/Stage strategy, execution results, evidence assessment, and optional approved publication. Use when the user asks whether a change is ready, passes QA, or satisfies acceptance criteria. Do not use to investigate an unknown incident or prepare a release.'
---

# Verify Change

## Goal

Prove expected behavior for an identified candidate without confusing test execution, evidence
quality, Jira publication, or deployment health. Compose only the capabilities in
`dependencies.txt`.

## Reference Loading

At workflow entry, read `references/verification-handoff.md` completely. It is the exact terminal
handoff contract. Preserve its section order, labels, per-case table, state vocabularies, and
aggregation rules. Carry each capability's contracted output forward without renaming fields or
collapsing independent states.

Also load the adaptive-execution standard from the first path that exists:
`../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. A failed
preferred tool or surface does not make the case `BLOCKED` while an equivalent
in-scope route can produce the required observation.

For QA/Stage, also load `../../docs/standards/data-authority.md` in the source
tree or `../_qdd-docs/standards/data-authority.md` in a flat installation.
Carry captured test data and media forward intact; do not create a censored
parallel artifact between execution, assessment, and approved publication.

## Gate 0 — Candidate Identity

Record the ticket/change, repositories, expected SHA/tag/image, target environment, acceptance
criteria, and changed boundaries. For QA/Stage, call `sky-verify-deployment` before functional tests.

- `DEPLOYED_MISMATCH` or `UNVERIFIED` → stop before test selection or
  acceptance execution. Return execution `BLOCKED`, evidence `NOT_EVALUABLE`
  for the expected candidate, and every acceptance case as `NOT_RUN`.
- A local PASS never becomes a QA/Stage PASS.
- Every participating repository must match the intended candidate.

## Execution Mode

At entry, read `.sky-ai/preferences.md` from the active workspace when it exists. If it does not
exist, use automatic mode for this run and offer the portable first-use setup without blocking the
authorized verification.
Resolve `budget_mode` from the request or preference. If `low`, load
`../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). In `low`, select only
the smallest sufficient cases and evidence surfaces; preserve deployment
identity, actual execution, exact output artifacts and required evidence gates.

- `automatic`: continue through safe selection, execution, and evidence assessment without
  readiness prompts.
- `manual`: pause only before the first local/shared mutation and after consolidated execution and
  assessment before the first remote write. Do not pause between capabilities or create a Markdown
  file for a pause.

PNR creation and Jira publication retain their explicit authority gates.

## Workflow

1. Select the smallest sufficient strategy. Use `sky-plan-tests` and persist its
   exact `test_plan.md` when the user asks for one or the work is multi-repo, has
   contract risk, or needs a real handoff. Otherwise perform the same bounded
   planning step in the workflow and pass the selected cases through the exact
   composed execution envelope owned by `sky-run-tests`; do not omit planning
   merely because no plan file is created.
2. Classify each case by environment and side effect.
3. If a PNR is required, use `sky-create-test-pnr` only when the original request explicitly
   authorizes creating that non-production state.
4. Run the selected cases with `sky-run-tests`; do not silently broaden the test set.
5. For backend, async, provider or cross-repo cases, use only the runtime
   evidence capability needed to prove the selected observable effect:
   Kubernetes workload inspection, Grafana application logs, Dynatrace, RabbitMQ, SABRE or contract
   tracing. Query only the selected environment; TSTS evidence is optional for
   a QA/Stage case unless the user explicitly included TSTS acceptance. Runtime
   evidence supports the executed case; it does not expand the
   verification into incident diagnosis.
6. For promotion-relevant QA/Stage cases, assess the captured evidence independently.
7. Publish Jira evidence only after explicit approval and a current qualifying assessment.
8. Produce every independent state dimension below and the exact loaded verification handoff.

Readiness is internal. In automatic mode do not pause between safe checks, test selection, execution,
and assessment already covered by the verification request. Block only for a material decision,
irreversible/shared effect, or indispensable access/evidence.

## State Dimensions

Deployment:

- `DEPLOYED_MATCH`, `DEPLOYED_MISMATCH`, `UNVERIFIED`, or `NOT_APPLICABLE` for local-only work.

Normalized QDD execution:

- `PASS`: executed result matches the expected result.
- `FAIL`: executed result contradicts the expected result.
- `BLOCKED`: the case did not execute because a prerequisite is missing.
- `NOT_RUN`: the case was intentionally outside the selected scope.

Detailed Sky execution:

- `PASS`, `FAIL`, `OBSERVATION`, `PENDING MANUAL`, `BLOCKED`, `ERROR`, or
  `OMITTED BY ENVIRONMENT`.

Visual evidence:

- `PRESENTE` or `PENDIENTE`.

Evidence verdict:

- `PROVES`, `PARTIAL`, `DOES_NOT_PROVE`, or `NOT_EVALUABLE`.

Jira publication:

- `NOT_REQUESTED`, `PENDING`, or `DONE`.

Never infer one dimension from another. Use the exact lossless execution mapping owned by
`sky-run-tests`; retain both normalized QDD and detailed Sky states in every case row.

## Terminal State

The workflow terminal state is the overall normalized execution result: `PASS`, `FAIL`, or
`BLOCKED`. `NOT_RUN` applies only to an individual case outside the selected scope and is never the
overall terminal state. Apply the aggregation rules from the handoff contract: in particular,
`OBSERVATION`, `PENDING MANUAL`, `ERROR`, deployment mismatch, and missing immutable deployment
proof cannot aggregate to terminal `PASS`. Visual presence, evidence verdict, and Jira publication
remain independent dimensions.

## Handoffs

- `FAIL` with a reproducible QA iteration and actionable defect evidence →
  `sky-fix-qa-findings` with `references/verification-handoff.md`. That workflow
  keeps implementation, test creation, review, validation, and focused QA
  re-test preparation as separate operations. When it returns `RETEST_READY`,
  resume this workflow at candidate identity verification and execute only the
  failed cases plus targeted regression. Overall QA `PASS` remains owned here.
- `FAIL` whose cause or failed boundary is still unknown →
  `sky-investigate-issue`; diagnosis must not be mislabeled as a code fix.
- `BLOCKED` → deployment, access, fixture, or environment prerequisite still missing after
  equivalent in-scope routes were attempted or ruled out; do not diagnose code yet.
- `PASS` with no blocking contract risk may suggest `sky-prepare-release`; never execute that
  workflow unless the user explicitly requested release preparation.
- After a fix, rerun the failed scenario plus targeted regression rather than the entire plan by
  default.
