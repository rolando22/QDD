---
name: sky-write-code-tests
description: 'Write focused unit, component, or code-level contract tests for a Sky change. Use when the user asks to add tests, coverage, or regression protection; do not change production behavior merely to make a test pass or execute environment QA.'
---

# Write Code Tests

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Identify the observable behavior and the smallest appropriate test boundary.
2. Reuse the repository's test framework, builders, fixtures, and naming.
3. Cover the success path, relevant failure path, and changed contract edge.
4. Keep mocks at external boundaries; do not mock away the behavior under test.
5. Run only the new or directly affected tests while authoring.
6. Report untestable runtime assumptions separately.

This capability may edit tests and test helpers only. A necessary production fix
belongs to `sky-implement-change`. Full build/lint belongs to
`sky-run-local-validation`.
