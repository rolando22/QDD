---
name: sky-implement-change
description: 'Implement a defined Sky code change from a ticket, plan, or confirmed bug fix. Use when the requested scope is already known; do not create branches, publish, commit, run the full delivery workflow, or silently invent missing product decisions.'
---

# Implement Change

## Operating Contract

Implement only a confirmed code/configuration scope on the current ticket
branch. Preserve unrelated user work, repository architecture, and every
immediate consumer contract. Branch creation, commit, publication, and remote
records remain separate capabilities.

## Workflow Summary

1. Read repository instructions and confirm the implementation input.
2. Inspect the affected flow and immediate consumers before editing.
3. Preserve unrelated work and make the smallest coherent production change.
4. Remove incorrect behavior introduced by the active initiative; do not preserve
   it as a fallback unless the requirement explicitly demands compatibility.
5. Follow local architecture, typing, configuration, and formatting conventions.
   For a main/QA change on a path potentially used in TSTS, load the TSTS impact
   standard from `../../../docs/standards/tsts-configuration-impact.md` (source)
   or `../_qdd-docs/standards/tsts-configuration-impact.md` (flat runtime).
   Start from the exact candidate diff, inspect changed code and contracts with
   their TSTS counterparts, and report its result without copying environment values.
   Missing TSTS configuration or access does not stop the authorized QA/Stage
   implementation unless TSTS acceptance is explicitly in scope.
   Do not edit a DevOps-owned TSTS manifest unless that exact scope is authorized.
6. Run only fast, focused checks needed while developing. Leave the consolidated
   gate to `sky-run-local-validation`.
7. Report the diff, decisions, TSTS impact result when applicable, and remaining
   validation. Keep an unverified APIM platform change distinct from a
   versioned configuration change.

If requirements materially conflict or a downstream consumer rejects the new
contract, return `BLOCKED`. Do not create a plan artifact by default, change Jira,
commit, push, or open an MR.

## Critical Rules

- Inspect and show the exact diff scope before applying a material multi-file
  change.
- Never use `--no-verify`, `--no-gpg-sign`, or formatter/linter auto-fix as an
  implementation shortcut.
- Do not add infrastructure hosts, exchange/queue names, credentials, or
  environment values in code when configuration owns them.
- Do not claim a contract is complete until the immediate consumer accepts the
  emitted value and preserves the expected effect.
