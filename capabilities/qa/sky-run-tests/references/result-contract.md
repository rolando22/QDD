# Contrato de resultados de pruebas

This contract preserves both the QDD normalized execution state and the detailed Sky result state.
Never replace one with the other or infer evidence sufficiency, visual-evidence presence, Jira
publication, or deployment identity from either state.

## Canonical result artifacts

- Browser case: read and use `../templates/browser-result.md`.
- Curl/backend case: read and use `../templates/curl-result.md`.
- Consolidated report: read and use `../templates/qa-summary.md`.
- Demonstrated defect: read and use `../templates/bug-report.md`.
- Existing-flow regression coverage: read and use
  `../templates/regression-report.md`.
- Test-state mutation or fixture cleanup: read and use
  `../templates/rollback-report.md`.

Preserve every heading, label, table, status, and conditional section in those templates. One case
file is named `results/TC-XX.md`; browser media is stored under
`results/screenshots/tcXX_<description>.<ext>`.

Every case record contains both `**Estado general:**` and
`**Estado de ejecución QDD:**`. Every demonstrated `FAIL` also creates
`results/BUG-TC-XX.md`; the consolidated row links both files. Always create
`results/regression-report.md` and `results/rollback-report.md`, using their
explicit no-regression, insufficient-coverage, or no-applicable-mutation states
instead of omitting an output.

## Detailed Sky state

Use the detailed Sky state in `**Estado general:**`:

- `PASS`: the complete executed case matched the expected result.
- `FAIL`: the executed case contradicted the expected result.
- `OBSERVATION`: at least one criterion was verified, but a stated criterion or manual check remains.
- `PENDING MANUAL`: no criterion could be executed automatically and the documented manual run
  remains pending.
- `BLOCKED`: a missing prerequisite prevented the case from executing.
- `ERROR`: an unexpected tool or execution error prevented a reliable case result.
- `OMITTED BY ENVIRONMENT`: the case was intentionally not run because its safety marker forbids the
  selected environment.

## Lossless Sky → QDD mapping

Always retain the exact detailed Sky value beside the normalized QDD value in active summaries and
workflow handoffs. The mapping is:

| Detailed Sky state | Normalized QDD execution | Required retained detail |
| --- | --- | --- |
| `PASS` | `PASS` | none |
| `FAIL` | `FAIL` | failing criterion and observed contradiction |
| `OBSERVATION` | `PASS` | every verified criterion and every pending criterion; never promote while a required item remains |
| `PENDING MANUAL` | `BLOCKED` | exact manual verification still required |
| `BLOCKED` | `BLOCKED` | missing prerequisite |
| `ERROR` | `BLOCKED` | tool/error cause and whether any criterion was observed |
| `OMITTED BY ENVIRONMENT` | `NOT_RUN` | environment and safety marker |

This mapping is lossless only when both fields are emitted. `OBSERVATION` is normalized to QDD
`PASS` solely because the executed subset did not contradict the expected result; it is not an
overall QA PASS and cannot produce a promotion-ready terminal state until all required pending
criteria are resolved.

## Normalized active record

```text
Cambio/ticket:
Repositorio:
SHA/tag/imagen candidato:
Ambiente:
Caso:
Herramienta/comando:
Inicio/fin:
Esperado:
Observado:
Estado de ejecución QDD: PASS | FAIL | BLOCKED | NOT_RUN
Estado detallado Sky: PASS | FAIL | OBSERVATION | PENDING MANUAL | BLOCKED | ERROR | OMITTED BY ENVIRONMENT
Evidencia visual: PRESENTE | PENDIENTE
Estado Jira: NO SOLICITADA | PENDIENTE | DONE
Correladores:
Artefactos:
Efectos observables:
Precondición faltante:
```

Summary counts must keep every detailed Sky state separate. Never count `OBSERVATION`,
`PENDING MANUAL`, `BLOCKED`, `ERROR`, or `OMITTED BY ENVIRONMENT` as `PASS`.
The summary must also count normalized QDD states separately; never collapse the
two dimensions into a single status column.
In `qa-summary.md`, the current SkySkills `Execution status` column remains the
detailed Sky state. QDD adds only the adjacent `Normalized QDD execution`
column and its counts so the composed workflow can preserve the lossless
handoff without renaming the primary Sky column.

## Exact local evidence block

Only when a verified real photo/video exists, append this exact compact block to the local result
and handoff. Keep the four bold labels, order, punctuation, and single-line arrow-separated steps.
The local path is preparation metadata and must never be pasted into Jira.

```markdown
**Escenario:** [caso ejecutado]
**Pasos:** 1. [paso] → 2. [paso] → 3. [paso]
**Resultado:** [resultado observado]
**Evidencia:** [ruta a la foto o video real capturado]
```

If the qualifying media does not exist, omit the block and record `Evidencia visual: PENDIENTE`.
Builds, test output, source code, tags, local logs/databases, or verbal confirmation never make it
`PRESENTE`. A real QA/Stage log or database capture qualifies only for a backend-only case when it
directly shows the executed entity, result, environment, and correlation time.
