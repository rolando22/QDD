# Jira deploy Step contract

This is the compact standard for a Sky release. The Jira issue description
contains exactly one repository/tag table and nothing else.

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

Summary: [<VERTICAL>] <descripción del ticket>

Related work (Relates): <VC-123, VC-456 | none>

Description:
| Repo | Tag para ticket <VC-XXX or initiative> |
| --- | --- |
| [<repo-name>](<gitlab-repository-url>) | [vX.Y.Z](<gitlab-direct-tag-url>) 🟢 |

---
¿Creo este Step exacto en Jira?
```

The `Destino`, `Summary`, `Related work`, separator, and approval question are
outside the Jira description. Send only the table as the Jira description.

## Table contract

- Use exactly one table with columns `Repo` and
  `Tag para ticket <KEY or initiative>`.
- Link the repository label to the GitLab repository root.
- Link the version label to the direct tag page:
  `<gitlab-repository-url>/-/tags/vX.Y.Z`.
- A new row is `🟢` only after current remote evidence proves the tag is the
  release tag ready for the requested promotion.
- Never create a new row as `🟡`.
- Change an existing `🟢` row to
  `🟡 → <motivo/estado breve>` only when later work makes that tag stale and
  the exact update was approved. Return it to `🟢` only after current evidence
  proves the replacement is ready.
- Do not include HUs, changelog, MRs, test cases, QA results/evidence,
  validations, dependencies, deploy order, rollback, notes, badges,
  Confluence links, or explanatory sections.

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
- Rows: <count>
- Green: <count>
- Yellow: <count>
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
