# Release branch summary contract

Return this table after branch construction:

```markdown
| Repository | Branch | Tag | Main merged | Status |
|-------------|--------|-----|-------------|--------|
| <repo-name> | release/vX.Y.Z | pending | — | ✅ branch ready |
```

Allowed cells:

- `Branch`: the exact local release branch.
- `Tag`: `pending`, `vX.Y.Z` only when current read-only evidence proves an
  already-existing exact tag, or `—` when tags are outside the declared plan.
- `Main merged`: `—` unless a pre-existing merge was verified read-only. This
  capability never performs the merge.
- `Status`:
  - `✅ branch ready` only when base, ordered inclusions, exclusions, and diff
    all pass;
  - `⏳ blocked: <reason>` when construction or proof is incomplete;
  - `⏭️ branch already existed` only after proving its exact content matches
    the manifest.

After the table, include exactly:

```text
Base: <ref> -> <sha>
Commits incluidos: <ordered shas>
Exclusiones verificadas: <items | ninguna declarada>
Diff: <base>..<branch>

Next recommended capability: `sky-update-release-metadata`
```

Do not recommend or imply a tag, push, or MR as completed work. The table may
contain more than one row only when a caller aggregates independent capability
results without changing its columns.
