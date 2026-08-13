# Sequencing and isolation rules

## Read everything first

- Read every ticket spec in the backlog completely before dispatching the
  first ticket. Sequencing decisions made from a partial read are invalid.
- Read every referenced image before classification. An image is scope, not
  illustration: an annotated region on a screenshot bounds the change more
  precisely than the prose. Record what each image shows and pass that
  description into the ticket's dispatch context.
- Extract per ticket: mode (`implement` vs `verify-only`), acceptance
  criteria, candidate platform/repository, and any sequencing or conflict note
  the author left.

## Repository resolution

- Resolve the target repository by evidence, never by assumption: grep
  component names, UI copy, and i18n keys across candidate checkouts, and
  consult the knowledge source through `sky-consult-knowledge-source` for
  architecture and ownership claims, then confirm against current code.
- A ticket whose repository cannot be resolved from evidence is dispatched
  last, or recorded `BLOCKED` with the ambiguity documented, without stopping
  the rest of the batch.

## Ordering

1. An explicit author-declared order in the backlog wins over every inferred
   rule. The author knows the conflict map better than a grep does.
2. Tickets touching the same repository, screen, or component run
   sequentially. Before starting each one, update the repository's default
   branch and create that ticket's branch from it, so branches never stack on
   one another and no branch contains a predecessor's diff.
3. Tickets with no shared repository or component are independent and may run
   in parallel.
4. A `verify-only` ticket that inspects code another ticket in the batch will
   modify runs before that modification, unless the author's order says
   otherwise.

## Isolation verification (after all tickets finish)

Run these checks in every touched repository before composing the report:

- Per-branch diff: the diff of each ticket branch against its recorded base
  contains only that ticket's files and, when applicable, only its own
  changelog entry.
- Cross-ticket contamination: no branch contains another ticket's signature
  change (grep each other ticket's distinctive symbol or copy on the branch).
- Untouched repositories: no repository outside the batch scope shows new
  modifications (for example, dependency or lockfile side effects).

Any failed check is an isolation finding: report it in the consolidated
report's `Aislamiento` section, keep the batch at `BATCH_PARTIAL`, and never
repair it with stash, reset, destructive checkout, or deletion.
