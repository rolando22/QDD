# Jira report output contract

Select one mode. Preserve its labels and order. Use actual Jira status names in
ticket rows. If the user asks for copy-ready Markdown, remove decorative emojis
from titles without changing the fields.

## Sprint

```text
📊 REPORTE DE SPRINT — [Sprint name]
Fecha: [YYYY-MM-DD]

PROGRESO GENERAL
Tickets: [X]/[Total] completados ([Y]%)
[If available] Story Points: [X]/[Total] ([Y]%)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ HECHO ([N] tickets)
  VC-123 · Historia · [Assignee] — [Summary]

🔄 EN PROGRESO ([N] tickets)
  VC-125 · [Actual status] · [Assignee] — [Summary]

📋 PENDIENTE ([N] tickets)
  VC-126 · [Assignee or Sin asignar] — [Summary]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  ALERTAS
  [Unassigned tickets] → [keys or ninguno]
  [Explicit blockers] → [keys or ninguno]
  [In progress >3d without update] → [keys, only if update dates are available]
```

## Workload

```text
👥 CARGA POR PERSONA — Sprint actual

[Name] · [N] active tickets · [X pending SP]
  🔴 Alta: VC-123 — [Summary] ([SP] pts, [Actual status])
  🟡 Media: VC-124 — [Summary]

📦 Sin asignar: [keys or ninguno] ([N] tickets)

RESUMEN
  Person with most load: [Name] ([X] tickets, [Y SP])
  Person with least load: [Name] ([X] tickets, [Y SP])
  Unassigned tickets: [N]
```

Omit story-point fragments when Jira did not return story points.

## Blockers

```text
🚧 TICKETS CON IMPEDIMENTOS — Sprint actual

🔴 BLOQUEADOS EXPLÍCITAMENTE ([N])
  VC-XXX · [Assignee] — [Summary]
    Bloqueado por: [confirmed reason/link or Faltante]

⏸️  SIN MOVIMIENTO >3 DÍAS ([N])
  VC-YYY · [Assignee] — [Summary]
    Último update: [date] · Status: [actual status]

[If none]
✅ Sin bloqueos detectados en el sprint actual.

💡 SUGERENCIA
  [One evidence-backed action or "Sin acciones adicionales."]
```

Keep explicit blockers separate from stale-work heuristics.

## Epic

```text
📌 ÉPICA VC-XXX — [Epic summary]
Estado: [Epic status]   |   Avance: [X]/[Total] tickets ([Y]%)

✅ HECHO ([N])
  VC-123 · [Assignee] — [Summary]

🔄 EN PROGRESO ([N])
  VC-124 · [Assignee] — [Summary]

📋 PENDIENTE ([N])
  VC-125 · [Assignee] — [Summary]

📊 RESUMEN
  [If available] Story Points: [X]/[Total] completados
  Unassigned tickets: [N]
  [Evidence-backed risks or "Sin riesgos confirmados."]
```

## Executive

Maximum 15 lines:

```text
📊 Sprint [Name] — [YYYY-MM-DD]

Tickets: [Done]/[Total] ([Y]%)  |  [If available] SP: [X]/[Total] ([Z]%)

✅ Cerrado esta semana: [keys or ninguno]
🔄 En curso: [key (assignee) or ninguno]
⚠️  Bloqueado: [keys or ninguno]
📋 Sin arrancar: [N] tickets

Riesgo de cierre: [Alto/Medio/Bajo/No calculable]
[One line of evidence-backed context]
```

Calculate closing risk only when the current sprint end date and required
counts are available. Otherwise use `No calculable`.
