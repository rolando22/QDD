# Local Validation Certificate

Emit one certificate per changed repository using this exact structure:

```markdown
# Certificado de validación local

**Fecha**: YYYY-MM-DD HH:mm Z
**Repositorio**: <repo>
**Candidato**: <clean HEAD SHA | dirty-diff identity>
**Runtime**: Node <version> | npm/pnpm/yarn <version>
**Alcance**: <changed files or diff range>
**Clase de evidencia**: CODE_EVIDENCE

## Resumen

- Build/typecheck: PASSED | FAILED | SKIPPED | NOT_APPLICABLE
- Lint: PASSED | FAILED | SKIPPED | NOT_APPLICABLE
- Format check: PASSED | FAILED | SKIPPED | NOT_APPLICABLE
- Tests relacionados: PASSED | FAILED | SKIPPED | NOT_APPLICABLE
- Contract checks: PASSED | FAILED | SKIPPED | NOT_APPLICABLE
- Smoke local: PASSED | FAILED | SKIPPED | NOT_APPLICABLE

## Ejecuciones

| Check | Comando exacto | Estado | Duración | Evidencia/causa |
| --- | --- | --- | --- | --- |
| Typecheck | `<command>` | PASSED | 12s | <summary> |

## Errores

- `<file:line>` — <message and reproducing command>
- `Ninguno`.

## Checks no ejecutados

- <check> — <SKIPPED/NOT_APPLICABLE and reason>
- `Ninguno`.

## Confirmado

- <what the local commands directly prove>

## Inferencia

- <indirect conclusion or `Ninguna`>

## Faltante

- <QA/runtime/deployment proof still required or `Nada dentro del alcance local`>

## Resultado

`PASSED | FAILED | PARTIAL`
```

## Candidate Identity

- For a clean worktree, use the full `HEAD` SHA.
- For a dirty candidate, record base SHA plus the exact changed-file list and a
  stable diff digest when available. Never imply that a dirty diff is remote.
- Use `FAILED` when a required check fails.
- Use `PARTIAL` when a required check is skipped or blocked.
- Use `PASSED` only when every applicable required local check passes.

`SKIPPED` means applicable but not executed. `NOT_APPLICABLE` means the
repository/change has no such check. Neither means PASS.
