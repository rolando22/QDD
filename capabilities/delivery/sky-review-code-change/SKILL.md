---
name: sky-review-code-change
description: 'Review a Sky code diff for correctness, architecture, contract compatibility, types, tests, security, and regressions. Use for code review or pre-MR review; do not modify the code, execute the delivery workflow, or declare functional QA PASS.'
---

# Review Code Change

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Establish the intended behavior and exact diff.
2. Review correctness and regression risk before style.
3. Check architecture boundaries, configuration, hardcoding, types, error handling,
   security, observability, and focused test coverage.
4. For any payload, routing key, persisted value, URL, or shared state change,
   verify the immediate consumer and side effect using
   [references/contract-risk.md](references/contract-risk.md).
5. Report only actionable findings, ordered by severity, with tight file/line
   evidence. Separate residual risk and missing runtime proof.

If there are no findings, say so and list remaining validation gaps. Do not fix,
commit, push, publish, or invoke another workflow.
