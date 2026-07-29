---
name: sky-run-tests
description: 'Execute an explicitly selected test file, test kind, or test-plan subset and record normalized results. Use when the user asks to run unit, contract, integration, E2E, QA, or Stage tests. Do not broaden the suite, create missing shared fixtures, diagnose failures, assess evidence sufficiency, or publish.'
---

# Run Tests

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Execute only the requested test kind, files, cases, and environment. A direct capability call never
expands into `sky-verify-change` or `sky-investigate-issue`.

## Before Execution

1. Resolve repository, command/tool, selected cases, and environment.
2. Read local instructions and prefer the repository's existing scripts.
3. Classify side effects:
   - `READ_ONLY`;
   - `LOCAL_MUTATION`;
   - `ISOLATED_FIXTURE`;
   - `SHARED_MUTATION`;
   - `PAYMENT_OR_EXTERNAL_EFFECT`.
4. Stop when shared mutation or an external effect lacks explicit authorization.
5. Never default an unspecified run to QA, Stage, or Prod.

## Execution

- Run focused tests before broader regression.
- Preserve dependent-case order.
- Do not create a PNR implicitly; report `BLOCKED` with the missing fixture requirement.
- Do not execute unsafe cases in Stage or Prod.
- Record command/tool, candidate, environment, timestamps, and stable correlators.
- Capture observed artifacts without claiming they prove the acceptance criterion.

## Result Contract

Use `references/result-contract.md`. Emit:

- `PASS` only when the case executed and matched expected behavior;
- `FAIL` only when it executed and contradicted expected behavior;
- `BLOCKED` when it did not execute;
- `NOT_RUN` when the case was intentionally outside the selected scope.

Always produce a normalized summary in active context. Create durable result files only when the
user requests them or a multi-repo/contract-risk/real-handoff case needs them. Do not infer evidence
quality or Jira status from PASS, and do not pause for readiness approval when a workflow composed
the authorized run.
