# Commit Message Contract

Use this exact structure:

```text
<gitmoji> <type>(<scope>): <descripción en español>

<optional body explaining why the change is needed>

Jira-Release: <confirmed release name>
Jira-Release-Id: <confirmed release id>
Jira-Release-Url: <confirmed resolved release URL>
Epic: <confirmed parent epic key>
Refs: <implementation ticket keys, comma-separated>
Deploy-Scope: <repository/service scope, comma-separated>
Config-Change: true | false
RabbitMQ-Change: true | false
DB-Change: true | false
```

## Subject

- Use concrete Spanish wording, imperative mood, and at most 72 characters.
- Use a repository/domain scope in kebab-case. The `(<scope>)` segment is
  required by this contract.
- Use exactly one matching type and gitmoji:

| Type | Gitmoji | Use |
| --- | --- | --- |
| `feat` | ✨ | New functionality |
| `fix` | 🐛 | Bug fix |
| `refactor` | ♻️ | Refactoring without behavior change |
| `test` | ✅ | Add or modify tests |
| `chore` | 🔧 | Configuration, dependencies, or build |
| `release` | 🏷️ | Version or release metadata; the release owner may require `🏷️ vX.Y.Z with VC-123[ and VC-456]` without type/scope |
| `docs` | 📝 | Documentation only |
| `perf` | ⚡ | Performance improvement |
| `style` | 🎨 | Formatting without logic change |
| `merge` | 🔀 | Merge commit |

Do not invent another emoji for these types.

## Body

- Omit the body for a truly self-explanatory small change.
- Otherwise explain why the change is needed, the business or technical
  constraint it protects, and any non-obvious compatibility decision.
- Do not repeat a file-by-file diff, validation log, local path, or agent
  process.

## Trailers

- Include the Jira Release block only when its name, ID, and resolved URL are
  confirmed and required by the active release flow.
- `Epic` is the confirmed parent initiative. `Refs` contains implementation
  tickets, never the epic.
- `Deploy-Scope` names the real affected repositories/services. The three
  operational flags use lowercase `true`/`false` and must agree with code and
  configuration evidence.
- Preserve the exact names and order shown above. Git trailer syntax is one
  token, colon, one space, then the value.
- Omit the complete block when release metadata is absent or irrelevant. Do
  not emit placeholders such as `TBD` and never invent values.
- If the change belongs to more than one Jira Release, split the commit/MR or
  leave the release metadata pending; one commit must not silently represent
  several deployable groups.
- Never add AI attribution or `Co-Authored-By`.

## Verification Report

Report in Spanish:

```markdown
Commit creado: `<sha>`

Mensaje:
`<gitmoji> <type>(<scope>): <descripción>`

Archivos incluidos:
- `<path>` — <motivo>

Archivos excluidos o cambios restantes:
- `<path>` — <motivo>

Trailers:
- Jira Release: <nombre e id confirmados | no aplica>
- Epic / Refs: <valores confirmados | no aplica>
- Deploy-Scope: <scope | no aplica>
- Config / RabbitMQ / DB: <true/false | no aplica>
```
