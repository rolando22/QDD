# Jira Release contract

## Canonical model

- Jira project: `VC`.
- Grouping surface: Jira Releases/project versions.
- Ticket association: `fixVersion`.
- Release name: `[VENTAS] <iniciativa>`.
- Discovery surface:
  `https://skyagile.atlassian.net/projects/VC?selectedItem=com.atlassian.jira.jira-projects-plugin%3Arelease-page`.
- Resolved URL:
  `https://skyagile.atlassian.net/projects/VC/versions/<version-id>/tab/release-report-all-issues`.

## Resolution states

- `green-ok`: the exact current ticket already has the selected Release in
  `fixVersion`, or an approved write was read back successfully.
- `yellow-suggestion`: a user-provided URL, parent epic, related ticket, or
  business-keyword search identifies a plausible Release, but the ticket does
  not confirm it.
- `red-pending`: no Release exists, several candidates remain, only a name was
  supplied, or a create/update decision remains.

Do not collapse several `fixVersion` values. An epic identifies context but is
not proof that every child belongs to the same Release.

## Exact record

Return exactly:

```markdown
Jira Release:
- ticket: <PROJECT-123>
- epic: <PROJECT-456 | no aplica>
- release_name: <[VENTAS] iniciativa | pendiente>
- release_id: <version id | pendiente>
- release_url: <resolved URL | pendiente>
- releases_page_url: https://skyagile.atlassian.net/projects/VC?selectedItem=com.atlassian.jira.jira-projects-plugin%3Arelease-page
- source: ticket-fix-version | release-url-user-provided | related-ticket | parent-epic-context | keyword-release-search | new-release-needed | user-provided
- severity: green-ok | yellow-suggestion | red-pending
- jira_write: not-needed | approved-added | pending-approval | unavailable
- related_work: not-needed | approved-added | pending-approval | unavailable
- promotable: yes | no
- related_evidence:
  - <ticket/evidence or ninguna>
```

## Exact final alert

For `green-ok`:

```markdown
JIRA RELEASE OK
- Ticket `<PROJECT-123>` is associated to Jira Release `<release-name>` (`<version-id>`).
```

For `yellow-suggestion`:

```markdown
SUGERENCIA JIRA RELEASE
- Candidate: `<release-name>` (`<version-id>`).
- Source: <release URL / parent epic / related ticket>.
- Action: with approval, associate `<PROJECT-123>` to this Release via `fixVersion`.
```

For `red-pending`:

```markdown
PENDIENTE JIRA RELEASE
- Resolver Jira Release: <candidate/candidates or nueva Release requerida>.
- Jira: add `fixVersion = <release>` to `<PROJECT-123>` with explicit approval.
- Commit/MR: preserve confirmed Jira Release metadata before final merge.
- Future release: Promotable: no until this metadata is resolved.
```

## Partial-release manifest

Use this exact minimum shape when Stage/Prod includes only declared commits:

```yaml
tagVersion: vX.Y.Z
baseTag: vA.B.C
baseTagSource: prod | stage-candidate | manual
baseTagStatus: already-in-prod | expected-before-this-release | manually-approved
targetEnv: stage | prod
jiraRelease:
  id: "<version-id>"
  name: "[VENTAS] <iniciativa>"
  url: "https://skyagile.atlassian.net/projects/VC/versions/<version-id>/tab/release-report-all-issues"
  releasesPageUrl: "https://skyagile.atlassian.net/projects/VC?selectedItem=com.atlassian.jira.jira-projects-plugin%3Arelease-page"
repos:
  - name: <repo-name>
    sourceRef: <remote/ref>
    includeCommits:
      - <sha>
checks:
  config: false
  rabbitmq: false
  db: false
```

The release branch must satisfy:

```text
baseTag..releaseBranch == declared functional commits + release metadata
```

For `stage-candidate`, identify the prerequisite candidate expected to reach
Prod first and the evidence/authority supporting that dependency. If it may be
rejected, rebuilt, or skipped, stop before branch/tag creation.

Before branch/tag creation, when the user did not already supply every exact
manifest value, preview and confirm:

```text
Release manifest draft:
- repo: <repo-name>
- jiraRelease: <[VENTAS] iniciativa>
- jiraReleaseId: <version-id>
- jiraReleaseUrl: <resolved URL>
- baseTag: <vX.Y.Z>
- baseTagSource: <prod | stage-candidate | manual>
- baseTagStatus: <already-in-prod | expected-before-this-release | manually-approved>
- version: <vX.Y.Z>
- includeCommits: <ordered SHAs>
- includedTickets: <ticket keys>
- excludedKnownTickets: <ticket keys | none>
- checks: config=<true|false>, rabbitmq=<true|false>, db=<true|false>

Confirmo este manifest antes de crear release branch/tag?
```

If the user already provided every value and current evidence leaves no
material ambiguity, continue without a redundant confirmation. An unknown
base, ticket set, commit dependency, operational flag, or Jira Release identity
blocks branch/tag creation.

## Commit trailer record

When an active release flow requires parseable commit metadata, use exactly:

```text
Jira-Release: <confirmed [VENTAS] release name>
Jira-Release-Id: <confirmed version id>
Jira-Release-Url: <confirmed resolved release URL>
Epic: <confirmed parent epic key>
Refs: <implementation tickets, comma-separated>
Deploy-Scope: <repositories/services, comma-separated>
Config-Change: true | false
RabbitMQ-Change: true | false
DB-Change: true | false
```

Every value must come from the exact Jira Release record and current code/config
evidence. `Refs` contains implementation tickets rather than the epic. A commit
that belongs to several Jira Releases must be split or remain non-promotable.

## Write boundary and report

Jira reads are allowed. Creating a Release or changing `fixVersion` requires
approval of the exact preview. Do not remove existing values while associating
a Release.

After mutation return:

```text
Jira Release mutation:
- Intent: audit | associate | create | manifest
- Project: VC
- Ticket: <key | no aplica>
- Release: <name> (<id | pending>)
- Previous fixVersion: <values | no aplica>
- Current fixVersion: <values | no aplica>
- State: DONE | PENDING_APPROVAL | BLOCKED_CONFIG | BLOCKED_STANDARD_DRIFT | FAILED
- Read-back: OK | unavailable | not applicable
```
