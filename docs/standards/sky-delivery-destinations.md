# Sky delivery destinations

This reference contains stable team destinations required by release and deploy
workflows. These values are organizational configuration, not personal
preferences. Before every external write, read current Atlassian metadata and
verify that the configured project, parent, space, page, issue type, and field
still exist. If current metadata contradicts this standard, return
`BLOCKED_STANDARD_DRIFT` with both values; never silently choose another
destination.

## Jira deploy Steps

- Site: `skyagile.atlassian.net`.
- Project: `QA` — `Despliegue de Pasos`.
- Default parent: `QA-728` — `Ventas & Cross`.
- Parent rule: use `QA-728` unless the user explicitly names another valid
  parent for the exact Step.
- Supported issue types:
  - `Paso regular`: normal feature or story deploy.
  - `Paso Urgente`: urgent deploy that is not a production hotfix.
  - `Paso Hotfix`: production error/bug fix.
- `Paso regular` must be created directly in `Backlog`. Never transition or
  update it afterward to repair a wrong initial status.
- Required field: `customfield_11013` — `Criticidad`.

| Criticidad | Option ID | Default use |
| --- | --- | --- |
| Crítica | `10907` | Only when explicitly supported by the deploy impact |
| Alta | `10908` | `Paso Hotfix`; also valid for an explicitly confirmed urgent Step |
| Media | `10909` | `Paso regular` |
| Baja | `10910` | Only when explicitly supported by the deploy impact |

For `Paso Urgente`, require the user/request or current Jira metadata to
resolve `Criticidad`; do not guess between `Alta` and another value.

The Step owner/assignee has no library default. Resolve it from the unique
current Atlassian MCP account identity. If no unique account is exposed, ask
the user on first use and persist only the confirmed account ID in
workspace-local preferences.

## Confluence deploy documentation

- Site/cloud: `skyagile.atlassian.net`.
- Space: `SKY Digital`.
- Space key: `SD`.
- Space ID: `33293`.
- Parent page: `Deploy`.
- Parent page ID: `3565158405`.

A standard Sky deploy document is created below that parent. An explicit user
destination overrides this standard only when the preview names the new site,
space, and parent and the user approves that exact destination.

## Confluence implementation documentation

- Site/cloud: `skyagile.atlassian.net`.
- Space: `SKY Digital`.
- Space key: `SD`.
- Space ID: `33293`.
- Parent page: `Implementaciones Técnicas`.
- Parent page ID: `4011524105`.

One page per Jira epic — or per standalone ticket with no epic parent — lives
directly below that parent, titled exactly `<ROOT-KEY> <título>` and
generated/refreshed with `sky-implementation-doc`. Before creating a page,
search this parent's children for an existing page whose title starts with
the root key and update it in place; never create a second page for the same
epic or ticket. An explicit user destination overrides this standard only
when the preview names the new site, space, and parent and the user approves
that exact destination.

## Jira Releases

- Project: `VC`.
- Releases page:
  `https://skyagile.atlassian.net/projects/VC?selectedItem=com.atlassian.jira.jira-projects-plugin%3Arelease-page`.
- Canonical association field: `fixVersion`.
- Release naming convention: `[VENTAS] <iniciativa>`.
- Resolved Release URL:
  `https://skyagile.atlassian.net/projects/VC/versions/<version-id>/tab/release-report-all-issues`.

## Jira links

- Browse base: `https://skyagile.atlassian.net/browse/`.

Use the exact ticket key in generated links. These configured URLs never imply
that an external write is authorized.
