# Contrato de resultado de deployment

Use this exact structure for every deployment-identity verification. Deployment identity is
independent from test execution, visual evidence, evidence verdict, and Jira publication.

```markdown
# Resultado de verificación de deployment — [cambio]

Ticket/cambio: [key o descripción]
Ambiente: [QA / TSTS / Stage / otro ambiente nombrado]
Ventana de verificación: [inicio UTC] — [fin UTC]
Candidato esperado: [resumen de SHA/tag/imagen/digest por repositorio]

## Veredicto de deployment

**Estado de deployment:** [DEPLOYED_MATCH / DEPLOYED_MISMATCH / UNVERIFIED]

## Artefactos por repositorio

| Repositorio/servicio | Identidad esperada | Workload/namespace resuelto | Identidad observada | Evidencia runtime | Estado |
| --- | --- | --- | --- | --- | --- |
| [repo/servicio] | [SHA/tag/imagen/digest] | [deployment/pod y namespace o N/A] | [SHA/tag/imagen/digest o no disponible] | [fuente, timestamp y lectura directa] | [MATCH / MISMATCH / UNVERIFIED] |

## Mismatches

- [identidad esperada versus observada, o `Ninguno.`]

## Confirmado

- [...]

## Inferencia

- [...]

## Faltante

- [...]

## Corroboración de readiness

- [readiness/health observado, o `No disponible.`]
```

## Verdict rules

- `DEPLOYED_MATCH`: every participating repository/service has current immutable runtime identity
  that matches its expected candidate.
- `DEPLOYED_MISMATCH`: at least one observed immutable runtime identity differs from the expected
  candidate.
- `UNVERIFIED`: any participating artifact lacks sufficient current immutable runtime identity.

For a single `MISMATCH`, the overall verdict is `DEPLOYED_MISMATCH`. For a single `UNVERIFIED` and
no mismatch, the overall verdict is `UNVERIFIED`. Never omit a participating repository from the
table. Never replace an unavailable identity with remembered evidence.

Workload name, traffic, readiness, service health, behavior, logs without immutable build identity,
or an image tag whose target cannot be resolved do not prove a match. Record them only under
`Corroboración de readiness`.

When no mismatches exist, write `Ninguno.`. When no inference is required, write `Ninguna.`. When
nothing is missing, write `Ninguno.`. Keep all three sections even when empty.
