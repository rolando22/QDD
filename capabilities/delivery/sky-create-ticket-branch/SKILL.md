---
name: sky-create-ticket-branch
description: 'Create a clean local feature or fix branch for a Sky ticket while preserving the existing worktree. Use when the user asks to start or create the ticket branch; do not commit, push, stash, reset, or implement the change.'
---

# Create Ticket Branch

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Resolve the repository and ticket explicitly.
2. Inspect branch, status, worktrees, default branch, and remote relationship.
3. Preserve all existing changes. If switching would overwrite or mix work, return
   `BLOCKED` with the exact paths instead of stashing or discarding.
4. Select `feature/<ticket>` for features/tasks or `fix/<ticket>` for confirmed
   defects. Follow a stricter repository-local rule when present.
5. Create the branch from the confirmed base and verify its start SHA.

For a clean worktree, `scripts/create-ticket-branch.sh <ticket> <feature|fix>
<base-ref>` provides the deterministic operation.

Stop after local branch verification. Do not commit, push, open an MR, or update
Jira.

## Output

Repository, base, branch, start SHA, preserved worktree state, and result.
