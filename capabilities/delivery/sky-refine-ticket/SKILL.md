---
name: sky-refine-ticket
description: 'Analyze a Sky ticket for readiness, scope, ambiguity, candidate repositories, complexity, and contract risk. Use for refinement or "review this ticket first"; do not use to implement, plan the file-by-file solution, or write to Jira.'
---

# Refine Ticket

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Outcome

Return a read-only readiness assessment that lets an automatic workflow continue.
Readiness is not a user approval checkpoint.

## Procedure

1. Read the ticket and linked material through Atlassian MCP.
2. Separate confirmed requirements, assumptions, contradictions, and missing data.
3. Identify included and excluded behavior, acceptance criteria, candidate repos,
   environments, external effects, and likely contracts.
4. Classify complexity:
   - low: one repo and no external contract;
   - medium: a known integration or more than one surface;
   - high: multi-repo, HTTP/RabbitMQ/shared persistence, rollout order, or migration.
5. Decide `READY`, `READY_WITH_ASSUMPTIONS`, or `NOT_READY`. Continue with
   reasonable documented assumptions unless a missing decision would materially
   change behavior, scope, safety, or an irreversible action.

Do not create a branch, durable implementation plan, code change, Jira comment, or
transition. Do not ask “should I continue?” for `READY` or
`READY_WITH_ASSUMPTIONS`. Recommend the next operation without invoking it when
this capability was called directly.

## Output

- Veredicto y complejidad
- Confirmado
- Alcance / Fuera de alcance
- Criterios de aceptación
- Repositorios y contratos candidatos
- Supuestos y preguntas
- Siguiente operación recomendada
