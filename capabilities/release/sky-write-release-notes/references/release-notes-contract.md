# Release notes contract

The artifact name is exactly `release_notes.md`. Use the user-supplied path; if
none is supplied, place it under an initiative slug in the current workspace.

## Document structure

Keep this order and these headings:

```markdown
# <Título de la épica o release>

<Párrafo introductorio de 2-3 oraciones: funcionalidad, propósito de negocio y tecnologías involucradas.>

## Tickets incluidos

- VC-XXX - <jira-ticket-url> - <Título del ticket>
- ...

## Repositorios afectados

- <repo-name> - <gitlab-repo-url> - <Tipo>: <rol en la funcionalidad>
- ...

## Merge Requests

Todos los MRs han sido mergeados a `main`.
```

When at least one MR remains open, replace that sentence with:

```markdown
⚠️ **Hay MRs pendientes de mergear** (ver tabla).
```

Then always include:

```markdown
| MR | Repositorio | Título | Autor | Fecha merge | Tickets |
|----|-------------|--------|-------|-------------|---------|
| !NNN - <mr-url> | <repo-name> | <título> | <autor> | YYYY-MM-DD | VC-XXX, VC-YYY |
| !NNN - <mr-url> | <repo-name> | <título> | <autor> | ⚠️ PENDIENTE | VC-XXX |

## Commits incluidos

### <repo-name>

| SHA | Fecha | Autor | Descripción |
|-----|-------|-------|-------------|
| abc12345 - <commit-url> | YYYY-MM-DD | <autor> | <mensaje original> |
```

Repeat the repository subsection in the same order used by `Repositorios
afectados`.

## Format rules

- Resolve Jira and GitLab URLs from current evidence or portable workspace
  configuration. Do not hardcode a tenant, group, repository path, or user path.
- Use the first eight characters for commit SHA labels.
- Extract `VC-\d+` ticket keys in the MR table from the current MR title; do not
  infer missing tickets.
- Use `YYYY-MM-DD` for MR and commit dates.
- Keep section headings and free text in neutral Spanish. Keep original ticket,
  MR, and commit titles/messages in their source language.
- Include both merged and open MRs. An open MR is always
  `⚠️ PENDIENTE`, never silently omitted.
- Keep `Confirmado`, `Inferencia`, and `Faltante` outside the contracted
  artifact unless unresolved evidence materially affects one of its rows. In
  that case omit the unsupported value and report the gap in the handoff.

## Refresh rules

When refreshing an existing file, update only changed ticket, repository, MR,
and commit sections. Preserve the introductory wording and verified unchanged
rows. Never convert an unverified MR into merged state from local Git history.

## Final handoff

Return exactly:

```text
Release notes:
- Path: <workspace-relative path>/release_notes.md
- Tickets: <count>
- Repositories: <count>
- MRs pending: <count>
- Evidence gaps: <none | exact gaps>

Next recommended capability: `sky-create-release-branch <path>/release_notes.md`
```

When pending MRs exist, list their exact URLs under `Evidence gaps` and do not
present branch construction as release-ready until their intended scope is
resolved.
