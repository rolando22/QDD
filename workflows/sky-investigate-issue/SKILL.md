---
name: sky-investigate-issue
description: 'Investigate an unexpected local or runtime issue from symptom to evidence-backed cause. Use for bugs, failing flows, production alerts, unexplained errors, or cross-service runtime incidents. Do not use to implement a fix, run planned QA acceptance, or mutate an environment.'
---

# Investigate Issue

## Goal

Find the last confirmed hop, first failed hop when one is proven, first unverified hop, business
impact, and next decisive cut.
This workflow is read-only. It may compose the runtime capabilities in `dependencies.txt`, but those
capabilities remain independently invocable and never expand into this workflow.

## Entry Gate

Determine or obtain:

- environment: local, QA, TSTS, Stage, Prod, or unknown;
- symptom, expected behavior, and observed behavior;
- service/repository candidates;
- time window and stable correlators such as trace ID, registry ID, PNR, or request ID;
- whether the input came from a failed `sky-verify-change`.

If the environment is absent and cannot be inferred, ask once before querying runtime evidence.
Otherwise continue automatically through read-only cuts without readiness questions. Keep the
investigation in active context unless multi-repo/contract risk, a real handoff, or an explicit
request requires a durable artifact.

## Execution Mode

At entry, load the adaptive-execution standard from the first path that exists:
`../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. Apply it
before any terminal `BLOCKED` result.

At entry, read `.sky-ai/preferences.md` from the active workspace when it exists. If it does not
exist, use automatic mode for this run and offer the portable first-use setup without blocking the
investigation. Because this workflow is read-only, both automatic and manual modes continue through
routine evidence collection without pauses between capabilities. Pause only for indispensable
access, a material non-inferable decision, or an action outside this workflow. Do not create routine
Markdown checkpoints.
Resolve `budget_mode` from the request or preference. If `low`, load
`../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). In `low`, take the
smallest decisive read first and stop widening once the cause or next decisive
artifact is identified; preserve environment, correlator and certainty gates.

## Workflow

Before classification, read `references/classification-playbooks.md`
completely. Use its P1 session/auth, P2 RabbitMQ consumer, P3 deploy regression,
data/persistence, and local-code gates without executing their prohibited
recovery or mutation actions.

1. Map the visible symptom to the smallest plausible service path.
2. Select only the necessary read capability:
   - Kubernetes for scoped QA/TSTS/Stage pod and log evidence;
   - Grafana for scoped QA/TSTS/Stage application logs when Kubernetes logs or
     kubeconfig are unavailable, or when Grafana is the configured log surface;
     use only the target environment, without turning optional TSTS coverage
     into a prerequisite for a QA/Stage investigation;
   - Dynatrace for observability queries and cross-service time correlation;
   - RabbitMQ for publisher, routing, consumer, ACK/NACK, and DLQ;
   - SABRE for provider/session/functional-response classification;
   - contract tracing when the value crosses repository boundaries.
3. Trace producer → transport → consumer → persistence → observable side effect when the issue
   crosses a boundary.
4. Separate direct evidence, inference, contradicted hypotheses, and missing evidence.
   For booking/payment failures, correlate the payment response, registry state,
   and the same reservation's logs before classifying fraud, booking, or an
   environment issue. Do not infer payment success from PNR creation alone.
5. Stop widening when one specific artifact can decide the remaining uncertainty.

## Prohibited Actions

Do not edit code, create test data, create a PNR, restart pods, replay messages, change configuration,
rollback, deploy, or publish externally. A proposed operational command is not an executed action.

## Terminal States

- `INVESTIGATED`: return classification `ROOT_CAUSE_CONFIRMED`, `CAUSE_LIKELY`, or
  `NOT_REPRODUCED` with its evidence.
- `BLOCKED`: access, correlation, or artifact identity still prevents a defensible conclusion
  after equivalent in-scope evidence routes were attempted or ruled out.

## Handoff

- A real verification `FAIL` with a QA summary/iteration returns to
  `sky-fix-qa-findings` when the user authorized correction. Use
  `sky-take-ticket` only when there is no QA iteration and a ticket or explicit
  emergency implementation scope exists.
- A verification `BLOCKED` returns to its missing deployment/access/fixture prerequisite; do not
  relabel it as a code bug.
- Preserve the envelope in `references/investigation-handoff.md`.

Before every terminal response, read that reference and return the complete
envelope without renaming or dropping fields. Runtime capability outputs remain
embedded evidence and are not reformatted into incompatible summaries.
