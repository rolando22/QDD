# Classic release preparation flow

Use this flow when the current repository or repository set must be prepared
with changelog, version/lockfile metadata, release commit, validation, and a
promotion handoff. Use the Jira Release manifest path when `fixVersion` or a
partial release determines the exact commit set.

## Related release capabilities

- `sky-write-release-notes`: create `release_notes.md` for an epic or ticket
  set and preserve pending MRs.
- `sky-create-release-branch`: construct a new local `release/vX.Y.Z` from
  release notes or a confirmed manifest.
- `sky-update-release-metadata`: update only changelog/version/required
  lockfile metadata and return the release-commit descriptor.
- `sky-manage-release-tag`: create, correct, rename, publish, or verify one
  annotated tag.
- `sky-create-jira-deploy-step`: draft or create the compact
  Historias + Repo/Tag/Changelog/Historias promotion Step.
- `sky-write-deploy-doc`: write the complete deploy document only when the
  release is complex or explicitly requested.

If existing tags must be moved or an older hotfix inserted into later tag
history, stop the normal release flow. Use the optional
`sky-rebuild-tag-chain` only when it is installed and the user explicitly
selects that advanced workflow.

## Step 1: Detect current repository state

Before asking for data that can be read locally, inspect:

```bash
pwd
git status --short
git branch --show-current
git fetch --tags
git tag --list 'v*' | sort -V | tail -5
git log --oneline --no-merges <last-release-tag>..HEAD
```

When present, read `package.json`, `.nvmrc`, `.node-version`, package-manager
metadata, and the repository changelog. Extract the ticket from the branch with
`[A-Za-z]+-\d+`, normalize it to its Jira key for links, and read current Jira
summary/type/fixVersion when Jira evidence is available.

If unrelated worktree changes exist, ask whether they belong to the release or
use an isolated worktree. Never discard, absorb, or rewrite them silently.

## Step 2: Choose the release path

- Current repo already contains the intended functional work: continue with
  metadata preparation.
- Epic or multi-ticket documentation is missing: use
  `sky-write-release-notes` first.
- New branch must contain selected commits from release notes/manifest: use
  `sky-create-release-branch`.
- Existing tags must move/rebuild: stop; use `sky-rebuild-tag-chain` only when
  installed and explicitly selected.
- Confirmed Jira Release/partial-release scope: resolve and carry the exact
  `sky-manage-jira-release` record and manifest.

Do not choose a classic full-main release when the request specifies a partial
manifest, and do not create a release branch merely to move tags.

## Step 3: Calculate and confirm each version

Calculate semver independently per repository:

- `MINOR`: new backward-compatible functionality or architecture change;
- `PATCH`: bug fix, hotfix, or compatible correction;
- `MAJOR`: breaking change, only with explicit confirmation.

Present one compact confirmation before editing release files:

```text
📦 [nombre-repo] — Deploy

Rama: <branch>
Ticket: <KEY> "<summary>"
Versión actual: X.Y.Z
Commits a deployar:
  <sha> <subject>

Versión sugerida: X.Y.Z (<major | minor | patch> bump)
Tag: vX.Y.Z
Type: PROD | HOTFIX

¿Confirmás la versión? (o indicá otra)
```

The tag is always `vX.Y.Z`; never use `STAGE-X.Y.Z`, `prod-X.Y.Z`, or another
environment prefix. In multi-repository mode, confirm versions independently;
never reuse one repository's version by assumption.

## Step 4: Update release metadata

Invoke `sky-update-release-metadata` and preserve its exact contract:

- insert the version section after `Unreleased` and before history;
- preserve the repository's changelog filename/date convention;
- use the declared `PROD` or `HOTFIX` type and applicable standard categories;
- link one confirmed bullet per ticket;
- modify only the package version field;
- regenerate only the required root/workspace lockfile version metadata;
- keep functional code out of the metadata commit.

Do not touch scripts, dependencies, devDependencies, or unrelated manifest
fields merely to bump a version. A dependency or transitive lockfile delta
requires separate functional authorization.

## Step 5: Validate before release commit

Use the runtime declared by `.nvmrc`, `.node-version`, or package engines.
Regenerate the correct package-manager lockfile and run repository-declared
release checks. For TypeScript repositories this includes `tsc --noEmit` or
the equivalent repository command.

