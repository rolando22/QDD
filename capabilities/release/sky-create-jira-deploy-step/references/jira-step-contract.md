# Jira deploy Step contract

This is the compact standard for a Sky release. The Jira issue description
contains exactly one `Historias:` list followed by exactly one
repository/tag/changelog/story table, and nothing else.

## Resolution before draft

Load and then verify the shared standard from
`docs/standards/sky-delivery-destinations.md`:

- site `skyagile.atlassian.net`;
- project `QA` — `Despliegue de Pasos`;
- default parent `QA-728` — `Ventas & Cross`, unless the user explicitly names
  another valid parent for the exact Step;
- issue type `Paso regular`, `Paso Urgente`, or `Paso Hotfix` according to the
  deploy classification;
- required field `customfield_11013` (`Criticidad`) and its configured option;
- initial status `Backlog` for `Paso regular`.

Verify every configured value through current Atlassian MCP metadata before
drafting a write. A mismatch is `BLOCKED_STANDARD_DRIFT`, not permission to
select another project, parent, type, field, or option silently.

The Atlassian MCP account identity is the first owner source. If no unique
account is exposed, ask the user once and, after confirmation, persist only the
account mapping as `jira_step_owner_account_id` in
`<workspace>/.sky-ai/preferences.md` or an equivalent local workspace
preference. Never persist an owner name or account ID in QDD Sky. A missing or
ambiguous owner or live metadata value is `BLOCKED_CONFIG`.

Select `Criticidad` deterministically:

- `Paso regular`: `Media` (`10909`).
- `Paso Hotfix`: `Alta` (`10908`).
- `Paso Urgente`: use the explicitly confirmed value; do not guess.
- `Crítica` (`10907`) or `Baja` (`10910`): only with evidence in the exact
  request/draft.

Build `relatedTicketKeys` before rendering the draft:

- include ticket keys explicitly named by the user;
- include tickets confirmed by the release tag/changelog or release manifest;
- deduplicate keys;
- exclude the configured QA parent, the Step itself, tickets merely inherited
  from an older tag, and keys inferred only from unrelated ancestry, branch
  names, or nearby Jira work.

An unconfirmed key is missing evidence, not Related Work scope.

`relatedTicketKeys` is also the description scope: the `Historias:` list and
the union of every table row's `Historias` cell contain exactly these keys.
Sort keys in ascending order by project key and then by numeric issue number
(`VC-1821`, `VC-1916`, `VC-1945`, `VC-2024`), never lexicographically.
Read each key's current Jira summary for the `Historias:` list.

## Summary contract

- Format: `[<VERTICAL>] <título>`.
- With one story/bug, `<título>` is that ticket's own description.
- With several stories/bugs, `<título>` is one Spanish title that covers every
  key in `relatedTicketKeys`, naming each functional change briefly in the
  same ascending order, for example
  `[V&C] Correcciones de pagos: <cambio 1>, <cambio 2> y <cambio 3>`.
- Never title a multi-ticket Step with only one of its tickets or with a
  generic label such as `Varios fixes`.

## Exact draft

Render exactly:

```markdown
📋 BORRADOR DEL STEP DE JIRA

Destino:
- Proyecto: <project key and name>
- Parent: <parent key and summary>
- Issue type: Paso regular | Paso Urgente | Paso Hotfix
- Owner: <resolved Jira display name and account identity>
- Estado inicial: Backlog | <current configured initial state>
- Campos requeridos: Criticidad = <Crítica | Alta | Media | Baja> (<option id>)

Summary: [<VERTICAL>] <título que engloba todas las historias/bugs>

Related work (Relates): <VC-123, VC-456 | none>

Description:
Historias:
- [<KEY-1>](https://skyagile.atlassian.net/browse/<KEY-1>) — <Jira summary>
- [<KEY-2>](https://skyagile.atlassian.net/browse/<KEY-2>) — <Jira summary>

| Repo | Tag | Changelog | Historias |
| --- | --- | --- | --- |
| [<repo-name>](<gitlab-repository-url>) | [vX.Y.Z](<gitlab-direct-tag-url>) 🟢 | [link](<gitlab-changelog-at-tag-url>) | [<KEY-1>](https://skyagile.atlassian.net/browse/<KEY-1>), [<KEY-2>](https://skyagile.atlassian.net/browse/<KEY-2>) |

---
¿Creo este Step exacto en Jira?
```

The `Destino`, `Summary`, `Related work`, separator, and approval question are
outside the Jira description. Send only the `Historias:` list and the table as
the Jira description.

## Historias list contract

- Start the description with the literal line `Historias:`.
- Add one bullet per key in `relatedTicketKeys`, in ascending order:
  `- [<KEY>](https://skyagile.atlassian.net/browse/<KEY>) — <Jira summary>`.
- Include stories and bugs alike; do not split them into separate lists.
- Do not list the Step itself, the QA parent, or superseded/consolidated
  Steps.

## Table contract

- Use exactly one table with columns `Repo`, `Tag`, `Changelog`, and
  `Historias`, in that order, after the `Historias:` list.
