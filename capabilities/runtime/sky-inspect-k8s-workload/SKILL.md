---
name: sky-inspect-k8s-workload
description: 'Inspect scoped Kubernetes workload status, events, images, and logs in a named non-production environment. Use when the user asks to inspect pods or workloads, read logs, trace an entity in Kubernetes, or identify the deployed image. Do not diagnose the whole incident, restart/delete resources, change configuration, or access Prod.'
---

# Inspect Kubernetes Workload

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Perform read-only Kubernetes evidence collection. End after returning scoped evidence; never expand
into `sky-investigate-issue`.

Allowed operations are `get`, `logs`, `describe`, `config current-context`,
`config get-contexts`, and `auth can-i`. Never execute `delete`, `apply`,
`patch`, `edit`, `exec`, `rollout restart`, `scale`, or port-forward.

## Inputs

- environment/context;
- namespace or workload discovery clue;
- service/deployment when known;
- time window;
- entity/correlation ID or error signature.

Do not assume namespace equals service or derive a deployment solely by trimming a pod hash.

## Procedure

1. Load `SKY_K8S_ALLOWED_ENVIRONMENTS` and the matching
   `SKY_K8S_<ENV>_CONTEXTS` mapping from runtime
   configuration or `<workspace>/.sky-ai/qdd.env`.
2. Discover and use a read-only Kubernetes MCP. When it lacks the required log,
   event, or image operation, record `MCP status: INSUFFICIENT` and use
   `kubectl` with the verified context.
3. Resolve the configured context and verify it is QA, TSTS, Stage, or another explicitly allowed
   non-production context.
4. Discover namespaces/workloads narrowly when identifiers are incomplete.
5. Read workload status, restarts, readiness, image, and relevant events.
6. Fetch the smallest useful log window and containers, including previous logs only for observed
   restarts.
7. Filter locally by stable correlator before widening.
8. Redact credentials, tokens, personal data, and full sensitive payloads.

Use `references/read-recipes.md` as command patterns, not hardcoded infrastructure truth.

## Output

Return environment, context, workload/image, time window, direct log excerpts, correlators, missing
coverage, and `EXECUTED` or `NOT_EXECUTED`.

- `EXECUTED`: the read completed and returned usable Kubernetes evidence, including a valid empty
  result for the declared window.
- `NOT_EXECUTED`: no usable result exists because the tool was unavailable or access/preflight
  failed, was denied, or timed out. Also report whether a call was attempted and its redacted
  failure class.

Do not turn absence from a bounded window into proof that an event never occurred.
