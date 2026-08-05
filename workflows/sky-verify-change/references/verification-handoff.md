# Handoff de verificación

Use this exact handoff. Do not rename, merge, infer, or omit the deployment, normalized execution,
detailed Sky execution, visual presence, evidence verdict, or Jira dimensions.

```markdown
# Handoff de verificación — [ticket/cambio]

Ticket/cambio: [key o descripción]
Alcance y exclusiones: [...]
Repositorios, ramas y SHA/tag/imagen candidatos: [...]
Ambiente: [...]
Ventana temporal y correladores: [...]

## Estado consolidado

**Estado de deployment:** [DEPLOYED_MATCH / DEPLOYED_MISMATCH / UNVERIFIED / NOT_APPLICABLE]
**Estado de ejecución QDD:** [PASS / FAIL / BLOCKED]
**Estado detallado Sky:** [PASS / FAIL / OBSERVATION / PENDING MANUAL / BLOCKED / ERROR / OMITTED BY ENVIRONMENT]
**Evidencia visual:** [PRESENTE / PENDIENTE]
**Veredicto de evidencia:** [PROVES / PARTIAL / DOES_NOT_PROVE / NOT_EVALUABLE]
**Estado Jira:** [NOT_REQUESTED / PENDING / DONE]
**Estado terminal:** [PASS / FAIL / BLOCKED]
**Clase de resultado:** [DONE / PARTIAL / BLOCKED / FAILED]

## Casos

| Caso | Criterio de aceptación | Esperado | Observado | Ejecución QDD | Estado detallado Sky | Evidencia visual | Veredicto | Jira |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [TC-XX] | [...] | [...] | [...] | [PASS / FAIL / BLOCKED / NOT_RUN] | [PASS / FAIL / OBSERVATION / PENDING MANUAL / BLOCKED / ERROR / OMITTED BY ENVIRONMENT] | [PRESENTE / PENDIENTE] | [PROVES / PARTIAL / DOES_NOT_PROVE / NOT_EVALUABLE] | [NOT_REQUESTED / PENDING / DONE] |

## Trazabilidad

Etapa completada: [...]
Último salto confirmado: [...]
Primer salto fallido: [ninguno confirmado / salto y evidencia]
Primer salto no verificado: [ninguno / salto y prueba faltante]
Artefactos: [...]
Riesgos contractuales conocidos: [...]

## Confirmado

- [...]

## Inferencia

- [...]

## Faltante

- [...]

## Evidencia local por caso

[Repeat the following exact compact block only for each case with verified qualifying visual media.
When none exists, write `Evidencia visual pendiente.`]

**Escenario:** [caso ejecutado]
**Pasos:** 1. [paso] → 2. [paso] → 3. [paso]
**Resultado:** [resultado observado]
**Evidencia:** [ruta a la foto o video real capturado]

## Autoridad y siguiente paso

Autoridad disponible: [...]
Siguiente paso y responsable: [...]
Mutaciones realizadas: [...]
```

## Aggregation rules

- `DEPLOYED_MISMATCH` or `UNVERIFIED` for QA/Stage makes normalized execution `BLOCKED`, every
  unexecuted case `NOT_RUN`, detailed Sky state `BLOCKED`, visual evidence `PENDIENTE`, and verdict
  `NOT_EVALUABLE` for the expected candidate. Jira cannot be `DONE`.
- Overall execution is `FAIL` when any promotion-critical case executed and contradicted its
  expected result.
- Overall execution is `BLOCKED` when no promotion-critical failure exists but a required case,
  prerequisite, candidate identity, or tool is blocked/error/pending manual.
- Overall execution is `PASS` only when every selected promotion-critical case is detailed Sky
  `PASS`. `OBSERVATION` never aggregates to overall `PASS`.
- `NOT_RUN` is case-level only and never the overall normalized execution or terminal state.
- `Evidencia visual: PRESENTE` requires qualifying visual media for every promotion-critical case;
  otherwise the overall value is `PENDIENTE`.
- The local evidence blocks retain paths only in this handoff. Never reuse them as the multiline
  Jira publication blocks or paste local paths into Jira.
- `Veredicto de evidencia` and `Estado Jira` retain their owning capability results. Never derive
  them from execution or visual presence.
- For local-only verification use deployment `NOT_APPLICABLE`; never use it for QA/Stage.
- `DONE` requires overall execution `PASS`, required visual evidence `PRESENTE`, evidence verdict
  `PROVES`, no blocking contract risk, and Jira `DONE` only when publication was requested.
