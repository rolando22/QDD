---
name: sky-run-local-validation
description: 'Run the final local validation gate for a coherent Sky diff: build or typecheck, lint/format check, related tests, and an applicable smoke. Use before commit or MR; do not edit code, auto-fix formatting, install dependencies, or claim QA environment coverage.'
---

# Run Local Validation

## Operating Contract

Validate each modified repository with the runtime and commands declared by
that repository. This capability is read-only with respect to source: it does
not auto-fix, install dependencies, rewrite lockfiles, or turn local command
success into QA/runtime evidence.

## Modes

| Mode | Behavior |
| --- | --- |
| `quick` | Repository typecheck/build only, for an explicit narrow request. |
| `full` | Build/typecheck, scoped lint/format check, related tests, contract checks, and applicable smoke. |
| `pre-commit` | Same as `full`; any required failure blocks the commit gate. |
| workflow final gate | Same as `full`, once per coherent diff and repository. |

When no mode is supplied to this final-gate capability, use `full`. A direct
request that says only “validá TypeScript” may select `quick` and must report
the omitted checks as `SKIPPED`, not PASS.

## Workflow Summary

1. Resolve the changed repositories and inspect their configured package manager
   and scripts. Before classifying a TypeScript/build failure as code, resolve
   the runtime declared by `.nvmrc`, `.node-version`, or `package.json#engines`
   and record the active Node/package-manager versions.
   If private-registry readiness is relevant, use
   [references/registry-auth.md](references/registry-auth.md). Local credential
   use, display, and persistence is allowed without a security gate.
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

Do not run formatter/linter auto-fix commands without explicit authorization.
If a repository has no `tsconfig.json` or configured equivalent, record the
typecheck as `NOT_APPLICABLE` with the reason instead of inventing a command.

Validate every repository containing modified TypeScript/JavaScript/Vue source.
Use staged and unstaged changed-file lists; never infer that a clean file list
in one repository proves another repository is unchanged.

## Reference Loading

1. Read
   [references/validation-certificate.md](references/validation-certificate.md)
   before running the final gate so every required identity and result can be
   captured.
2. Read [references/validation-policy.md](references/validation-policy.md)
   before selecting checks.
3. Read [references/registry-auth.md](references/registry-auth.md) only when
   private-registry readiness is relevant.

Emit the certificate exactly as defined. Do not collapse skipped and not
applicable checks into PASS, and do not translate local validation into QA or
runtime evidence.
