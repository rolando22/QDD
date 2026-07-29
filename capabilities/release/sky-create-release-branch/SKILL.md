---
name: sky-create-release-branch
description: 'Create a local release branch from an explicit base and validated commit manifest. Use when the user asks for the branch construction itself. Do not use to choose an ambiguous base, edit release metadata, create tags, push, open an MR, or publish documentation.'
---

# Create Release Branch

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own only branch topology: base ref, ordered included commits, declared exclusions,
and the resulting local branch.

## Procedure

1. Resolve repository root, clean worktree, branch name, base ref, and ordered
   commits from explicit input or a validated manifest.
2. Refresh remote refs read-only before relying on them.
3. Stop only when base, ordering, or commit identity has more than one material
   interpretation.
4. Create `release/vX.Y.Z` locally from the declared base.
5. Apply only declared commits, oldest to newest. On conflict, report the exact
   commit/files; never guess through a contract or configuration conflict.
6. Prove `base..branch` contains exactly the declared functional commits.
7. Report the branch and diff. Do not create routine intermediate Markdown.

This capability does not bump versions, commit release metadata, create tags,
push the branch, or open an MR.
