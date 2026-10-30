---
name: sky-write-code-tests
description: 'Write focused unit, component, or code-level contract tests for a Sky change. Use when the user asks to add tests, coverage, or regression protection; do not change production behavior merely to make a test pass or execute environment QA.'
---

# Write Code Tests

## Operating Contract

Write the smallest code-level regression protection that demonstrates the
requested behavior in the repository's existing framework. Do not change
production behavior merely to make a test pass and do not substitute code tests
for functional QA.

## Reference Loading

Read `references/sky-nestjs-testing.md` completely before writing tests in a
NestJS Sky repository. Its framework, layer, fixture, minimum-case, RabbitMQ
contract, and coverage rules are deterministic project conventions. A stricter
repository-local convention wins and must be reported.

## Workflow Summary

1. Identify the observable behavior and the smallest appropriate test boundary.
2. Reuse the repository's test framework, builders, fixtures, and naming. For a
   NestJS Sky repository using `@suites/unit`, load and apply
   `references/sky-nestjs-testing.md`; do not replace `TestBed.solitary()` with
   direct class construction or hand-written dependency mocks.
3. Reuse existing coverage first. Cover the success path, relevant failure path,
   and changed contract edge. Add cases only for missing required behavior, a
   concrete regression, or a changed contract; each case must add evidence.
4. Keep mocks at external boundaries; do not mock away the behavior under test.
5. Run only the new or directly affected tests while authoring.
6. Report untestable runtime assumptions separately.

This capability may edit tests and test helpers only. A necessary production fix
belongs to `sky-implement-change`. Full build/lint belongs to
`sky-run-local-validation`.

## Completion Checklist

- Happy path covered.
- Dependency error covered.
- Business guard rejection proves dependencies were not called when applicable.
- Null, undefined, and empty-array edges are covered when behavior distinguishes
  them.
- Reusable fixtures follow `src/test/data/*.json` when that convention exists.
- Changed HTTP/RabbitMQ/persistence contracts protect the immediate consumer,
  not only the producer.
- Coverage remains at least 60% for branches, functions, lines, and statements
  unless repository or CI policy is stricter. Never lower a threshold to pass.
