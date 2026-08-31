## Safety rules

- Never push to `main`/`master` directly.
- Never overwrite a branch with `--force`; use `--force-with-lease` only after explicit user approval.
- Tags are the exception: replacing tags uses `git push origin <tag> --force`, but only after explicit user approval and after local verification passes.
- Never create or publish backup tags. Record every original remote tag object
  and peeled SHA before deleting, moving, or replacing a target tag.
- Use peeled commits (`vX.Y.Z^{}`) for validation. Annotated tag object hashes are not enough.
- Do not use squash merge for the MR. Squash destroys the ancestry this flow exists to preserve.
- Do not create a second `*-squash` or presentation branch for the MR. The same rebuilt branch must contain the hotfix, every release bump/tag, and the final `merge --no-ff` commit.
- Do not treat a zero diff against `origin/main` as failure. For this flow the MR may exist only to join history back into `main`.
- In one-commit mode, combine the reconstructed historical delta, every correction intentionally folded into that existing tag, and the tag's release metadata. Unclassified functional drift is forbidden.
- In explicitly requested split mode, do not include release metadata (`changelog.md`, `CHANGELOG.md`, `package.json`, lockfiles) in the functional/delta commit. Put version/changelog changes in the release commit.
- Do not leave a code/test fix above a later tag. If one is found, rebuild from the previous release and fold it into the earliest tag that must contain it.

---

## Step 1: Snapshot refs

In the target repo, remote peeled refs are authoritative. Do not begin with
`git fetch --tags`: a divergent local tag can reject or obscure the exact
published source. For every base and target tag, run the helper owned by
`sky-manage-release-tag`:

```bash
python3 <manage-release-tag-dir>/scripts/snapshot_remote_tag.py \
  --repo <repo-root> --remote origin --tag <vX.Y.Z>
git status --short
git branch --show-current
```

The helper performs fresh `ls-remote` reads before and after its exact fetch,
stores the published tag under `refs/qdd/remote-tags/origin/<tag>`, verifies the
fetched object and peeled SHA, and reports whether the same-named local tag is
stale. It never overwrites `refs/tags/<tag>`. Build from the returned literal
`source_ref`, not from the local tag name or an older remote-tracking ref.

Capture a human-readable remote batch directly as corroboration when needed:

```bash
git ls-remote --tags origin \
  "refs/tags/<previous-release>" "refs/tags/<previous-release>^{}" \
  "refs/tags/<target-tag>" "refs/tags/<target-tag>^{}"
```

If the worktree is dirty, do not reuse it. Create a separate worktree for the rebuild.

Capture the isolated fetched refs using peeled commits:

```bash
for ref in refs/qdd/remote-tags/origin/<base-tag> refs/qdd/remote-tags/origin/<target-tag-1> refs/qdd/remote-tags/origin/<target-tag-2>; do
  echo "$ref object=$(git rev-parse "$ref") peeled=$(git rev-parse "$ref^{}")"
done
```

Before any target tag changes, record its remote object and peeled SHAs and use
the literal peeled SHA as its `source_ref`. Example:

```text
original v3.0.1 = object <old-tag-object> / peeled <old-peeled-sha>
source for v3.0.1 = <old-peeled-sha>
original v3.1.1 = object <old-tag-object> / peeled <old-peeled-sha>
source for v3.1.1 = <old-peeled-sha>
```

The helper-verified remote commit identity is sufficient to recreate the source tag. If the
original peeled SHA was not captured before a prior rewrite, stop rather than
infer it from the tag name.

---

## Step 2: Create rebuild branch from the base tag

```bash
git worktree add /tmp/<repo>-rebuild-tags <base-tag>
cd /tmp/<repo>-rebuild-tags
git switch -c <branch-name>
```

The branch must start exactly from the corrected base tag:

```bash
git rev-parse HEAD
git rev-parse "<base-tag>^{}"
```

Before overlaying files, record the old target tree and derive the allowed
functional delta. This prevents a rebuild from silently importing unrelated
current-main code:

```bash
git diff --name-status "<old-target>^{}" "<base-tag>^{}"
git diff --name-status "<old-target>^{}" "<candidate-functional-commit>" \
  -- ':!changelog.md' ':!CHANGELOG.md' ':!package.json' ':!package-lock.json' ':!yarn.lock' ':!pnpm-lock.yaml'
```

For a code-preservation rebuild, the second command must be empty unless every
changed path is explicitly allowlisted in the semantic manifest. Do not use
`origin/main` as the overlay source to make this comparison pass.

---

## Step 3: Identify protected hotfix files

Before applying old tag content, identify what the base hotfix changed so it is not overwritten by an old target tag.

If the previous base tag is obvious:

```bash
git diff --name-only <previous-base-tag>..<base-tag>
```

If it is not obvious, inspect the commits inside the base tag:

```bash
git log --oneline --decorate --first-parent --max-count=12 <base-tag>
git show --stat <base-tag>^{}
```

Build a small protected path list. These files must be reviewed if an old source ref also changes them.

Example:

```text
protected paths:
- src/.../registry-for-payment.dto.ts
- src/.../get-registry-for-payment.helper.ts
```

If protected files overlap with old source changes, preserve the base hotfix unless the user explicitly says the later tag must override it.

---

## Step 4: Rebuild each target tag in order

Use the strategy confirmed by the outcome gate:

- `one commit per tag` is the default for rebuilt existing tags. Stage the
  historical delta, explicitly allowlisted corrections that belong to that
  tag, and release metadata together.
- `two commits per tag` is allowed only when the user explicitly requests the
  split. Create the functional/delta commit first and the metadata-only release
  commit second.

### First target tag

Default to state overlay from the old source ref, because the old tag may have been based on a different release line:

