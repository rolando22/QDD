---
name: sky-process-ticket-backlog
description: 'Iterate a supplied multi-ticket backlog through the sky-take-ticket workflow with isolation verification and one consolidated report. Use when the user supplies several tickets or a backlog folder to implement together. Do not use for a single ticket or for re-testing already implemented branches.'
---

# Process Ticket Backlog

This is an advanced package installed only by explicit selection. No core
workflow may activate it.

## Owner

Own backlog intake, per-ticket classification, sequencing, autonomous dispatch
of exactly one `sky-take-ticket` invocation per ticket, post-batch isolation
verification, and the consolidated Spanish batch report. Each per-ticket
delivery — branch, edits, tests, validation, commit, push, MR — remains owned
by `sky-take-ticket` and the capabilities it composes.

## Operating Contract

- This package inherits the authority of `sky-take-ticket` and adds none. The
  Git effects in each repository are exactly those `sky-take-ticket` authorizes
  for that ticket; no merge, deploy, release, or unapproved Jira/Confluence
  write is ever added at the batch level.
- Resolve doubts with evidence first — the ticket, the code, configuration,
  history, and consumers. If the evidence does not determine the answer and
  choosing an option changes scope, behavior, a contract, or an observable
  effect, ask before modifying: that is the default for this shared package.
  Never invent a default for a material decision unless the user explicitly
  opted into autonomous mode.
- A material open question does not stop the whole batch: record it as a
  `pregunta` note under `.sky-ai/artifacts/backlog/<run-id>/`, leave that
  ticket `BLOCKED` (pending the answer), and continue with the independent
  tickets.
- With `--autonomous` (explicit user opt-in), the run may apply the safest
  reversible default instead of pausing, recording every applied default in
  the per-ticket notes and the consolidated report.
- A per-ticket failure does not abort the batch. Record that ticket as
  `FAILED` or `BLOCKED` with its evidence and continue with the remaining
  tickets.
- Resolve each ticket's target repository from evidence: grep component names,
  UI copy, and i18n keys across candidate checkouts, and consult the embedded
  knowledge source through `sky-consult-knowledge-source`. Never assume a
  checkout path or personal directory.

## Invocation

- Argument hint: `<backlog-path-or-ticket-list> [--dry-run] [--resume] [--solo KEY,...] [--autonomous]`

The input is a backlog folder or file containing several ticket specs,
possibly with reference images, or an explicit list of Jira keys.

- `--dry-run` performs intake, classification, and sequencing, then returns the
  planned batch (order, repositories, modes) without dispatching any ticket.
- `--resume` reconciles existing branch/commit/MR/artifact evidence per ticket
  and dispatches only tickets without a demonstrated terminal state.
- `--solo KEY,...` restricts the run to the listed ticket keys, keeping the
  sequencing rules among them.
- `--autonomous` is the explicit opt-in for autonomous mode: instead of
  leaving a materially ambiguous ticket pending, the run may apply the safest
  reversible default and record it. Without this flag, material decisions are
  asked, never defaulted.

## Reference Loading

1. Read [references/sequencing-rules.md](references/sequencing-rules.md)
   before classifying, ordering, dispatching, or verifying isolation.
2. Read [references/backlog-run-contract.md](references/backlog-run-contract.md)
   before writing any per-ticket note and before the consolidated report.
   Preserve its exact table columns, section headings, note formats, and state
   names.
3. Each dispatch honors `sky-take-ticket`'s own reference loading, including
   its delivery output contract. Store each per-ticket terminal report
   unmodified inside the run artifact directory; never collapse it into the
   batch report.

## Procedure

1. Read every ticket spec and every referenced image completely before
   dispatching anything. Images define scope: what an annotation marks on a
   screenshot bounds the change more precisely than the prose. Carry what each
   image shows into the corresponding dispatch context.
2. Classify each ticket: mode `implement` versus `verify-only` (a "confirm
   whether this already works" ticket must not be re-implemented), and target
   platform/repository resolved by evidence as defined in the Operating
   Contract.
3. Sequence the batch per `references/sequencing-rules.md`: an explicit
   author-declared order wins; tickets sharing a repository or component run
   sequentially, each branched off the freshly updated default branch so
   branches never stack; independent tickets run in parallel.
4. With `--dry-run`, return the planned batch here and stop.
5. Dispatch each ticket through one `sky-take-ticket` invocation in the
   planned order. Resolve each doubt from evidence first; when evidence does
   not determine a material decision, ask (default) or — only with
   `--autonomous` — apply the safest reversible default. Record `alcance`,
   `pregunta`, and `verificacion` notes per the run contract, and record each
   ticket's terminal state (`MR_READY`, `VERIFIED`, `FAILED`, `BLOCKED`) and
   validation result.
6. After all tickets finish, verify isolation: each ticket branch contains
   only its own ticket's diff versus its recorded base, no branch contains
   another ticket's change, and no repository outside the batch shows stray
   modifications.
7. Identify merge-conflict pairs — branches touching the same files — and the
   recommended merge order.
8. Emit exactly the consolidated Spanish report from
   `references/backlog-run-contract.md`.

## Terminal States

- `BATCH_COMPLETE`: every dispatched ticket ended `MR_READY` or `VERIFIED` and
  isolation verification passed with no open finding.
- `BATCH_PARTIAL`: at least one ticket ended `FAILED` or `BLOCKED`, or an
  isolation finding remains open. Completed tickets remain valid and reported.
- `BLOCKED`: an indispensable batch-level prerequisite — unreadable backlog,
  missing referenced image, or an unresolvable repository set — prevents
  dispatching any ticket safely.
