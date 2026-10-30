# Ticket Delivery Output Contract

Use this exact terminal report:

```markdown
# <PROJECT-123> implementado

**Estado terminal**: MR_READY | BLOCKED

## Repositorios

| Repositorio | Rama | Commit | MR | Estado |
| --- | --- | --- | --- | --- |
| `<repo>` | `<feature/project-123>` | `<sha>` | `<url | pendiente>` | <estado> |

## Archivos y comportamiento modificado

`<repo>/`
  `<path/to/application-core/...>`
  `<path/to/infraestructure/...>`
  `<path/to/user-interface/...>`
  `<path/to/file.spec.ts>`
  `<changelog if applicable>`

- <final behavior delivered>

## Validación

- Revisión independiente: <identidad real, candidato y reporte>
- Ciclo de corrección: <hallazgos/disposiciones y re-tests; ninguno bloqueante abierto>
- Comprobante de revisión: REVIEW_LOOP_ACCOUNTED | BLOCKED — <registro local>
- Build/typecheck: <resultado exacto>
- Lint/format: <resultado exacto>
- Tests: <X passing, Y failing/skipped>
- Contract checks: <resultado exacto>
- Smoke: <resultado exacto>
- Hardcoded infrastructure scan: <OK | reviewed findings>

## Evidencia contractual

- Productor → payload/valor → routing/binding → consumidor → persistencia → efecto observable:
  <estado y evidencia>
- Verificación pendiente del ambiente de ejecución: <prueba o `Ninguna dentro del alcance`>

## Riesgos

- <cross-vertical, compatibility, deploy-order, or runtime risk>
- `Ninguno identificado`.

## Jira Release

- release_name: <exact name | No aplica | Pendiente>
- release_id: <exact id | No aplica | Pendiente>
- release_url: <exact URL | No aplica | Pendiente>
- source: <ticket fixVersion | release URL | parent/related evidence | No aplica>
- jira_write: NOT_EXECUTED | APPROVED_AND_VERIFIED | No aplica
- promotable: Sí | No | No aplica

## Handoff de verificación

<verification envelope from `verification-handoff.md`>

## Siguiente paso

1. Ejecutar `sky-verify-change` con el handoff anterior.
2. Preparar release sólo cuando la verificación y la autoridad correspondiente lo permitan.
```

Keep every section and field label separately, including `BLOCKED` and
`No aplica` results; never combine several fields into one bullet. For `BLOCKED`,
preserve the same structure and identify the
blocking repo/check/contract under its natural section. Never claim `MR_READY`
when a required MR, consumer proof, review correction, or validation is open.

The MR body is a separate artifact. Pass only the compact final-change summary
to `sky-create-mr`; never copy this report or its validation/handoff sections
into the MR description.

After the terminal report, append exactly one of these blocks when Jira Release
metadata applies:

```markdown
JIRA RELEASE OK
- Ticket `<PROJECT-123>` asociado a `<release>` (`<id>`).
```

```markdown
SUGERENCIA JIRA RELEASE
- Candidate: `<release>` (`<id>`).
- Source: release URL / parent epic / related ticket under same epic.
- Action: confirmar `fixVersion` antes de promoción; cualquier escritura Jira requiere aprobación explícita.
```

```markdown
PENDIENTE JIRA RELEASE
- Resolver Jira Release: <candidate or candidates>.
- Jira: asociar `fixVersion = <release>` a `<PROJECT-123>` sólo con aprobación explícita.
- Commit/MR: corregir trailers antes del squash/merge cuando el flujo los requiera.
- Release futuro: no generar manifest/tag desde metadata pendiente.
```

Use `JIRA RELEASE OK` only after reading the ticket's exact `fixVersion`. A
Release URL, parent epic, or related issue is candidate evidence and therefore
uses `SUGERENCIA JIRA RELEASE`, never the green block. When metadata does not
apply, append none of these blocks.

When at least one modified repository is confirmed to be in PCI, append this
alert as the **last block**, after any applicable Jira Release block. Replace
`<repositorios PCI>` with the exact confirmed repository paths; omit the alert
when none is confirmed. An uncertain identity belongs in `Faltante`, not here.

```markdown
ALERTA PCI
- Repositorios: <repositorios PCI>.
- Para continuar el flujo PCI, preparar o verificar la documentación CAB/RFC asociada a estos cambios: https://skyagile.atlassian.net/wiki/spaces/SD/pages/3990847494/Comit+Consultivo+de+Cambios+CAB.
```
