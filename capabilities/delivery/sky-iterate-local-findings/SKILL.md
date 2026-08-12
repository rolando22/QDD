---
name: sky-iterate-local-findings
description: 'Iterate an implemented ticket branch interactively with the developer: rebase it onto the freshly updated default branch, run it locally with proof that the local bundle is actually served, fix findings the developer reports (often environment-comparison screenshots), and hand off with everything uncommitted. Use when the developer wants to rebase an implemented branch, run it locally, and iterate on reported findings interactively. Do not commit, push, or create an MR; do not process formal QA iterations (sky-fix-qa-findings owns those); do not perform hotfix release-branch or tag mechanics; do not investigate unknown incidents.'
---

# Iterate Local Findings

## Owner

Own only the interactive developer loop on an already implemented ticket
branch: the rebase ritual, the proven local run, and finding-by-finding fixes
kept in the working tree. Commits belong to `sky-commit-changes`, pushes to
`sky-push-branch`, MRs to `sky-create-mr` — each only on explicit request.
Formal QA iteration remediation belongs to `sky-fix-qa-findings`. Release
branches and tags belong to `sky-create-release-branch` and
`sky-manage-release-tag`; route hotfix or release-mechanics requests there.
Unknown-incident investigation belongs to `sky-investigate-issue`.

## Operating Contract

The developer owns history; all fixes remain in the working tree. This
capability never commits, never pushes, and never rewrites remote state. It
reports whether a `git push --force-with-lease` would be needed after a rebase
without performing it. Every repository fact — branches touched, ports,
bundle paths, changed files — is answered from current repository evidence
(branch diffs, configuration, served responses), never from memory.

## Invocation

- Argument hint: `<ticket-or-branch> [--repos <name,...>] [--rebase-only | --run-only]`

```text
/sky-iterate-local-findings <ticket-or-branch> [--repos <name,...>] [--rebase-only | --run-only]
```

`--repos` restricts the loop to the named repositories. `--rebase-only` stops
after the rebase report. `--run-only` skips the rebase and goes straight to
the proven local run and iteration.

## Reference Loading

- Read [references/rebase-ritual.md](references/rebase-ritual.md) before any
  fetch or rebase. Its conflict prediction, changelog-conflict resolution, and
  post-rebase verification are mandatory.
- Read
  [references/local-iteration-contract.md](references/local-iteration-contract.md)
  before starting servers or editing a fix, and again before the handoff. Its
  served-not-just-compiled proof, fix discipline, and exact Spanish handoff
  template are mandatory.
- For host/MFE override mechanics, delegate to `sky-microfrontends` and its
  `../sky-microfrontends/references/local-override-recipes.md`. Resolve every
  placeholder from current repository evidence; never substitute a memorized
  port or bundle name. Do not duplicate those recipes here.

## Procedure

1. Resolve ticket, branch name, and affected repositories from explicit
   arguments and branch evidence (`git diff --stat <base>..<branch>` per
   repository), not from memory. Inspect current branch, dirty state, and
   running servers before any checkout; preserve unrelated work.
2. Unless `--run-only`, execute the rebase ritual per repository sharing the
   branch. A repository already up to date is a valid no-op — state it.
3. Unless `--rebase-only`, bring the flow up locally, prove the local bundle
   is served (not merely compiled), and hand the developer the URL, exact
   click-path, expected result, hard-reload warning, and the check that
   confirms they are on the local bundle. This is `ITERATION_READY`.
4. For each finding the developer reports, diff the evidence precisely before
   editing, fix at the right layer, lint only the touched files, confirm the
   dev server serves the new code, and tell the developer what to re-check.
   Keep every fix uncommitted.
5. When the developer closes the loop, emit the Spanish handoff from the
   contract template: repositories/branches answered from branch diffs,
   per-finding status, uncommitted-diff inventory, and the exact commands the
   developer must run themselves. This is `HANDED_OFF`.

## Boundary with sky-fix-qa-findings

`sky-fix-qa-findings` consumes a formal QA summary and case artifacts, triages
findings with its classification vocabulary (`FIX`, `CONFIG`, `TESTS`,
`ESCALATE`, ...), commits, pushes, and returns a re-test handoff. This
capability serves the opposite mode: a live developer reporting findings
interactively against a local run, with no QA artifacts and no history
mutation. If the input is a QA summary or iteration directory, route to
`sky-fix-qa-findings` instead.

## Terminal States

- `ITERATION_READY`: branch rebased and verified (or `--run-only`), local run
  proven served, developer handed the test instructions.
- `HANDED_OFF`: Spanish handoff emitted with per-finding status and the
  uncommitted-diff inventory; nothing committed or pushed.
- `BLOCKED`: an indispensable prerequisite is missing — unresolved rebase
  conflict outside the changelog pattern, unresolvable local-run value, or a
  dirty worktree that cannot be preserved safely.
