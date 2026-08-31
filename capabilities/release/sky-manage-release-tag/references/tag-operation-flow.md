# Tag operation flow

Use this operational flow together with `release-tag-contract.md`. The parent
workflow owns release scope and semantic inclusion/exclusion; this capability
owns exactly one annotated tag.

## When to use

Use one of these modes:

- create `vX.Y.Z` after a metadata-only release commit;
- recreate an exact tag after an approved rebuild;
- correct an annotated message;
- rename a mistaken version;
- verify local and remote tag object, peeled commit, and message.

If the request describes `base tag -> target tag -> later tag -> merge
--no-ff`, stop the single-tag flow. Use the optional
`sky-rebuild-tag-chain` only when installed and explicitly selected; do not
turn a multi-tag history rewrite into independent single-tag operations.

## Required inputs

| Input | Meaning |
| --- | --- |
| `repo_root` | Exact repository root. |
| `tag_name` | Exactly `vX.Y.Z`. |
| `release_commit` | Exact release commit to which the tag must peel. Metadata-only by default; combined only for a verified tag-chain rebuild. |
| `changelog_file` | Existing `changelog.md` or `CHANGELOG.md`. |
| `version` | Same version without `v`. |
| `semantic_scope` | Parent result proving required behavior and exclusions. Required for recreation/rewrite. |

The tag never points to a later `merge --no-ff` commit.

## Step 1: Inspect current refs

Run the bundled helper from this capability directory:

```bash
python3 scripts/inspect_release_tag.py \
  --repo <repo-root> \
  --tag vX.Y.Z \
  --remote origin \
  --expected-commit <release-commit>
```

First resolve the requested target and exact reconstruction source. Do not infer
the source from a tag name or timestamp. Then collect the remote baseline and
selected source:

```bash
python3 scripts/snapshot_remote_tag.py \
  --repo <repo-root> --remote origin --tag vX.Y.Z \
  --source-ref <full-ref-or-sha>
```

Use `--source-remote` instead when the user selected the published remote tag.
The helper stores the remote tag under an immutable private ref, leaves the
same-named local tag untouched, and returns the user-selected source as a
literal `source_ref` peeled SHA. An explicit local source that contains newer rebuild work
remains selected; the remote is comparison evidence, not an automatic
replacement. Stop for exact confirmation when
`requires_exclusion_confirmation` is true.

## Step 2: Validate the release commit

Read the version section from the exact commit, not the current worktree or a
later merge:

```bash
git -C <repo-root> show '<release-commit>:<changelog-file>'
git -C <repo-root> log -1 --format=%s <release-commit>
git -C <repo-root> diff-tree --no-commit-id --name-only -r \
  '<release-commit>^' '<release-commit>'
```

Require:

- subject exactly `🏷️ vX.Y.Z with VC-123[ and VC-456]`, with exact ticket
  parity against the linked version bullets; a confirmed no-ticket release may
  use `🏷️ vX.Y.Z` only when the version section also has no ticket key;
- one version section with matching version/date/type;
- only changelog, package version, and required lockfile metadata in the
  release commit by default;
- for `sky-rebuild-tag-chain` one-commit mode, parent semantic-scope proof and
  an explicit allowlist for every functional path in the release commit;
- parent semantic-scope proof for every recreated or rewritten tag.

Build/tests, matching changelog text, equality to `main`, or ancestry alone do
not replace semantic-scope proof.

## Step 3: Build the annotated message

Write a temporary message file from that version section using
`release-tag-contract.md`. Preserve the subject, required blank second line,
release type, category order, and linked bullets. Do not reuse a stale tag
message blindly.

## Step 4: Preview authorization

For local creation, show tag, release commit, changelog source, message, and
whether an existing local/remote tag was found.

For publication or rewrite, show exactly:

```text
Tag to publish:
- vX.Y.Z -> <peeled release commit>

Previous ref:
- vX.Y.Z -> object <old tag-object> / peeled <old release-commit> | not applicable

Remote mutation:
- create | force-replace | rename
```

Require explicit approval for the exact remote mutation. A release, MR, Jira,
or Confluence approval does not imply tag publication or force replacement.

## Step 5: Create the annotated tag

Create with verbatim cleanup so Git does not rewrite the contracted message:

```bash
git -C <repo-root> tag -a --cleanup=verbatim \
  -F <message-file> vX.Y.Z <release-commit>
```

For replacement/rename, record the old remote object and peeled SHAs through
`snapshot_remote_tag.py --source-remote` before
deleting or replacing the tag. Never create or publish backup tags. Tags are
the only ref type that may use a force publication, and only with explicit
approval. Never force-push a branch from this capability.

For a rename, publish and verify the new tag first; delete the wrong remote tag
only after the new tag is present remotely and the old object/peeled SHAs have
been recorded.

## Step 6: Verify before and after publication

Immediately verify locally:

```bash
git -C <repo-root> cat-file -t vX.Y.Z
git -C <repo-root> rev-parse vX.Y.Z
git -C <repo-root> rev-parse 'vX.Y.Z^{}'
git -C <repo-root> cat-file tag vX.Y.Z
```

After approved publication, re-run the bundled helper against `origin`.
`remote refs: OK` requires fresh remote object and peeled-ref evidence. If a
push succeeds but read-back is unavailable, report `pending`, not `OK`.

If a tag pipeline fails only because a pre-merge
`validate_tag_in_main`-equivalent job requires the tag commit to be integrated
to `main`, report that separately from build/test deployability. When early
pipeline evidence is requested, use the MR pipeline for the exact commit/tag
checkpoint; never call the ancestry-only failure a functional validation pass.

## Output

Return the exact report from `release-tag-contract.md`. Keep previous refs,
hashes, validation, and tag mechanics in the user/handoff response only; never
paste them into an MR description.
