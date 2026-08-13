## Semantic source-drift gate

For every rebuilt target, compare its functional tree with the declared old
target/source before merging `main`. This is required even when build, tests,
ancestry, and the release changelog all pass.

```bash
git diff --name-status "<functional-source>^{}" "<target-tag>^{}" \
  -- ':!changelog.md' ':!CHANGELOG.md' ':!package.json' ':!package-lock.json' ':!yarn.lock' ':!pnpm-lock.yaml'
```

- If the manifest says code must remain equal, the output must be empty.
- Otherwise, every output path must be an explicit manifest inclusion; an
  unclassified path is a release blocker.
- Run a negative search for every named exclusion in the final tag, including
  source-code signatures and the changelog. Example:

```bash
git grep -n '<forbidden-signature>' "<target-tag>^{}" -- <relevant-paths>
git show "<target-tag>^{}:<changelog-file>" | rg '<forbidden-ticket-or-text>'
```

Both commands must return no matches for an exclusion. Record the zero-match
result; do not infer it from the excluded commit not being an ancestor.

## Step 7: Merge main after the last tag

Only after all target tags exist and pass validation:

```bash
git fetch origin main
git merge --no-ff origin/main -m "chore: merge main after rebuilt release tags"
```

This must be the only commit after the last tag. Its subject is deliberately generic: it must not mention a ticket, release version, feature, fix, or cleanup.

Resolve merge conflicts using the same principles as `sky-reconstruct-ticket-branch`:

- version/lockfile: keep `origin/main` unless the rebuilt chain adds a dependency not present in main.
- changelog: start from `origin/main`, then insert only the rebuilt version sections if missing.
- do not rewrite old changelog history.

The final MR may show no file changes. That is acceptable when its purpose is to preserve tag ancestry.

---

## Step 8: Run chain verification

Use the helper:

```bash
<skill-dir>/scripts/verify-tag-chain.sh --strict --single-commit <repo-path> <previous-release-tag> <hotfix-tag> <target-tag-1> <target-tag-2> ... HEAD
```

Use `--single-commit` for the default rebuilt-existing-tag strategy. Omit it
only when the user explicitly requested the split strategy.

It must prove:

- `base_tag` is ancestor of target tag 1.
- every target tag is ancestor of the next target tag.
- the last target tag is ancestor of `HEAD`.
- local refs are reported as object and peeled commits.
- every rebuilt tag is annotated, its release subject starts with `🏷️ <tag>` and has exact ticket parity with its annotated message, and it is exactly one first-parent commit after its predecessor in `--single-commit` mode or exactly two in explicitly requested split mode;
- split-mode tags point to metadata-only release commits; one-commit tags rely on the already-passed semantic source-drift gate for allowlisted functional paths;
- `HEAD` is a two-parent merge with the last tag as first parent and the exact generic merge subject.

The helper does not validate semantic scope. When a semantic manifest exists,
its per-tag inclusion/exclusion checks are a separate blocking gate and must be
complete before this chain result is considered publishable.

If any ancestor check fails, stop and rebuild before pushing.

---

## Step 9: Push with explicit approval

Before any push, show:

```text
Original refs recorded:
- vX.Y.Z -> object <old tag-object> / peeled <source commit>

Tags to force-push:
- vX.Y.Z -> <peeled commit>
- vY.Z.W -> <peeled commit>

Branch to push:
- <rebuilt-branch-name> -> origin/<matching-MR-source-branch>

Required MR behavior:
- merge without squash
- MR target can be `main`; the forbidden action is pushing directly to `main`
- create the MR immediately after remote-ref verification unless the outcome gate says `no MR`

Semantic scope:
- <target-tag>: inclusions/exclusions validated against its manifest

Mandatory validation gates:
- <target-tag>: <runtime> / <exact peeled release commit> / <required commands>: PASS
```

Ask for one explicit publication approval only after every mandatory validation
gate and semantic check passes. An unavailable, skipped, failed, or
non-conclusive build/test command blocks publication exactly like a failed
ancestry check. It must state that it covers tag/branch publication **and** MR
creation; it does not authorize merging the MR, squashing, Jira, or Confluence
writes.

Then:

```bash
git push origin <target-tag> --force
git push origin <branch-name> --force-with-lease
```

After remote refs verify, create or update the MR immediately with `/sky-create-mr`. Its source must be the rebuilt branch at the final merge commit; never switch the MR to a separate squash branch. Reuse the target, title, ticket context, and final-change summary already collected during the rebuild. Do not ask for a second MR confirmation or return a "MR pending" handoff when the publication approval covered it.

### MR pipeline checkpoints

If the user asks to validate incrementally before the final merge, validate the
MR pipeline, not the tag pipeline. Tag pipelines may fail `validate_tag_in_main`
until the branch is merged to `main`.

For each checkpoint:

1. Push rebuilt tags first.
2. Move the MR source branch to the checkpoint commit with
   `--force-with-lease` against the known remote SHA.
3. Wait for the MR pipeline with source `merge_request_event`.
4. Treat `build:merge` and `unit_test` as blocking. Lint can be secondary only
   if it is explicitly `allow_failure` or the user says it is non-blocking.
5. After the checkpoint passes, move the MR source branch to the next checkpoint
   or final `merge --no-ff` commit with another explicit lease.

After pushing, verify remote refs:

```bash
git ls-remote origin \
  refs/heads/<branch-name> \
  refs/tags/<target-tag-1> refs/tags/<target-tag-1>^{} \
  refs/tags/<target-tag-2> refs/tags/<target-tag-2>^{}
```

---

## Output format

Always close the assistant response with this compact report. This report is for
the user/handoff only; never paste it into a GitLab MR description.

```markdown
Base hotfix:
- <base-tag> -> <peeled commit>

Refs originales:
- <old target tag> -> object <old tag-object> / peeled <source commit>

Nueva cadena:
- <base-tag> -> <feature commit target 1> -> <bump/tag target 1> -> <feature commit target 2> -> <bump/tag target 2> -> <merge commit>

Refs remotas:
- <target-tag-1> -> object <hash> / peeled <commit>
- <target-tag-2> -> object <hash> / peeled <commit>

Validacion:
- ancestry checks: OK
- semantic scope: <per-tag inclusion/exclusion results, or not applicable>
- mandatory validation gates: <tag / runtime / peeled commit / commands: PASS>

MR:
- <url>
- Importante: merge sin squash
```

When the outcome gate does not explicitly say `no MR`, create or update the MR
with the `/sky-create-mr` description contract. The MR body
must summarize only the final applied changes from the commits. Do not include
this output's validation, refs, hashes, source snapshots, local paths,
branch/tag mechanics, or pipeline checkpoints in the MR body.

If anything is uncertain, say exactly which ref/path needs human confirmation before continuing.
