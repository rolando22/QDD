---
name: sky-write-postmortem
description: 'Draft or update one local blameless postmortem after an incident is resolved and evidence is sufficient. Use when a timeline, impact, root cause, contributing factors, and prevention actions must be recorded. Do not use to investigate an active incident, invent facts, publish externally, create tasks, or treat the draft as incident closure.'
---

# Write Postmortem

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own the local postmortem draft. Incident investigation, publication, and action
item creation remain separate operations.

## Procedure

1. Confirm the incident is resolved and identify evidence sources, environment,
   time zone, start/detection/mitigation/resolution times, and impact.
2. Build a sourced timeline. Mark operator recollection separately from
   timestamped logs/alerts.
3. Separate symptom, immediate cause, root cause, and contributing factors. Use
   causal analysis without forcing five unsupported answers.
4. Record what worked, what failed, and concrete lessons.
5. Define prevention/detection/mitigation actions with proposed owner role,
   measurable completion criterion, and due date when known.
6. Write/update one local Markdown document only when requested.
7. Return the path plus `Confirmed`, `Inference`, and `Missing evidence`.

Do not blame individuals, expose PII/secrets, publish externally, or create Jira
work. Confluence publication requires its own explicit capability and approval.
