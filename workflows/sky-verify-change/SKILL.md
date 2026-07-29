---
name: sky-verify-change
description: 'Verify a known candidate change with a risk-based local or QA/Stage strategy, execution results, evidence assessment, and optional approved publication. Use when the user asks whether a change is ready, passes QA, or satisfies acceptance criteria. Do not use to investigate an unknown incident or prepare a release.'
---

# Verify Change

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Goal

Prove expected behavior for an identified candidate without confusing test execution, evidence
quality, Jira publication, or deployment health. Compose only the capabilities in
`dependencies.txt`.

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

- `automatic`: continue through safe selection, execution, and evidence assessment without
  readiness prompts.
- `manual`: pause only before the first local/shared mutation and after consolidated execution and
  assessment before the first remote write. Do not pause between capabilities or create a Markdown
  file for a pause.

PNR creation and Jira publication retain their explicit authority gates.

## Workflow

1. Select the smallest sufficient strategy. Persist a test plan when the user asks for one or the
   work is multi-repo, has contract risk, or needs a real handoff.
2. Classify each case by environment and side effect.
3. If a PNR is required, use `sky-create-test-pnr` only when the original request explicitly
   authorizes creating that non-production state.
4. Run the selected cases with `sky-run-tests`; do not silently broaden the test set.
5. For backend, async, provider or cross-repo cases, use only the runtime
   evidence capability needed to prove the selected observable effect:
   Kubernetes workload inspection, Dynatrace, RabbitMQ, SABRE or contract
   tracing. Runtime evidence supports the executed case; it does not expand the
   verification into incident diagnosis.
6. For promotion-relevant QA/Stage cases, assess the captured evidence independently.
7. Publish Jira evidence only after explicit approval and a current qualifying assessment.
8. Produce the three independent state dimensions below.

Readiness is internal. In automatic mode do not pause between safe checks, test selection, execution,
and assessment already covered by the verification request. Block only for a material decision,
irreversible/shared effect, or indispensable access/evidence.

## State Dimensions

Ejecución:

- `PASS`: executed result matches the expected result.
- `FAIL`: executed result contradicts the expected result.
- `BLOCKED`: the case did not execute because a prerequisite is missing.
- `NOT_RUN`: the case was intentionally outside the selected scope.

Evidencia:

- `PROVES`, `PARTIAL`, `DOES_NOT_PROVE`, or `NOT_EVALUABLE`.

Jira:

- `NOT_REQUESTED`, `PENDING`, or `DONE`.

Never infer one dimension from another.

## Terminal State

The workflow terminal state is the overall execution result: `PASS`, `FAIL`, or `BLOCKED`.
`NOT_RUN` applies only to an individual case outside the selected scope and is never the overall
terminal state. Evidence verdict and Jira publication status remain independent dimensions.

## Handoffs

- `FAIL` → `sky-investigate-issue` with `references/verification-handoff.md`.
- `BLOCKED` → deployment, access, fixture, or environment prerequisite; do not diagnose code yet.
- `PASS` with no blocking contract risk may suggest `sky-prepare-release`; never execute that
  workflow unless the user explicitly requested release preparation.
- After a fix, rerun the failed scenario plus targeted regression rather than the entire plan by
  default.
