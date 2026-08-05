# Release verification report

Return this report in the fixed order. Do not omit `Contradicho` or `Evidencia
faltante`; use `ninguno` when the set is empty.

```markdown
# Verificación de release

## Identidad

- Repositorio: <repo>
- Candidato: <branch/commit/tag>
- Base declarada: <ref>
- Tickets: <keys>
- Ambiente objetivo: <ambiente | no aplica>
- Fuente remota y marca temporal: <source> — <timestamp>

## Confirmado

- <hecho demostrado y fuente>
- ninguno

## Contradicho

- <declaración contradicha y evidencia>
- ninguno

## Evidencia faltante

- <prueba exacta que falta y por qué importa>
- ninguna

## Validaciones

| Control | Resultado | Evidencia |
| --- | --- | --- |
| Alcance incluido | PASS / FAIL / BLOCKED | <fuente> |
| Exclusiones | PASS / FAIL / BLOCKED | <fuente> |
| Metadatos y lockfile | PASS / FAIL / BLOCKED | <fuente> |
| Commit de release metadata-only | PASS / FAIL / BLOCKED | <fuente> |
| Tag anotado y peeled commit | PASS / FAIL / BLOCKED / N/A | <fuente> |
| Topología de rama | PASS / FAIL / BLOCKED | <fuente> |
| MR y pipeline | PASS / FAIL / BLOCKED / N/A | <fuente> |

## Veredicto

- Estado: RELEASE_READY | NOT_READY | BLOCKED
- Motivo: <una oración basada en la primera contradicción o evidencia faltante>
- Siguiente acción: <acción mínima y responsable>
```

Rules:

- `Confirmado` contains only direct current evidence.
- `Contradicho` contains failed assertions, incompatible downstream values, or
  scope present/absent contrary to the manifest.
- `Evidencia faltante` is not a failure claim. A missing blocking check yields
  `BLOCKED`, not `NOT_READY`.
- `NOT_READY` requires a demonstrated contradiction or failed gate.
- `RELEASE_READY` requires no blocking contradiction or missing evidence.
- A local build, tag existence, or successful pipeline alone does not prove QA
  execution, deployment, or production safety.
