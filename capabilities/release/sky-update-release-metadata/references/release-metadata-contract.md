# Release metadata contract

This contract owns the exact changelog section, version-only package edit,
metadata-only release commit descriptor, and local result report.

## Changelog section

Insert one release section after the complete existing `Unreleased` section,
including any pending entries, and before all historical releases. Pending
entries stay under `Unreleased`; they never become part of the new version:

```markdown
## [Unreleased]

## [X.Y.Z] - YYYY-MM-DD
Type: PROD
### Added
- [VC-123](<jira-base-url>/browse/VC-123) <título del ticket en Jira>
```

Contract:

- When a tagged release or repository policy requires changelog history and no
  changelog exists, create `CHANGELOG.md` with `# Changelog`,
  `## [Unreleased]`, and the new release section in this order.
- For a release branch in a frontend repository that has no changelog and does
  not request a tag or require changelog history, a package-version-only update
  is valid. Do not create an empty or invented changelog merely for symmetry.
- Preserve the repository's existing changelog filename, heading style, and
  date format. Prefer `YYYY-MM-DD` only when the repository has no convention.
- Preserve `## [Unreleased]`; never move, delete, reorder, or rewrite a
  historical version section.
- Use the declared release type exactly: `Type: PROD` or `Type: HOTFIX`.
- Use only applicable category headings: `Added`, `Changed`, `Fixed`,
  `Removed`, `Deprecated`, or `Security`.
- Use one linked bullet per included ticket. Resolve `jira-base-url` from
  workspace configuration or ticket evidence; never hardcode a tenant.
- The bullet text is the ticket's current Jira summary, copied verbatim. Do
  not reword it, fix its spelling, or append a technical description.
- Never list the same ticket twice in one version section.
- If there is no ticket, describe the confirmed commit scope without
  manufacturing a ticket link.
- Keep one `## [X.Y.Z]` heading. Merge duplicate draft sections before handoff.

## Version files

- Change only the top-level version field in the package manifest.
- Update only the corresponding root/workspace version fields required by the
  repository's lockfile format.
- Do not reserialize or reorder unrelated JSON/YAML fields.
- A dependency or transitive lockfile change is not release metadata unless
  independently authorized and explained.

## Release commit

The required subject keeps the tag first and includes every confirmed ticket:

```text
🏷️ vX.Y.Z with VC-123
🏷️ vX.Y.Z with VC-123 and VC-456
```

Every linked ticket in the version section must appear once in the subject, and
every subject ticket must have a linked release bullet. Preserve release-section
order and join multiple keys with ` and `. For a confirmed no-ticket release,
use `🏷️ vX.Y.Z` without manufacturing a key. Do not add `chore: release`.
The release commit may modify only the changelog, package version, and required
lockfile version metadata. Functional code belongs in an earlier commit except
in the explicit one-commit mode owned by `sky-rebuild-tag-chain`.

This capability returns the descriptor; it does not stage or create the commit.

## Result report

Return exactly:

```text
Release metadata:
- Version: vX.Y.Z
- Type: PROD | HOTFIX
- Tickets: VC-123[, VC-456]
- Files: <changelog>, <package manifest>[, <lockfile>]

Release commit:
- Subject: 🏷️ vX.Y.Z[ with VC-123[ and VC-456]]
- Scope: metadata-only
- Status: DESCRIPTOR_READY | CREATED_BY_OWNER | BLOCKED

Validation pending:
- <none | exact validation or evidence still required>
```

`CREATED_BY_OWNER` is valid only when the separate commit-owning capability
created and verified the commit. Do not substitute a commit SHA for the fixed
fields.
