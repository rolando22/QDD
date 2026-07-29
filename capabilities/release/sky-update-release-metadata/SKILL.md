---
name: sky-update-release-metadata
description: 'Update local Sky release metadata including changelog, version field, and the required lockfile. Use when the version and ticket scope are already resolved. Do not use to select a release branch, commit, push, tag, open an MR, or weaken validation thresholds.'
---

# Update Release Metadata

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own release-file content and the release-commit descriptor. `sky-commit-changes`
owns staging and commit creation; `sky-manage-release-tag` owns the tag object
and message.

## Procedure

1. Require exact version, release type, ticket scope, and repository root.
2. Detect the repository changelog name/format and package manager.
3. For npm repositories, use the bundled resolver to preview narrow edits:

   ```bash
   python3 scripts/update_release_metadata.py \
     --repo <repo-root> \
     --version <X.Y.Z> \
     --changelog-entry-file <prepared-section.md>
   ```

   Review its `PLANNED` file list, then rerun with `--write` only when those
   exact files are authorized. The resolver replaces only the top-level
   `package.json` version and the matching root/workspace versions in
   `package-lock.json`; it does not reserialize either document. Writing
   requires a clean Git worktree and rejects symlinked targets or paths that
   resolve outside the repository.
4. Add one version section without rewriting historical sections. Preserve the
   repository date format and linked ticket convention.
5. Change only the package version field. Do not reserialize unrelated fields.
6. Regenerate only the relevant lockfile when the version/package manager
   requires it; treat lock drift as a blocker.
7. Review the diff and return:
   - changed files;
   - version and ticket set;
   - required release commit subject/body;
   - validations still required.

Never lower coverage, lint, type, or CI thresholds to make a release pass.
Do not create a commit or remote ref.
