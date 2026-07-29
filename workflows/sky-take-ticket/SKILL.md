---
name: sky-take-ticket
description: 'Deliver an implementation ticket or requested bug fix from confirmed scope to an MR-ready change. Use when the user asks to take, implement, fix, or complete a ticket, including a runtime bug that must be investigated before editing. Do not use for analysis-only refinement/diagnosis, QA verification, or release preparation.'
---

# Take Ticket

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Goal

Turn one authorized ticket into an `MR_READY` change while preserving existing work and
cross-repository contracts. This workflow may compose only the public capabilities listed in
`dependencies.txt`; a capability never expands back into this workflow.

## Preconditions

- Obtain the ticket key or explicit change identifier/scope, acceptance criteria, and candidate
  repositories. Treat exclusions as "none known" when neither the request nor repository evidence
  suggests one; ask only when an unresolved exclusion would materially change the implementation.
- Read repository instructions before editing.
- Stop for business ambiguity that changes scope. Do not pause for routine local reads, edits, or
  validations already authorized by the implementation request.
- Never write to Jira, Confluence, or Google Docs without explicit approval.

Readiness is evaluated internally. Automatic mode continues through every step already covered by
the ticket-delivery intent without asking whether to proceed. Block only on a material non-inferable
decision, irreversible risk, or indispensable access/evidence.

## Execution Mode

At entry, read `.sky-ai/preferences.md` from the active workspace when it exists. If it does not
exist, use automatic mode for this run and offer the portable first-use setup without blocking the
authorized work.

- `automatic`: continue through all authorized local work, final validation, source-branch push,
  and MR creation without readiness prompts.
- `manual`: pause only before the first local mutation and after consolidated validation before the
  commit or first remote write. Do not pause between capabilities and do not create a Markdown file
  for either pause.

Specific authority gates for irreversible or separately governed actions still apply.

## Workflow

1. Confirm expected behavior and affected boundaries.
2. Resolve every required repository. Search through `sky-find-gitlab-repo`
   when ownership or checkout location is not already confirmed, and use
   `sky-clone-gitlab-repo` only for an unambiguous missing checkout. Then inspect
   branches, dirty state, relevant code, and immediate consumers. When the
   request is to fix a runtime bug, first use only the necessary investigation
   capabilities from `dependencies.txt` to establish the last confirmed hop,
   first failed hop when proven, and first unverified hop; do not guess the cause
   or mutate the environment.
3. For multi-repo or contractual work, identify every participating repository, the
   producer/consumer/configuration order, and the compatibility condition at each boundary. Complete
   the code/config contract trace before the first edit; missing runtime evidence may remain an
   explicit later verification, but an unknown immediate-consumer contract blocks implementation.
   When removal versus fallback depends on whether the active initiative introduced the behavior,
   inspect the relevant Git log, blame, and commit diffs before deciding. Absence of proof that the
   behavior is new is not proof that a fallback is required.
4. Create or use the ticket feature/fix branch in every repository that must change; never push
   directly to a protected delivery branch.
5. Implement the smallest change that satisfies the ticket. Do not retain an incorrect behavior
   introduced by the active initiative unless an explicit requirement protects it.
6. For every changed payload, persisted value, route, event, or shared state, prove that the next
   consumer accepts it and preserves the required side effect.
7. Run focused unit/contract checks during implementation only where they shorten feedback.
8. Review the complete diff for scope, hardcoding, typing, secrets, generated noise, and missing
   tests, then correct every blocking finding.
9. Run one consolidated final validation per changed repository: build/typecheck, scoped
   lint/format check, related tests, contract checks, and the applicable smoke. If one check fails,
   rerun only the affected check while correcting it, then close with one clean consolidated pass.
   Do not rebuild after every edit or run workspace-wide lint unless explicitly requested.
10. Commit and push every required ticket branch, then create an MR for every changed repository in
   the safe producer/consumer/configuration order. Selecting this workflow includes those
   reversible delivery actions unless the user explicitly excludes one. Never release, deploy, or
   publish QA evidence from this workflow. MR creation order may document a recommended later
   merge/deploy order, but never authorizes either merge or deploy.
11. Produce the verification handoff described in `references/verification-handoff.md`.

Keep bounded refinement, planning, and handoffs in active context. Create a durable Markdown
artifact only for multi-repo work, contract risk, a real cross-person/session handoff, or an explicit
request.

## Terminal States

- `MR_READY`: implementation, corrected review findings, final consolidated validation, commit,
  push, and every required MR are complete.
- `BLOCKED`: a material non-inferable decision, irreversible risk, or indispensable
  access/evidence prevents safe completion. Routine uncertainty is resolved from the ticket and
  repository evidence without pausing or creating an intermediate Markdown checkpoint.

Do not claim `MR_READY` while a downstream contract mismatch, review finding, validation failure, or
required repository/MR remains open.

## Output

Report:

- Estado terminal;
- Ticket y repositorios modificados;
- Archivos y comportamiento modificados;
- Validaciones y resultados exactos;
- Evidencia contractual y verificación pendiente del entorno de ejecución;
- Estado de commits y MRs;
- Handoff de verificación.
