# Implementation document contract

One document per Jira epic, or per standalone ticket that has no epic parent
(e.g. an isolated bug or task). The title, local filename, and Confluence page
title are all exactly `<ROOT-KEY> <título de la épica o del ticket>`.

## Document structure

Keep this order and these headings:

```markdown
# <ROOT-KEY> <título de la épica o del ticket>

<Párrafo introductorio de 2-4 oraciones: qué hace el módulo/funcionalidad,
propósito de negocio, y cómo evolucionó a través de los tickets incluidos.>

**Épica:** [<EPIC-KEY>](<jira-browse-base><EPIC-KEY>)
**Última actualización:** YYYY-MM-DD

---

## Estado

| Ticket | Tipo | Título | Estado |
| --- | --- | --- | --- |
| [<KEY>](<jira-browse-base><KEY>) | <Tipo> | <título> | <estado actual> |

## Repositorios involucrados

| Repositorio | Tipo | Rol en esta implementación |
| --- | --- | --- |
| `<repo-name>` | <Backend / Microfrontend / ...> | <rol confirmado> |

## Qué se implementó

### <KEY> — <título del ticket>

**<Rol del repositorio>** (`<repo-name>`)

* [!<NN>](<mr-url>) <título del MR> — mergeado YYYY-MM-DD

    * <rationale evidence-backed: qué cambió y por qué>

* [!<NN>](<mr-url>) <título del MR> — ⚠️ PENDIENTE

## Merge Requests

| MR | Repositorio | Título | Autor | Estado |
| --- | --- | --- | --- | --- |
| [!<NN>](<mr-url>) | <repo-name> | <título> | <autor> | Mergeado YYYY-MM-DD |
| [!<NN>](<mr-url>) | <repo-name> | <título> | <autor> | ⚠️ PENDIENTE |

## Tickets sin MR detectado

* [<KEY>](<jira-browse-base><KEY>) — <título> (estado: <estado> — <nota>)
```

For a standalone ticket (no epic parent), replace the `**Épica:**` label with
`**Ticket:**` pointing at that same ticket, and the `Estado` table has exactly
one row — the ticket itself. Everything else in the structure is unchanged:
`Qué se implementó` still uses a `### <KEY> — <título>` subsection, and
`Tickets sin MR detectado` still applies if that single ticket has no matched
MR.

`Estado`, `Repositorios involucrados`, and `Qué se implementó` are required
whenever at least one ticket resolves. Omit `Merge Requests` only when no MR
was found for the entire epic or ticket. Omit `Tickets sin MR detectado` when
every current ticket has at least one matched MR.

Repeat the `### <KEY> — <título>` subsection once per ticket that has at least
one matched MR, in the same order as `Estado`. Group each ticket's MRs by
repository role (`**Backend**`, `**Frontend**`, `**Microfrontend**`, etc.)
using the role recorded in `Repositorios involucrados`; use one subsection per
role that has MRs for that ticket.

## Retirement notes

When a previously documented ticket no longer resolves in Jira, remove its row
from `Estado` and its subsection from `Qué se implementó`, and add directly
below the `Estado` table:

```markdown
> <KEY> (<último título conocido>) ya no existe en Jira — se retira de este documento.
```

Keep the note only for the refresh where the retirement is first detected;
carrying it forward on every later refresh is not required once the user has
seen it. Never remove a ticket's already-documented MRs from the `Merge
Requests` table — that table reflects GitLab history, independent of current
Jira membership.

## Format rules

- Resolve Jira and GitLab URLs from current evidence or the shared delivery
  standard's Jira browse base. Do not hardcode a tenant, group, repository
  path, or personal path.
- Use `YYYY-MM-DD` for every date.
- Keep section headings and connective text in neutral Spanish. Keep original
  ticket, MR, and commit titles in their source language.
- Include both merged and open MRs. An open MR is always `⚠️ PENDIENTE`, never
  silently omitted or presented as merged.
- Exclude a release/version-bump/changelog MR whose diff is only release
  metadata (`CHANGELOG.md`, version files, lockfiles) even when its title or
  description lists the ticket key alongside others — it did not implement
  the ticket. Confirm from the diff/file list, not the title alone.
- A rationale bullet is optional per MR; include it only when grounded in the
  MR description, linked ticket, or commit messages. Never fabricate a reason.
- This document tracks tickets and MRs, not individual commits. Commit-level
  provenance belongs to `sky-write-release-notes`, not here.

## Refresh rules

When refreshing an existing document, update only the sections affected by new
evidence: `Última actualización`, new or changed `Estado` rows, new
repositories, new ticket subsections, new MR rows, and retirement notes.
Preserve previously written rationale bullets, introductory wording, and
unchanged rows verbatim. Never convert a `⚠️ PENDIENTE` MR into merged without
current evidence.

## Final handoff

Return exactly:

```text
Implementation document:
- Path: <workspace-relative path>
- Epic | Ticket: <ROOT-KEY> — <título>
- Tickets: <count> (<count retired>)
- Repositories: <count>
- MRs: <count> (<count pending>)
- Tickets without MR: <count>
- Publication: NOT_REQUESTED | PENDING_APPROVAL

Next recommended capability: `sky-publish-confluence-document` | <none>
```

Recommend publication only when the user requested Confluence publication or
the final content/destination still needs explicit approval.
