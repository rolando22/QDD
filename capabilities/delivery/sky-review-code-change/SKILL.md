---
name: sky-review-code-change
description: 'Review a Sky code diff for correctness, architecture, contract compatibility, types, tests, security, and regressions. Use for code review or pre-MR review; do not modify the code, execute the delivery workflow, or declare functional QA PASS.'
---

# Review Code Change

## Operating Contract

Review the exact local diff or GitLab MR without changing it. Findings are
evidence-backed and actionable; review readiness is not functional QA evidence.
When the user requests low-budget review or the workspace preference is
`budget_mode: low`, load `../../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). Perform one focused
pass over changed lines and immediate consumers. Skip optional style,
performance or historical exploration when the diff has no relevant signal;
keep correctness, security, changed-contract and regression checks plus the
exact review output contract. In step 5, trace Git history only if behavior is
removed, a fallback is added, or an introducing-commit decision is needed.

## Independence when composed by delivery

Read [references/review-loop.md](references/review-loop.md) when composed by
ticket implementation or correction. It defines the shared evidence checker.

For ticket implementation and correction workflows, the reviewer must be a
separate instance or human that did not author the change. Record its real
identity, exact candidate, stable finding IDs and report for the composing
workflow's review loop. Self-invoking this capability does not prove independence.
On re-review, verify each blocking finding's correction and failed-case re-test
on the current complete diff. Review all in-scope producer meanings and
transformations rather than trusting normalized fixtures or the implementer's
prior conclusion. This capability remains read-only; the workflow owns fixes,
validation and the evidence record. Do not invoke a workflow from here.

## Review Order

Review in this priority order so correctness is never hidden by style:

1. business correctness and regression behavior;
2. producer/consumer contract compatibility;
3. Clean Architecture and configuration ownership;
4. TypeScript types, async/concurrency, and error handling;
5. tests and contract protection;
6. security and sensitive data;
7. performance, observability, naming, and style.

## Procedure

1. Establish the intended behavior and exact diff. Classify the target as a
   GitLab MR or a local/code-candidate review.
2. Review correctness and regression risk before style.
3. Check architecture boundaries, configuration, hardcoding, types, error handling,
   security, observability, concurrency, performance, naming, and focused test
   coverage using [references/sky-review-checklist.md](references/sky-review-checklist.md).
4. For any payload, routing key, persisted value, URL, or shared state change,
   verify the immediate consumer and side effect using
   [references/contract-risk.md](references/contract-risk.md).
   For a main/QA change on a path potentially used in TSTS, load the TSTS impact standard from
   `../../../docs/standards/tsts-configuration-impact.md` (source) or
   `../_qdd-docs/standards/tsts-configuration-impact.md` (flat runtime).
   Review the changed code/contracts and TSTS result; report a demonstrated
   missing TSTS change or unsupported `NO_TSTS_IMPACT` claim as a scoped
   follow-up by default, not a merge blocker. Treat it as a gate only when the
   request explicitly requires TSTS acceptance or the same incompatibility
   breaks an in-scope target. Do not equate a file match with a valid
   environment-specific value.
5. Trace the changed behavior's Git history and functional contract. If the same ticket/initiative
   introduced an incorrect behavior, report any fallback, controlled runtime rollback, feature
   flag, compatibility branch, or alternate path that keeps it reachable. Such a path is acceptable
   only when the DoR or an explicit user instruction identifies the protected contract; cite that
   authorization in the review.
6. Report only actionable findings with tight file/line evidence. For a GitLab
   MR, use the canonical GitLab MR review template. For a local/code candidate,
   use the detailed severity template. Separate residual risk and missing
   runtime proof.

If there are no findings, say so and list remaining validation gaps. Do not fix,
commit, push, publish, or invoke another workflow.

## Finding Rules

- Hardcoded secrets, proven architecture violations, an incompatible immediate
  consumer, or missing required regression protection block the merge.
- Preserving an incorrect behavior introduced by the active initiative as a fallback, feature flag,
  compatibility path, or runtime alternative blocks the merge unless explicitly authorized.
- Every finding names `file:line`, impact, and a concrete correction.
- Include supported positive observations to keep the review constructive, but
  never invent praise merely to fill a section.
- Report confirmed facts, inference, contradicted evidence, and unverified gaps
  distinctly. A dirty/stale checkout does not prove a remote MR state.
- Say `Listo para merge ✅` only when the reviewed candidate and required local
  validation actually support it.

## Reference Loading

1. Read [references/review-output-contract.md](references/review-output-contract.md)
   before writing the review.
2. When the conditional contract-risk gate applies, also read
   [references/contract-risk.md](references/contract-risk.md).
3. For Sky TypeScript, NestJS, Vue, HTTP, persistence, or RabbitMQ changes,
   read [references/sky-review-checklist.md](references/sky-review-checklist.md).

Preserve every section required by the selected template. In the detailed
local/code template, keep all severity buckets even when empty. In the GitLab
MR template, omit only an empty optional finding section as the contract
allows. Findings include `file:line` and a concrete explanation. Do not replace
either standard review with an unstructured summary.
