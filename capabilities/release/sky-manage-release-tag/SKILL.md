---
name: sky-manage-release-tag
description: 'Verify, create, publish, or explicitly rewrite one annotated Sky release tag with changelog-derived content and peeled-commit proof. Use when one exact vX.Y.Z tag operation is requested. Do not use to rebuild a multi-tag chain, choose release scope, merge branches, or infer force-push approval.'
---

# Manage Release Tag

## Owner

Own the single-tag contract: `vX.Y.Z`, annotated object, changelog-derived
message, exact release commit, previous object/peeled ref snapshot, and remote
verification.

## Reference Loading

1. Read `references/tag-operation-flow.md` completely before inspecting,
   creating, publishing, replacing, renaming, or verifying one tag.
2. Read `references/release-tag-contract.md` completely before creating,
   replacing, or reporting a tag. Its changelog-derived annotated message and
   MR-independent final report are exact output contracts.

## When To Use

Use this support capability whenever a parent workflow needs one annotated
`vX.Y.Z` tag, a corrected tag message, a rename, a recreation, or exact tag
verification. Do not replace the parent release or tag-chain workflow.

## Required Inputs

Require repository root, tag name, release commit, changelog file, version, and
current remote evidence. A recreation/rewrite additionally requires a parent
semantic-scope result and an approved old/new ref mutation plan.

## Modes and authorization

- `verify`: read-only; compare local and remote object/peeled refs and message.
- `create`: requires exact tag, release commit, version section, and ticket scope.
- `publish`: requires explicit approval for the exact tag/ref.
- `rewrite`: requires recorded old/new object and peeled SHAs, validated
  semantic scope, and explicit force-push approval.

## Procedure

1. For read-only inspection, run the bundled helper from this skill directory:

   ```bash
   python3 scripts/inspect_release_tag.py \
     --repo <repo-root> \
     --tag <vX.Y.Z> \
     --remote origin \
     --expected-commit <release-ref>
   ```

   It uses exact `refs/tags/<tag>` names, peels annotated objects, compares
   fresh `ls-remote` object and peeled SHAs, emits JSON, and never fetches or
   writes a ref.
2. Before fetching or changing refs, resolve what the user wants to reconstruct
   and the exact source for it: the published remote tag or a literal local
   ref/commit SHA. If either is ambiguous, ask. Read the remote tag with fresh
   `ls-remote`; if its object is needed locally, fetch it only into an immutable
   `refs/qdd/remote-tag-snapshots/...` ref, never over `refs/tags/<tag>`. Keep the
   user's selected source unless it would omit remote history; in that case
   preview the exclusion and require confirmation before mutation.
3. Read the changelog section from the exact release commit.
4. Prove that commit changes only approved release metadata and matches the
   declared ticket scope.
5. Build the annotated message verbatim from the version section according to
   the exact message contract: title, blank line, release type, categories, and
   linked bullets.
6. For replacement, record the previous remote object and peeled SHAs from
   fresh `ls-remote` evidence before replacing
   the tag. Never create or publish backup tags; the recorded peeled SHA is the
   recreatable historical source ref.
7. Preview the exact local or remote mutation. Create or replace only the
   authorized tag, using `--cleanup=verbatim -F <message-file>`.
8. Verify annotated object, peeled commit, subject/body, and fresh remote refs.
   Return the exact compact report from the reference only to the user or
   release handoff; never place tag mechanics in an MR description.

Never tag a later `merge --no-ff` commit. Branch force-push and MR merge are out
of scope.
