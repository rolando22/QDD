# Backlog run output contract

The consolidated report and the per-ticket notes are user-facing artifacts in
neutral Spanish. Never paste them, or any per-ticket terminal report, into an
MR description; `sky-create-mr` owns the MR format through `sky-take-ticket`.

## State definitions

Batch terminal states:

- `BATCH_COMPLETE`: every dispatched ticket ended `MR_READY` or `VERIFIED` and
  isolation verification passed with no open finding.
- `BATCH_PARTIAL`: at least one ticket ended `FAILED` or `BLOCKED`, or an
  isolation finding remains open. Completed tickets remain valid and reported.
- `BLOCKED`: an indispensable batch-level prerequisite prevented dispatching
  any ticket safely.

Per-ticket terminal states:

- `MR_READY`: the ticket's `sky-take-ticket` run reached its `MR_READY`
  terminal state.
- `VERIFIED`: a `verify-only` ticket was assessed against its criteria without
  re-implementation; evidence lives in its `verificacion` note.
- `BLOCKED`: the ticket's run ended in `sky-take-ticket`'s `BLOCKED` state, or
  a non-inferable per-ticket decision stopped it; the blocker is recorded.
- `FAILED`: the run ended with a validation, review, or execution failure that
  autonomous retry did not resolve; the failure evidence is recorded.

Never collapse `FAILED` into `BLOCKED` or promote either to a success state.

## Per-ticket artifact notes

Write these under `.sky-ai/artifacts/backlog/<run-id>/` using the ticket key
in the filename. Create each note only when its trigger occurs.

`alcance-<TICKET>.md` — every scope interpretation made without the user
(only non-material interpretations by default; material ones require
`--autonomous`):

```markdown
# Alcance interpretado — <TICKET>

- Interpretación: <what was assumed and why>
- Default elegido: <the safest reversible default applied>
- Evidencia: <spec/image/code evidence supporting it>
```

`pregunta-<TICKET>.md` — every open question deferred to the user:

```markdown
# Pregunta abierta — <TICKET>

- Pregunta: <the exact question>
- Opciones: <option A / option B ...>
- Recomendación: <recommended option and why>
- Default aplicado: <the reversible default applied — only under `--autonomous`
  — or `Ninguno; ticket BLOCKED pendiente de respuesta`>
```

`verificacion-<TICKET>.md` — result of a `verify-only` ticket:

```markdown
# Verificación — <TICKET>

| Criterio | Estado | Evidencia |
| --- | --- | --- |
| <criterion> | Cumplido / No cumplido / Parcial | <file:line or observed behavior> |
```

Store each ticket's unmodified `sky-take-ticket` terminal report as
`reporte-<TICKET>.md` in the same directory.

## Consolidated report

Close every run — including `BATCH_PARTIAL` and `BLOCKED` — with exactly:

```markdown
# Backlog procesado — <run-id>

**Estado terminal**: BATCH_COMPLETE | BATCH_PARTIAL | BLOCKED

## Resumen

| Ticket | Repositorio | Rama | Estado terminal | Validación |
| --- | --- | --- | --- | --- |
| `<TICKET>` | `<repo>` | `<feature/ticket-...>` | MR_READY / VERIFIED / FAILED / BLOCKED | <exact validation result / No aplica> |

## Estados por ticket

- `<TICKET>`: <one prose paragraph — what changed or was verified, cause and
  fix for bugs, and any deviation from the spec. Separate `Confirmado`,
  `Inferencia`, and `Faltante`.>

## Pares de conflicto

- `<rama-A>` ↔ `<rama-B>`: <shared files>. Orden de merge recomendado:
  <first → second, and why>.
- `Ninguno identificado`.

## Decisiones pendientes

- <each open question from the `pregunta` notes that changes behavior>
- <each contradiction between backlog criteria and observed code>
- <each check that requires manual QA in an unreachable environment>
- `Ninguna`.

## Artefactos

- Directorio del run: `.sky-ai/artifacts/backlog/<run-id>/`
- Notas: <list of alcance/pregunta/verificacion notes | `Ninguna`>
- Reportes por ticket: <list of reporte-<TICKET>.md files>

## Aislamiento

- Diff por rama vs base: OK | <finding>
- Contaminación cruzada entre tickets: Ninguna | <finding>
- Repos fuera del batch: Sin modificaciones | <finding>
```

Keep all sections and their order. Use the literal fallback values (`Ninguno
identificado`, `Ninguna`, `No aplica`) instead of omitting a section. For
`BLOCKED`, keep the same structure and identify the batch-level blocker under
`Estados por ticket`.
