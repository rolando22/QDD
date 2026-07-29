---
name: sky-implement-change
description: 'Implement a defined Sky code change from a ticket, plan, or confirmed bug fix. Use when the requested scope is already known; do not create branches, publish, commit, run the full delivery workflow, or silently invent missing product decisions.'
---

# Implement Change

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Read repository instructions and confirm the implementation input.
2. Inspect the affected flow and immediate consumers before editing.
3. Preserve unrelated work and make the smallest coherent production change.
4. Remove incorrect behavior introduced by the active initiative; do not preserve
   it as a fallback unless the requirement explicitly demands compatibility.
5. Follow local architecture, typing, configuration, and formatting conventions.
6. Run only fast, focused checks needed while developing. Leave the consolidated
   gate to `sky-run-local-validation`.
7. Report the diff, decisions, and remaining validation.

If requirements materially conflict or a downstream consumer rejects the new
contract, return `BLOCKED`. Do not create a plan artifact by default, change Jira,
commit, push, or open an MR.
