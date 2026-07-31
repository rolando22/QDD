---
name: sky-create-ticket-branch
description: 'Create a clean local feature or fix branch for a Sky ticket while preserving the existing worktree. Use when the user asks to start or create the ticket branch; do not commit, push, stash, reset, or implement the change.'
---

# Create Ticket Branch

## Operating Contract

Create one local ticket branch from a confirmed base while preserving every
existing worktree change. Own only branch creation; commit, push, MR, release,
and Jira operations remain separate.

## Workflow Summary

1. Resolve the repository and ticket explicitly.
2. Inspect branch, status, worktrees, default branch, and remote relationship.
3. Preserve all existing changes. If switching would overwrite or mix work, return
   `BLOCKED` with the exact paths instead of stashing or discarding.
4. Normalize the ticket to lowercase in the branch name. Select
   `feature/<ticket>` for features/tasks or `fix/<ticket>` for confirmed
   defects. For architecture changes or changes explicitly classified as able
   to break deploy, use the flat convention `feature-<ticket>` or
   `fix-<ticket>`. Keep Jira links, changelogs, tag messages, and MR titles in
   uppercase. Follow a stricter repository-local rule when present.
5. Create the branch from the confirmed base and verify its start SHA.

For a clean worktree, `scripts/create-ticket-branch.sh <ticket> <feature|fix>
<base-ref> [--flat]` provides the deterministic operation.

Stop after local branch verification. Do not commit, push, open an MR, or update
Jira.

## Critical Rules

- Never stash automatically, reset, discard, or delete tracked/untracked work.
- Never branch from a stale or inferred base when source and remote relationship
  are material to the request.
- Use lowercase ticket IDs in branch names and uppercase IDs in Jira links,
  changelog entries, tag messages, and MR titles.
- Default branch names are `feature/<ticket>` and `fix/<ticket>`; use flat
  `feature-<ticket>` or `fix-<ticket>` only for architecture/deploy-breaking
  changes or a stricter repository convention.

## Output

Repository, base, branch, start SHA, preserved worktree state, and result.
