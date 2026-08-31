# Release tag contract

This format is independent from an MR. It is returned only to the user or a
release handoff and must never be pasted into an MR description.

## Annotated message

Build the message from the exact release section at the peeled release commit:

```text
[X.Y.Z] - YYYY-MM-DD

Type: PROD
Fixed
- [VC-123](<jira-ticket-url>) Descripción del cambio
```

Contract:

- The subject is exactly `[X.Y.Z] - <release-date>` with no leading `v`.
- Include one blank line after the subject.
- Preserve `Type: PROD` or `Type: HOTFIX`.
- Convert changelog headings such as `### Added` to `Added`; preserve the
  category order.
- Preserve the linked ticket bullets verbatim.
- Do not add rebuild notes, validation lines, auxiliary refs, MR data, unlinked
  ticket text, or prose absent from the changelog section.
- The tag is annotated and peels to the exact release commit, not a later merge
  commit. Normal releases use a metadata-only commit; an explicitly verified
  `sky-rebuild-tag-chain` one-commit rebuild may include allowlisted functional
  paths.

The release commit subject matches one of these forms:

```text
🏷️ vX.Y.Z with VC-123
🏷️ vX.Y.Z with VC-123 and VC-456
```

For a normal release it changes only changelog/version/lockfile metadata and
functional code belongs in the immediately preceding commit. In a verified
one-commit tag-chain rebuild it may also contain only the functional paths
classified by the parent semantic manifest. Require exact ticket parity between
the commit subject and linked bullets in the version section/tag message. A
confirmed no-ticket release uses `🏷️ vX.Y.Z`. Reject duplicate version sections,
ticket mismatch, or unclassified scope before tag creation.

## Previous ref snapshot

Before replacing or renaming a published tag, record its prior remote object and
peeled SHAs with `scripts/snapshot_remote_tag.py`. The helper's fresh,
double-read-verified remote peeled SHA records the published baseline. The
reconstruction source is the literal `source_ref` selected from explicit user
intent; it may be remote or a full local ref/SHA. Do not create an auxiliary tag
for the remote snapshot.

## Final report

Return exactly:

```markdown
Tag:
- vX.Y.Z -> object <tag-object> / peeled <release-commit>

Message:
- subject: [X.Y.Z] - YYYY-MM-DD
- source: <changelog-file> at <release-commit>

Previous ref:
- vX.Y.Z -> object <old tag-object> / peeled <old release-commit> (if applicable)

Validation:
- annotated object: OK
- peeled commit: OK
- subject/body: OK
- remote refs: OK / pending / not requested
```

Omit the `Previous ref` heading when no replacement or rename occurred. `remote
refs: OK` requires a fresh remote object and peeled-ref read-back.