Run build/tests and scoped lint/format when declared by the repository. Do not
auto-fix unrelated files or lower thresholds. A lockfile failure, TypeScript
error, required build/test failure, or inconclusive mandatory gate blocks the
release commit/tag path until resolved.

## Step 6: Create the metadata-only release commit

Use the commit owner and the exact subject from
`sky-update-release-metadata`:

```text
🏷️ vX.Y.Z with VC-123
🏷️ vX.Y.Z with VC-123 and VC-456
```

Stage only the repository changelog, package version, and required lockfile
metadata. Verify staged paths before committing. Every linked release ticket
must appear once in the subject and every subject ticket must be a linked
release bullet. Use `🏷️ vX.Y.Z` only for a confirmed no-ticket release.

## Step 7: Push and tag only within authority

Push only the current feature/fix/release branch when branch publication is
part of the request. Never push directly to `main`/`master` and never
force-push a branch.

When an annotated tag is requested, use `sky-manage-release-tag`; do not create
an inline `git tag -m` tag. It must point to the metadata-only release commit.
Any later `merge --no-ff` remains after the tag and the corresponding MR keeps
squash disabled.

If the release branch is ready/published but tag creation was not already
authorized, ask exactly one ownership question:

```text
El branch `release/vX.Y.Z` está preparado en `<repo-name>`.
¿Querés que cree el tag `vX.Y.Z` ahora, o lo vas a crear vos?
```

If the user will create it, return the exact relative capability invocation
and required inputs rather than a personal filesystem command:

```text
sky-manage-release-tag create --repo <repo-root> --tag vX.Y.Z --release-commit <sha>
```

Once the tag exists and the repository's release topology requires joining the
release branch with current `main`, ask before that merge when it was not
already authorized:

```text
¿Querés mergear `main` en `release/vX.Y.Z` con `--no-ff`?
El tag queda en el commit de release anterior al merge y el MR debe ir sin squash.
```

Verify the current remote `main` before merging. The merge commit is later than
the tag, uses the repository's generic release-merge subject, and must not
move/recreate the tag. Do not promise an MR with zero changes without proving
the current branch comparison.

Tag publication/rewrite keeps its exact explicit approval and fresh remote
object/peeled-ref verification even if other release actions were authorized.

## Step 8: Compose the Jira Step

After every repository/tag pair is current, invoke
`sky-create-jira-deploy-step`. Its Jira description is exactly one ascending
`Historias:` list and one unified Repo/Tag/Changelog/Historias table, as owned
by that capability's contract. Do not add MRs, QA evidence, validation,
dependencies, deploy order, rollback, notes, or Confluence links.

Show the exact draft and obtain approval for project, parent, issue type,
dynamic owner, required fields, summary, Historias list, table, and
create/update intent.
`Paso regular` must be created initially in `Backlog`; never transition it to
correct a different initial state.

## Step 9: Complex documentation only when applicable

Invoke `sky-write-deploy-doc` only when explicitly requested or supported risk
requires deploy order, RabbitMQ, configuration, persistence/migrations,
feature-flag sequencing, multi-repository contract order, or non-trivial
rollback/operational prerequisites. Drafting does not authorize Confluence or
Jira publication.

## Step 10: Multi-repository and final handoff

Execute metadata, validation, release commit, and tag proof independently for
each repository. Aggregate only after every row has its own evidence.

For a release-branch flow, show this summary table before the complete release
handoff and preserve its columns/order:

```markdown
| Repository | Branch | Tag | Main merged | Status |
|-------------|--------|-----|-------------|--------|
| <repo-name> | release/vX.Y.Z | vX.Y.Z | ✅ (verified) | ✅ complete |
| <repo-name> | — | vX.Y.Z | — | ⏭️ tag already existed |
| <repo-name> | release/vX.Y.Z | pending | ⏳ | ⏳ tag pending |
```

Use `✅` only for work and current evidence actually completed by the composed
capabilities. Do not label an unverified MR comparison as `0 changes` or a
local tag as published.

Return `release-handoff.md` exactly and include the next responsible action,
for example MR creation, pending tag approval, Jira Step approval, or complex
deploy-document publication. Do not claim Stage/Prod deployment from release
preparation evidence.
