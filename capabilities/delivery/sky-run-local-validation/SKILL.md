---
name: sky-run-local-validation
description: 'Run the final local validation gate for a coherent Sky diff: build or typecheck, lint/format check, related tests, and an applicable smoke. Use before commit or MR; do not edit code, auto-fix formatting, install dependencies, or claim QA environment coverage.'
---

# Run Local Validation

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Resolve the changed repositories and inspect their configured package manager
   and scripts.
   If private-registry readiness is relevant, use
   [references/registry-auth.md](references/registry-auth.md) without exposing
   or materializing credentials.
2. Select the smallest sufficient final gate from
   [references/validation-policy.md](references/validation-policy.md).
3. Run build/typecheck, lint or format check, related tests, and smoke once after
   the diff is coherent.
4. On failure, report the exact command and cause. After a fix by another
   capability, rerun only the affected check, then close with one clean gate.
5. Produce a certificate with repo, candidate SHA or dirty diff identity, commands,
   status, duration, and unexecuted checks.

Never run workspace-wide lint/format without explicit request. Local success is
`CODE_EVIDENCE`, not QA PASS.
