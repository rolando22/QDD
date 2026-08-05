# Handoff de re-test — [ticket/cambio] — iteración [N]

**Reporte fuente:** [summary/carpeta]
**Candidato probado:** [repositorios + SHA/tag/imagen]
**Ambiente probado:** [local/QA/Stage]
**Ramas existentes:** [repo → branch]
**Estado terminal:** RETEST_READY | PARTIAL | BLOCKED | FAILED

## Clasificación de hallazgos

| Hallazgo | Caso(s) fuente | Clasificación | Repo y archivo/símbolo | Evidencia | Estado |
| --- | --- | --- | --- | --- | --- |
| [BUG-01] | [TC-XX] | FIX / DEFENSIVE_FIX_AND_ESCALATE / CONFIG / TESTS / VERIFY_EXISTING / ESCALATE / BLOCKED | [repo:path:symbol] | [contradicción o brecha] | FIXED / VERIFIED / ESCALATED / PENDING / BLOCKED |

## Defectos corregidos o verificados

| Hallazgo | Repo | Commit/SHA | Cambio | Validación local | Casos que debe desbloquear |
| --- | --- | --- | --- | --- | --- |
| [BUG-01] | [repo] | [sha/no aplica] | [resultado final] | [comandos y estado] | [TC-XX] |

## Cómo re-testear

### [BUG-01] — [descripción]

- **Candidato requerido**: [branch/SHA/tag/imagen]
- **Casos**: [TC-XX y regresión focalizada]
- **Precondiciones/fixtures**: [requisitos]
- **Pasos**: [pasos exactos o referencia al caso]
- **Resultado esperado**: [efecto observable]
- **Evidencia requerida**: [captura/log/DB permitido]
- **Estado**: PENDING_RETEST | PASS | FAIL | BLOCKED

## Escalado a producto/arquitectura/infraestructura

### [hallazgo] — [causa o decisión pendiente]

- **Por qué no se corrigió localmente**: [evidencia]
- **Mitigación local aplicada**: [guard/ninguna]
- **Decisión o responsable requerido**: [acción]
- **Riesgo residual**: [impacto]

## Estado por repositorio

| Repositorio | Rama | Commit | Push/read-back | MR existente | Resultado |
| --- | --- | --- | --- | --- | --- |
| [repo] | [branch] | [sha] | VERIFIED / NOT_REQUESTED / BLOCKED | [URL/no confirmado] | READY / PARTIAL / BLOCKED |

## Confirmado

- [hecho y fuente]

## Inferencia

- [conclusión indirecta o Ninguna]

## Faltante

- [prueba exacta pendiente o Ninguna]

## Mutaciones y autoridad

- **Archivos modificados**: [lista]
- **Commits creados**: [lista]
- **Ramas publicadas**: [lista/ninguna]
- **QA/Jira/deploy realizados**: [ninguno o acción autorizada exacta]

`RETEST_READY` does not mean QA PASS. A case becomes `PASS` only after execution
against the identified candidate and observable-result evidence.
