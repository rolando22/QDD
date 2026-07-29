---
name: sky-commit-changes
description: 'Create a structured local Sky commit from an intentional staged scope. Use when the user asks to commit or a workflow reaches its commit gate; do not create or switch branches, push, open an MR, or include unrelated work.'
---

# Commit Changes

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Verify the current non-main ticket branch and inspect all worktree changes.
2. Select only files belonging to the requested change.
3. Review the staged diff for secrets, generated noise, unrelated edits, and
   required metadata.
4. Build the repository-conformant message and commit locally.
5. Verify commit SHA, subject, trailers, staged state, and remaining changes.

Never add AI attribution or `Co-Authored-By`. Stop after the local commit.
