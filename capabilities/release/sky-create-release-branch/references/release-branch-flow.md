# Release branch flow

Use this flow for a new `release/vX.Y.Z` branch assembled from an explicit
`release_notes.md` or a confirmed Jira Release manifest. When existing tags
must be moved or recreated, do not create a normal release branch. Use the
optional `sky-rebuild-tag-chain` only when installed and explicitly selected.

## Step 1: Read the release input

For `release_notes.md`, extract:

- every ticket key from `Tickets incluidos`;
- every repository name and GitLab URL from `Repositorios afectados`;
- the ordered commit SHAs and descriptions from `Commits incluidos`, grouped
  by repository.

For a partial Jira Release, use the exact manifest produced by
`sky-manage-jira-release`. It must contain a confirmed Jira Release,
`Promotable: yes`, base tag/source/status, repository, ordered commits, ticket
scope, and config/RabbitMQ/database flags.

If neither source establishes the included commits and their order, stop
before creating a branch.

## Step 2: Locate repositories

Resolve each repository from the current workspace, an explicit path, or the
repository URL. Search only below the active workspace; do not assume a
personal home layout. If a repository is missing, ask for its path or an
explicit `skip` decision.

Record one independent result per repository. A repository may use a different
version, base tag, or changelog convention from the others.

## Step 3: Verify current tags and refs

Refresh read-only remote refs before using them. Check whether an exact release
tag already exists and record its object and peeled commit.

- If the exact tag already proves the requested ticket/manifest scope, skip
  branch construction for that repository and report `tag already existed`.
- If the tag exists but its scope, message, or ancestry differs, stop. Do not
  replace it through this capability.
- A local tag that disagrees with fresh remote refs is not authoritative.

## Step 4: Confirm base, branch, and version

For each repository require:

| Input | Rule |
| --- | --- |
| `base_ref` | Exact tag or remote ref from current evidence. |
| `branch_name` | Exactly `release/vX.Y.Z`. |
| `version` | Exact semver for that repository, without assuming a shared multi-repo version. |
| `include_commits` | Ordered oldest to newest. |
| `excluded_scope` | Named exclusions or `ninguna declarada`. |

When version selection belongs to the caller, propose semver from the confirmed
change type and obtain one confirmation before mutation:

- `PATCH`: fixes and compatible minor corrections;
- `MINOR`: new backward-compatible functionality;
- `MAJOR`: breaking change, only with explicit confirmation.

Do not infer a base when a Stage candidate may need to reach Prod first. Carry
`baseTagSource` and `baseTagStatus` from the Jira Release manifest and stop if
that prerequisite may be skipped, rejected, or rebuilt.

## Step 5: Worktree and branch safety

Inspect current branch and worktree before mutation. If unrelated changes are
present, use an isolated worktree or stop for a scope decision; never discard,
stash, or absorb them silently.

Create the branch locally from the exact base:

```bash
git switch -c release/vX.Y.Z <base-ref>
```

If the branch already exists locally or remotely, do not overwrite it. Never
force-push the branch. Prove its exact content against the input manifest
before reporting it as reusable.

## Step 6: Apply commits

Apply only the declared commits, oldest to newest:

```bash
git cherry-pick <sha1> <sha2> <sha3>
```

Include chore/config commits when the source release notes or manifest includes
them; do not filter an already-confirmed release input by commit-message type.

On conflict, stop and report the exact commit and files. Do not guess through
application contracts, configuration, RabbitMQ, database, or lockfile
conflicts.

## Step 7: Prove branch content

Verify all of the following before returning `branch ready`:

```bash
git log --oneline <base-ref>..HEAD
git diff --name-status <base-ref>..HEAD
```

- every declared commit/delta is included in order;
- every named exclusion is absent through a falsifiable content/path check;
- no undeclared commit or functional delta is present;
- `base..branch` matches the release notes or manifest.

Ancestry or changelog text alone does not prove functional inclusion or
exclusion.

## Step 8: Hand off without broadening scope

Return `release-branch-summary.md` exactly. This capability does not update
release metadata, create the release commit, publish the branch, create a tag,
merge `main`, open an MR, or create Jira/Confluence artifacts.

The parent release workflow may then invoke, in order:

1. `sky-update-release-metadata`;
2. the commit owner;
3. release-specific validation and `sky-verify-release`;
4. `sky-manage-release-tag` only with the required authority;
5. the push/MR owner only when those remote actions are in scope.

When the repository flow requires a later `merge --no-ff`, the annotated tag
stays on the metadata-only release commit created before that merge. The
release/tag-chain MR keeps squash disabled.
