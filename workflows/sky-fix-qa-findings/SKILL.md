---
name: sky-fix-qa-findings
description: 'Turn an existing QA summary and case artifacts into triaged code fixes on the existing feature branches and a re-test-ready handoff. Use when the user asks to fix bugs from a QA iteration, close the QA-to-development loop, or prepare a re-test. Do not invent defects, recreate feature branches from default, or publish Jira evidence.'
---

# Fix QA Findings

## Goal

Parse one QA iteration, distinguish actionable defects from environment or
upstream decisions, apply only supported fixes to existing feature branches,
validate them, and return `RETEST_READY` or a precise blocker.

## Reference Loading

Read `references/retest-handoff.md` and `references/fix-state-contract.md`
completely at workflow entry. Preserve the handoff's
section order, defect states, source-case links, per-repository identity, and
re-test instructions.

Also load the adaptive-execution standard from the first path that exists:
`../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. Apply it
before returning a finding or workflow state as `BLOCKED`.

Resolve `budget_mode` from the explicit request or `.sky-ai/preferences.md`.
If `low`, load `../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). In `low`, keep the
investigation, fix and re-test set to demonstrated failed cases plus targeted
regression. Preserve classification, one combined review, required validation,
state reconciliation and the exact re-test handoff.

## Invocation

- Argument hint: `<summary-or-iteration> [--iteracion N] [--solo ID,...] [--dry-run] [--resume] [--close]`

```text
/sky-fix-qa-findings <summary-or-iteration> [--iteracion N] [--solo ID,...] [--dry-run] [--resume] [--close]
```

`--solo` narrows the selected finding IDs but preserves all unselected findings
in state. `--dry-run` permits discovery, parsing, classification, and the final
preview only. `--resume` requires state reconciliation. `--close` renders the
current handoff and may not turn pending work into a completed state.

## Preconditions

- Require a QA summary or iteration directory and its case artifacts.
- Resolve ticket, tested candidate, environment, repositories, source branches,
  and existing MRs when present.
- Ignore machine-specific absolute paths inside imported reports. Resolve each
  repository by identity through portable workspace discovery.
- For each affected repository, use the existing local or remote feature/fix
  branch. Never create it from the default branch merely because it is missing.

## Workflow

1. Compute the source summary MD5, initialize or reconcile the portable state,
   and apply the selected invocation flags. Then parse the summary and related case files. Preserve PASS, FAIL, BLOCKED,
   ERROR, OBSERVATION, pending-manual, and environment-omitted states without
   collapsing them.
2. Classify every finding:
   - `FIX`: bounded code defect supported by evidence;
   - `DEFENSIVE_FIX_AND_ESCALATE`: safe local guard plus a distinct upstream or
     architectural cause that remains unresolved;
   - `CONFIG`: repository-owned configuration/tooling correction;
   - `TESTS`: missing focused regression protection;
   - `VERIFY_EXISTING`: report says fixed; prove it on the current branch;
   - `ESCALATE`: no safe local change or a material product/architecture decision;
   - `BLOCKED`: insufficient identity, reproduction, branch, or contract evidence.
   When the failed boundary or cause is still unknown, return that finding to
   `sky-investigate-issue` with the existing QA artifacts. Do not turn this
   remediation workflow into a second runtime investigation.
3. Map each actionable item to repository, file/symbol, acceptance criterion,
   and cases it should unblock. Do not convert an observation into a defect
   without contradictory evidence.
4. Inspect the knowledge source through `sky-consult-knowledge-source` when it
   can resolve architecture or ownership. Verify the failing current path in
   code before editing.
5. Inspect dirty state and branch/remote identity. Preserve unrelated work; use
   a separate worktree or return `BLOCKED` when the existing checkout cannot be
   used safely.
6. Delegate the smallest supported production-code fix to
   `sky-implement-change`. Keep this implementation operation separate from
   test creation. For a defensive fix, keep the happy path contract unchanged
   and record the upstream cause separately.
   For a changed cross-repository value, complete `sky-trace-contract` before
   the edit and retain any incompatible immediate consumer as a blocker.
7. After the implementation diff exists, delegate focused regression tests for
   the demonstrated failure to `sky-write-code-tests`. Do not add unrelated
   production changes while creating tests.
8. Apply `../../capabilities/delivery/sky-review-code-change/references/review-loop.md`
   (source) or `../sky-review-code-change/references/review-loop.md` (flat runtime). Explicitly delegate
   the combined diff to an independent reviewer using `sky-review-code-change`;
   the implementer cannot approve its own correction. Preserve finding IDs,
   reproduce and correct supported blockers through the owning capabilities,
   re-execute failed cases plus focused regression, and obtain independent
   review of the corrected complete candidate. Run one consolidated
   `sky-run-local-validation` per repository after the last correction.
   Require current `REVIEW_LOOP_ACCOUNTED` from the review capability checker before
   publication or `RETEST_READY`. Missing independence, stale evidence,
   a downstream contract mismatch or a failing check blocks the handoff.
9. Commit and push the exact existing feature branches when the request is to
   leave them ready for re-test. Never force-push. An existing MR is updated by
   the branch push; do not create another MR unless explicitly requested.
10. Define the exact re-test set: only the failed cases and targeted regression,
    with corrected candidate identity, required deployment, fixtures, authority,
    observable result, and evidence requirement. Return `RETEST_READY` when that
    handoff is complete. QA execution remains owned by `sky-verify-change`; this
    workflow never infers PASS from a code fix or local validation.
11. Return the exact re-test handoff to the originating verification workflow.

If any modified repository is confirmed as PCI by its current GitLab path or
explicit ownership evidence, append the same final PCI documentation alert as
`sky-take-ticket`: name the repository and point to the separate CAB/RFC
documentation at
`https://skyagile.atlassian.net/wiki/spaces/SD/pages/3990847494/Comit+Consultivo+de+Cambios+CAB`
required before the PCI flow continues. Do not infer that the documentation is
missing or perform an external write.

After each completed classification, edit, validation, commit, or push read-back,
atomically persist the state described in
`references/fix-state-contract.md`. State is resumability evidence, never proof
of current Git, MR, deployment, or QA truth.

## Terminal States

- `RETEST_READY`: every actionable finding is fixed/verified or explicitly
  escalated, focused validation passes, required branch publication is verified,
  and the exact re-test set is defined.
- `PARTIAL`: some supported fixes are complete but at least one separately
  identified finding remains pending without invalidating completed work.
- `BLOCKED`: indispensable identity, branch, contract, access, or validation is
  still missing after equivalent in-scope routes were attempted or ruled out.
- `FAILED`: a demonstrated implementation or validation contradiction remains.

This workflow does not publish Jira evidence, transition issues, merge, deploy,
or claim QA PASS from local validation.