```bash
git diff --name-only <base-tag> <source-ref-for-target-1> \
  -- ':!changelog.md' ':!CHANGELOG.md' ':!package.json' ':!package-lock.json' ':!yarn.lock' ':!pnpm-lock.yaml'
```

Apply only the intended files from the declared functional source ref:

```bash
git checkout <source-ref-for-target-1> -- <selected-feature-files>
```

Then re-apply or preserve protected hotfix files if needed.

Do not bulk-checkout `origin/main`, merge it, or resolve code conflicts by
keeping its current code before this target tag exists. That imports every
unreleased or unrelated change into the release. A later `merge --no-ff
origin/main` is the only permitted point to incorporate main wholesale, and it
must remain after the final tag.

In explicitly requested split mode, commit the functional delta now:

```bash
git commit -m "<gitmoji> <type>(<ticket>): aplicar delta historico <target-tag> sobre <base-tag>"
```

### Later target tags

Apply the net diff between the previous old source ref and the current old source ref. This avoids resetting files back to the wrong base:

```bash
git diff --name-only <previous-source-ref> <current-source-ref> \
  -- ':!changelog.md' ':!CHANGELOG.md' ':!package.json' ':!package-lock.json' ':!yarn.lock' ':!pnpm-lock.yaml'
git diff <previous-source-ref> <current-source-ref> -- <selected-feature-files> | git apply --index --3way
```

Review any protected path overlap before committing.

In explicitly requested split mode, commit the functional delta now:

```bash
git commit -m "<gitmoji> <type>(<ticket>): aplicar delta historico <target-tag> sobre <previous-target-tag>"
```

---

## Step 5: Bump and tag each target

After each feature/delta commit, update only the release metadata for that target:

- `changelog.md` or `CHANGELOG.md`
- `package.json` version, if present
- the required lockfile version metadata whenever that lockfile exists

In one-commit mode, stage the historical delta, allowlisted correction, and
release metadata together. In split mode, stage only the release metadata.

Commit exactly:

```bash
git add <selected-feature-files-if-single> <changelog-file> package.json <lockfile>
git commit -m "🏷️ <target-tag> with VC-123[ and VC-456]"
```

Keep the tag first and list every linked release ticket once, preserving
release-section order and joining multiple keys with ` and `. For example:
`🏷️ v2.24.0 with VC-1576 and VC-1618`. A confirmed no-ticket release may use
`🏷️ v2.24.0`. Do not add `chore: release`. In one-commit mode, the release
commit may contain the reconstructed historical delta and allowlisted
correction. In split mode, it remains metadata-only.

Create or recreate the annotated tag on the bump commit:

```bash
git tag -d <target-tag> 2>/dev/null || true
```

Then use `/sky-manage-release-tag` with `<target-tag>`, `HEAD`, and the annotated
message built from that tag's changelog section at the release commit. Pass the
selected commit strategy and, in one-commit mode, the semantic-manifest result
that classifies every functional path. Do not reuse a stale tag message blindly.

Validate immediately:

```bash
git rev-parse "<target-tag>^{}"
git merge-base --is-ancestor "<previous-tag>^{}" "<target-tag>^{}"
```

Do not continue to the next target until this passes.

---

## Step 6: Mandatory validation gate for every tag

For each rebuilt tag, validation is a blocking release gate, not evidence to
collect afterwards. Before creating the final annotated tag, run the required
repo validation on the release/bump commit that the tag will peel to; after tag
creation, prove that `"<target-tag>^{}"` is that same validated commit.

Use a clean, isolated checkout rooted at that commit. Do not validate a later
merge, `main`, a source tag, or a worktree inheriting parent configuration. A
different runtime, missing local dependency, unavailable container, or any
other inconclusive result is a failed gate until the required environment is
restored and the command passes.

Detect runtime from the repo:

```bash
cat .nvmrc 2>/dev/null || cat .node-version 2>/dev/null || node -e "try{console.log(require('./package.json').engines?.node || '')}catch(e){}"
```

Typical Node repos:

```bash
npm ci
npm run build
npm test
```

Use the command names declared by that repo. If `test:cov` is the CI command, use it. If there is no build/test script, state that explicitly.

Do not create the final tag, continue to a later target, merge `main`, request
publication approval, push a ref, or report the release as valid until every
required validation has a passing result. `npm ci` succeeding without a
successful `npm run build` is not a passed build gate. Record the runtime,
exact release commit, command, and result for each tag.

---

## Semantic validation gate before merge and publication

When the outcome gate produced a semantic manifest, validate it after every
target tag exists and before merging `main` or publishing any ref. Ancestry and
build success do not prove that the reconstructed tag contains the requested
ticket scope or excludes unrelated changes.

For each target, compare it with its immediate predecessor. This isolates the
delta introduced at that tag; use the resulting tag tree/content to validate a
replayed change, not ancestry to the original source commit.

```bash
git diff --name-status "<previous-tag>^{}" "<target-tag>^{}"
git diff --check "<previous-tag>^{}" "<target-tag>^{}"
git show "<target-tag>^{}:<changelog-file>"
```

For each manifest item, record the command and result:

- inclusion by path: show the path in the tag and inspect the expected delta or
  content signature;
- inclusion by changelog: verify the exact expected entry is in that tag's
  release section;
- exclusion by unique path: prove no delta for that path from the predecessor;
- exclusion by content or changelog: prove the forbidden signature or entry is
  absent from the target tag.

Do not use `git merge-base --is-ancestor <source-commit> <target-tag>` as the
semantic inclusion/exclusion proof. Rebuilt chains intentionally replay source
deltas, so original ticket commits may be absent while their intended content is
present. If any manifest check is missing, ambiguous, or fails, stop before the
merge and return to the outcome gate; do not publish intermediate tags.

---
