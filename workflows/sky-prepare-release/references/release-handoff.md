# Handoff de release

```text
Release/versión:
Ticket/cambio:
Alcance y exclusiones:
Ambiente objetivo:
Repositorios:
Rama remota objetivo y SHA actual:
Commits funcionales:
Commit de metadatos de release:
SHA del objeto tag:
SHA del commit peeled:
Artefacto/imagen candidato:
Artefacto/imagen desplegado y ambiente: no requerido | [identidad]
Tickets y comportamiento incluidos:
Tickets y comportamiento excluidos:
Esperado:
Observado:
Commits/MRs fuente:
Rama/tag preparado:
Fuente y marca temporal de evidencia remota:
Entrada de verificación:
Entrada QA:
- Estado de ejecución: PASS | FAIL | BLOCKED | NOT_RUN
- Veredicto de evidencia: PROVES | PARTIAL | DOES_NOT_PROVE | NOT_EVALUABLE
- Estado Jira: NOT_REQUESTED | PENDING | DONE
Validaciones específicas de release:
Step Jira de deploy: NOT_REQUIRED | DRAFT_READY | PENDING_APPROVAL | DONE | BLOCKED_CONFIG | BLOCKED_STATUS
Etapa completada:
Último salto confirmado:
Primer salto fallido: ninguno confirmado | [salto y evidencia]
Primer salto no verificado: ninguno | [salto y prueba faltante]
Marcas temporales y correladores:
Evidencia:
Confirmado:
Inferencia:
Faltante:
Acciones remotas completadas:
Acciones remotas pendientes:
Autoridad disponible:
Siguiente paso:
Estado terminal:
Clase de resultado: DONE | PARTIAL | BLOCKED | FAILED
Artefactos:
Mutaciones realizadas:
```

`RELEASE_READY` means prepared for the declared next release action. It does not mean deployed.

The three QA fields are consumed verbatim from the owning QA/verification
handoff. Do not rename them, infer one from another, or collapse execution,
evidence sufficiency, and Jira publication into one release state. This
workflow does not redefine QA PASS/evidence criteria and does not execute or
publish QA.
