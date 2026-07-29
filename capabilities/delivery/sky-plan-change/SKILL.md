---
name: sky-plan-change
description: 'Create an implementation-ready plan for a defined Sky change, including repositories, contracts, order, validation, and rollout. Use when the user asks how to implement or wants a plan; do not modify code, branches, Jira, or remote state.'
---

# Plan Change

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Outcome

Produce a decision-complete implementation plan without executing it.

## Procedure

1. Confirm the requested behavior, non-goals, acceptance criteria, and evidence.
2. Inspect the real code and configuration before naming owners or files.
3. For every changed cross-boundary value, apply `sky-trace-contract`.
4. Define repos, likely files/symbols, dependency order, compatibility, data
   handling, focused tests, final validation, and rollout/rollback observations.
5. Keep bounded plans in the active context. Persist under the configured artifact
   root only for multi-repo, contract-risk, a real handoff, or an explicit request.
6. Mark confirmed facts, inference, and remaining evidence separately.

Planning never creates branches, edits code, commits, publishes, or invokes a
workflow. When composed by an automatic workflow, return the plan in context
without pausing for approval; when called directly, end after the plan.

## Output

Use [references/plan-template.md](references/plan-template.md).