- `Repo`: link the repository name (for example
  `app-retail-payment-process`) to the GitLab repository root.
- `Tag`: link the tag name (for example `v2.1.1`) to the direct tag page:
  `<gitlab-repository-url>/-/tags/vX.Y.Z`. The status icon follows the link,
  outside the link label.
- `Changelog`: link the literal label `link` to the changelog file at that tag:
  `<gitlab-repository-url>/-/blob/vX.Y.Z/<changelog-path>?ref_type=tags`.
  Resolve `<changelog-path>` from the tag's tree (for example `changelog.md`
  or `CHANGELOG.md`); never guess its case or location.
- `Historias`: comma-separated links
  `[<KEY>](https://skyagile.atlassian.net/browse/<KEY>)` for exactly the
  stories/bugs confirmed for that repository in that tag (changelog or release
  manifest), in ascending order. A key may appear in several rows when it
  changes several repositories.
- Every key in a `Historias` cell must appear in the `Historias:` list, and
  every listed key must appear in at least one row.
- A row whose release tag does not exist yet keeps empty `Tag` and `Changelog`
  cells, without an icon, and still lists its confirmed `Historias`. Count it
  as pending; fill both cells only through an approved refresh after the tag
  is verified.
- When a verified tag has no changelog file, leave `Changelog` empty and
  report it as `Faltante`; never link another tag's changelog.
- A new row with a tag is `🟢` only after current remote evidence proves the
  tag is the release tag ready for the requested promotion.
- Never create a new row as `🟡`.
- Change an existing `🟢` row to
  `🟡 → <motivo/estado breve>` only when later work makes that tag stale and
  the exact update was approved. Return it to `🟢` only after current evidence
  proves the replacement is ready.
- Do not include MRs, test cases, QA results/evidence, validations,
  dependencies, deploy order, rollback, notes, badges, Confluence links, or
  explanatory sections.

## Authorization and Backlog invariant

Approval is valid only for the exact rendered project, parent, issue type,
owner, required fields, summary, description, Related Work keys, and
create/update intent. The same approval covers creation of the listed
idempotent `Relates` links after the Step exists; it covers no other Jira
mutation.

Before creating a `Paso regular`, prove through create metadata or a read-only
equivalent that it starts in `Backlog`. If that cannot be guaranteed, return
`BLOCKED_CONFIG`.

After create, read the issue. If a `Paso regular` status is not exactly
`Backlog`, return `BLOCKED_STATUS`; report the actual status and do not
transition, update, or otherwise correct it. For `Paso Urgente` and `Paso
Hotfix`, report the configured/read-back initial status without transitioning.

## Related Work contract

After Step creation/read-back, process every non-empty `relatedTicketKeys` set:

1. Call `getIssueLinkTypes` and select the symmetric type named `Relates`, with
   inward and outward descriptions both equal to `relates to`. Do not
   substitute `Blocks`, `Parent-Child`, remote links, description text, or
   comments.
2. Read the Step with `getJiraIssue(fields=["issuelinks", "status"])`. Skip
   keys already linked through `Relates` so retries remain idempotent.
3. For each missing key, call `createIssueLink` with the Step as
   `outwardIssue`, the ticket as `inwardIssue`, and `type = "Relates"`.
4. Read `issuelinks` again and verify that every confirmed key is present
   through the selected link type.

Related Work is separate from the Step status invariant. Attempt the links
after the first status read even when a status mismatch must be reported,
unless Step creation itself failed. A link failure does not authorize deleting
or recreating the Step, changing its status, or fabricating equivalent text.

Report `COMPLETE` only after final read-back proves every requested link.
Report `PARTIAL` when only some keys are verified, `BLOCKED` when none can be
verified because of connector/auth/permission/link-type failure, and
`NOT_REQUESTED` for an empty key set. Always list exact linked and missing keys.

## Final report

Return exactly:

```text
Jira Step:
- Key: <key | not created>
- URL: <url | not created>
- Type: Paso regular | Paso Urgente | Paso Hotfix
- Parent: <key>
- Owner: <resolved Jira identity>
- Status: Backlog | <configured/read-back status> | not created

Description:
- Historias: <count>
- Rows: <count>
- Green: <count>
- Yellow: <count>
- Pending tag: <count>
- Contract: OK | BLOCKED

Related work:
- Requested: <VC-123, VC-456 | none>
- Linked: <VC-123, VC-456 | none>
- Missing: <VC-123, VC-456 | none>
- State: COMPLETE | PARTIAL | BLOCKED | NOT_REQUESTED

Mutation:
- Intent: create | update | draft only
- State: DONE | PENDING_APPROVAL | BLOCKED_CONFIG | BLOCKED_STANDARD_DRIFT | BLOCKED_STATUS | FAILED
- Read-back: OK | unavailable | not applicable
```

`DONE` requires exact live Step read-back; for `Paso regular`, it also requires
`Backlog`. Related Work has its own state and cannot hide a Step status failure.
A successful create response without compliant read-back remains blocked.
