---
name: sky-create-release-branch
description: 'Create a local release branch from an explicit base and validated commit manifest. Use when the user asks for the branch construction itself. Do not use to choose an ambiguous base, edit release metadata, create tags, push, open an MR, or publish documentation.'
---

# Create Release Branch

## Owner

Own only branch topology: base ref, ordered included commits, declared exclusions,
and the resulting local branch.

## Reference Loading

1. Read `references/release-branch-flow.md` completely before choosing a base,
   locating repositories, inspecting existing tags, creating a worktree or
   branch, or applying commits.
2. Read `references/release-branch-summary.md` completely before creating the
   branch. Return its exact table and pending/not-applicable markers; do not
   imply that a tag, remote branch, merge, or MR exists when this capability
   did not create it.

## When To Use

Use this capability for a new local release branch built from
`release_notes.md` or a confirmed Jira Release manifest. If existing tags must
be moved/recreated, stop this flow and use the optional
`sky-rebuild-tag-chain` only when installed and explicitly selected. If only
one annotated tag operation is needed, use `sky-manage-release-tag`.

## Required Inputs

Require repository root, exact base, `release/vX.Y.Z`, independent repository
version, ordered commits, included tickets, and named exclusions. Resolve them
from the input artifact and current read-only evidence; do not infer omitted
commits from ticket ancestry.

## Procedure

1. Resolve repository root, clean worktree or isolated worktree, branch name,
   base ref, version, ordered commits, ticket scope, and exclusions from an
   explicit `release_notes.md` or validated Jira Release manifest. For a
   partial release, require a confirmed Jira Release and `Promotable: yes`.
2. Refresh remote refs read-only before relying on them.
3. Stop only when base, ordering, or commit identity has more than one material
   interpretation.
4. Create `release/vX.Y.Z` locally from the declared base.
5. Apply only declared commits, oldest to newest. On conflict, report the exact
   commit/files; never guess through a contract or configuration conflict.
6. Prove `base..branch` contains exactly the declared functional commits and
   that every named exclusion is absent through a falsifiable check.
7. Report the branch and diff using the exact reference summary. Do not create
   routine intermediate Markdown.

This capability does not bump versions, commit release metadata, create tags,
push the branch, or open an MR.
