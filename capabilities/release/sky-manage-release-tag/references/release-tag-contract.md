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
- Do not add rebuild notes, validation lines, backup refs, MR data, unlinked
  ticket text, or prose absent from the changelog section.
- The tag is annotated and peels to the exact metadata-only release commit, not
  a later merge commit.

The release commit subject is exactly one of:

```text
🔖 chore: release vX.Y.Z with VC-123
🔖 chore: release vX.Y.Z with VC-123 and VC-456
```

It changes only the repository's changelog/version/lockfile release metadata.
Functional code belongs in the immediately preceding commit. Every ticket in
the subject appears as a linked bullet in the version section, and every linked
ticket in that section appears in the subject. Reject duplicate version
sections or a ticket-scope mismatch before tag creation.

## Replacement backup

Before replacing or renaming a published tag, preserve the prior peeled commit
under:

```text
backup/vX.Y.Z-before-<reason>-YYYYMMDD
```

The exact backup name may follow a repository-native convention when supplied
by the user, but object and peeled refs must be recorded before mutation and
re-read after publication.

## Final report

Return exactly:

```markdown
Tag:
- vX.Y.Z -> object <tag-object> / peeled <release-commit>

Message:
- subject: [X.Y.Z] - YYYY-MM-DD
- source: <changelog-file> at <release-commit>

Backup:
- backup/... -> <old peeled commit> (if applicable)

Validation:
- annotated object: OK
- peeled commit: OK
- subject/body: OK
- remote refs: OK / pending / not requested
```

Omit the `Backup` heading when no replacement or rename occurred. `remote refs:
OK` requires a fresh remote object and peeled-ref read-back.
