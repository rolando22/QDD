---
name: sky-manage-release-tag
description: 'Verify, create, publish, or explicitly rewrite one annotated Sky release tag with changelog-derived content and peeled-commit proof. Use when one exact vX.Y.Z tag operation is requested. Do not use to rebuild a multi-tag chain, choose release scope, merge branches, or infer force-push approval.'
---

# Manage Release Tag

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own the single-tag contract: `vX.Y.Z`, annotated object, changelog-derived
message, exact release commit, peeled ref, backup for replacement, and remote
verification.

## Modes and authorization

- `verify`: read-only; compare local and remote object/peeled refs and message.
- `create`: requires exact tag, release commit, version section, and ticket scope.
- `publish`: requires explicit approval for the exact tag/ref.
- `rewrite`: requires old/new refs, backup name, validated semantic scope, and
  explicit force-push approval.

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
2. Read the changelog section from the exact release commit.
3. Prove that commit changes only approved release metadata and matches the
   declared ticket scope.
4. Build the annotated message verbatim from the version section: title, blank
   line, release type, categories, and linked bullets.
5. For replacement, snapshot object and peeled refs and create/publish the backup
   before replacing the tag.
6. Create or replace only the authorized tag.
7. Verify annotated object, peeled commit, subject/body, and fresh remote refs.

Never tag a later `merge --no-ff` commit. Branch force-push and MR merge are out
of scope.
