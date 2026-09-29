---
name: sky-plan-change
description: 'Create an implementation-ready plan for a defined Sky change, including repositories, contracts, order, validation, and rollout. Use when the user asks how to implement or wants a plan; do not modify code, branches, Jira, or remote state.'
---

# Plan Change

## Outcome

Produce a decision-complete implementation plan without executing it.

## Operating Contract

Plan a coordinated Sky change across one or more repositories. Preserve
topological dependencies, immediate-consumer compatibility, validation between
phases, and operational rollback. Do not execute the plan from this
capability.

When the user supplies an existing plan, do not silently replace its phase,
step, dependency, file, or acceptance-criteria identifiers. A later
`sky-take-ticket` workflow resumes those identifiers from repository evidence.

When the user requests low-budget planning or the workspace preference is
`budget_mode: low`, load `../../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). Focus on the named
repository, changed boundary, immediate consumer and required validation; do
not perform broad discovery or an advisory TSTS review without a concrete
in-scope reason. Preserve the exact plan template when a plan is requested.

## Procedure

1. Confirm the requested behavior, non-goals, acceptance criteria, and evidence.
   Accept a ticket, technical specification, or existing planning brief as the
   primary input.
2. Use `sky-consult-knowledge-source` for every candidate repository before
   broad exploration. Reuse current, complete architecture documentation and
   inspect current code/configuration for changed, stale, or contract-critical
   claims. In low-budget mode with an established single-repo owner, start from
   the directly affected code; consult architecture when ownership or a changed
   boundary needs it.
3. Inspect the real code and configuration before naming owners or files.
4. For every changed cross-boundary value, apply `sky-trace-contract`.
   When the proposed main/QA change may share code or a contract with TSTS, load
   `../../../docs/standards/tsts-configuration-impact.md` from the source tree or
   `../_qdd-docs/standards/tsts-configuration-impact.md` in a flat installation.
   Use its incremental changed-file/consumer check only for a plausible TSTS
   path. State any TSTS impact as a scoped follow-up, not a prerequisite for
   unrelated QA/Stage work; do not propose copying QA values into TSTS by default.
5. Define repos, likely files/symbols, dependency order, compatibility, data
   handling, error policy, focused tests, final validation, monitoring, and
   rollout/rollback observations.
6. Keep bounded plans in the active context. Persist under the configured artifact
   root only for multi-repo, contract-risk, a real handoff, or an explicit request.
7. Mark confirmed facts, inference, and remaining evidence separately. Record
   which knowledge documents were used and which claims required direct source
   verification.

For every phase and step, specify the exact repository and relative physical
file path; create/modify/delete action; technical details; error/timeout/retry
policy; dependencies; complexity; responsible role when evidenced; acceptance
criteria; compatibility condition; focused tests; monitoring; and validation.
Never use an ambiguous location such as "the controller". If the plan includes
code, DTOs, validators, schema fields, or interfaces, show only a unified diff
with `--- a/<path>` and `+++ b/<path>` and at most three unchanged context lines.
If a step fails during later execution, the executor must stop that dependency
path and re-plan before continuing downstream.

Planning never creates branches, edits code, commits, publishes, or invokes a
workflow. When composed by an automatic workflow, return the plan in context
without pausing for approval; when called directly, end after the plan.

## Output

Use [references/plan-template.md](references/plan-template.md).

## Reference Loading

Read [references/plan-template.md](references/plan-template.md) completely
before drafting any plan. Preserve every heading and per-phase field. Mark a
non-applicable field explicitly instead of deleting it, so the plan remains a
stable multi-repository handoff contract.
