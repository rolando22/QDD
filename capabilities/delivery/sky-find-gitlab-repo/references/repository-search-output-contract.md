# Repository Search Output Contract

Return repository discovery in neutral Spanish. Preserve project names, GitLab
paths, and URLs exactly. Select the requested human mode; use `table` when the
user asks for details or local checkout state, otherwise use `list`.

## List Mode

```markdown
## Confirmado

- `<group/subgroup/repository>`

## Candidatos

- `<group/subgroup/repository>` — <why it may match>

## Faltante

- <access or evidence gap | `Nada para esta búsqueda`>
```

Use one full namespace path per line. Do not return only the basename when two
projects could share it.

## Table Mode

```markdown
## Confirmado

| Repositorio | Ruta GitLab | Checkout local | Evidencia |
| --- | --- | --- | --- |
| `<name>` | `<group/subgroup/name>` | `<workspace-relative-path>` \| No encontrado | <exact remote/name/code match> |

## Candidatos

| Repositorio | Ruta GitLab | Motivo | Qué falta confirmar |
| --- | --- | --- | --- |
| `<name>` | `<group/subgroup/name>` | <fuzzy description/name/code match> | <required evidence> |

## Faltante

- <access or search limitation | `Nada para esta búsqueda`>
```

Local checkout paths are workspace-relative. Never emit a personal absolute
path.

## Web URL Mode

Use only when the user asks for a browser/web link:

```markdown
## Confirmado

- `<group/subgroup/repository>` — <https://gitlab.example/group/subgroup/repository>

## Candidatos

- `<group/subgroup/repository>` — <https://gitlab.example/group/subgroup/repository> — <why it may match>

## Faltante

- <gap | `Nada para esta búsqueda`>
```

## Open Mode

Use only when the user explicitly asks to open a repository. Resolve the same
confirmed GitLab web URL as Web URL Mode. Open it only when exactly one project
is confirmed. When several candidates remain, return their exact namespace
paths and ask for a selection; do not open the first fuzzy result.

## Clone URL Mode

Use only when the user asks for a clone URL:

```markdown
## Confirmado

- `<group/subgroup/repository>` — `<git@gitlab.example:group/subgroup/repository.git>`

## Candidatos

- `<group/subgroup/repository>` — `<git@gitlab.example:group/subgroup/repository.git>` — <why it may match>

## Faltante

- <gap | `Nada para esta búsqueda`>
```

Prefer the configured remote's actual clone scheme when it is known. Do not
fabricate a host, group, numeric project id, owner, or URL from the repository
name. If the exact URL is not available, keep it under `Faltante`.

## Classification

- `Confirmado`: exact project path, exact configured remote, or direct GitLab
  project response for that namespace.
- `Candidatos`: fuzzy name/description/topic/code evidence that has not proven
  the exact project.
- A local directory with a similar name is not confirmed until its remote or
  repository identity matches.
