---
name: sky-take-ticket
description: 'Deliver an implementation ticket or requested bug fix from confirmed scope to an MR-ready change. Use when the user asks to take, implement, fix, or complete a ticket, including a runtime bug that must be investigated before editing. Do not use for analysis-only refinement/diagnosis, QA verification, or release preparation.'
disable-model-invocation: false
allowed-tools: Read, Grep, Glob, Edit, Write, Bash(git *), Bash(glab *), Bash(jq *), Bash(find *), Bash(mkdir *), Bash(cat *), Bash(md5sum *), Bash(stat *), Bash(python3 *)
---

# Take Ticket

## Goal

Turn one authorized ticket into an `MR_READY` change while preserving existing work and
cross-repository contracts. This workflow may compose only the public capabilities listed in
`dependencies.txt`; a capability never expands back into this workflow.

Read `../../capabilities/delivery/sky-review-code-change/references/review-loop.md`
(source) or `../sky-review-code-change/references/review-loop.md` (flat runtime) at entry. It owns
independent review, finding correction, re-test, re-review and final validation;
all are required for the current candidate before publication or readiness.

## Preconditions

- Obtain the ticket key, explicit change identifier/scope, or supplied technical
  plan; acceptance criteria; and candidate repositories. When a plan is supplied,
  preserve its phase/step identifiers and determine which steps are already
  complete before editing. Treat exclusions as "none known" when neither the request nor repository evidence
  suggests one; ask only when an unresolved exclusion would materially change the implementation.
- Read repository instructions before editing.
- Treat absolute paths embedded in a supplied plan or handoff as hints from
  another machine. Resolve every repository and file from component identity,
  configured workspace roots, Git remotes, and current source; never reproduce
  a personal path.
- Stop for business ambiguity that changes scope. Do not pause for routine local reads, edits, or
  validations already authorized by the implementation request.
- Never write to Jira, Confluence, or Google Docs without explicit approval.

Readiness is evaluated internally for an ordinary ticket request. A supplied
implementation plan has the stricter plan-driven approval gates below: approval
of the selected execution block before the first branch/edit and confirmation
of each step's proposed diff before applying it.

## Execution Mode

At entry, load the adaptive-execution standard from the first path that exists:
`../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. Apply it
before any terminal `BLOCKED` result.

At entry, read `.sky-ai/preferences.md` from the active workspace when it exists. If it does not
exist, use automatic mode for this run and offer the portable first-use setup without blocking the
authorized work.
Resolve `budget_mode` from an explicit request or that preference. If `low`, load
`../../docs/standards/budget-mode.md` (source) or
`../_qdd-docs/standards/budget-mode.md` (flat runtime). `low` changes only
optional breadth; it does not change `MR_READY` gates or plan-driven approvals.

- `automatic`: continue through all authorized local work, final validation, source-branch push,
  and MR creation without routine readiness prompts. This never bypasses the
  plan-driven execution-block or per-step diff confirmations.
- `manual`: pause only before the first local mutation and after consolidated validation before the
  commit or first remote write. Do not pause between capabilities and do not create a Markdown file
  for either pause.

Specific authority gates for irreversible or separately governed actions still apply.

In low-budget mode for a known, single-repository change with no changed
external contract, take the short route in the budget standard: read the ticket
and directly affected code; keep the plan in context; implement and test the
changed behavior; perform one combined diff review and one consolidated final
validation; then commit, push/read back, and create the MR. Read a parent/linked
ticket, architecture document, historical diff, or runtime source only when it
can change acceptance, ownership, the immediate consumer, or a concrete risk.
Do not run an advisory TSTS comparison outside explicit TSTS scope or a proven
shared-contract dependency. Preserve every step below that applies to the
actual changed boundary and the exact terminal handoff.

## Plan-Driven Invocation

- Argument hint: `<ticket | plan-path> [--fase N | --sprint N] [--paso N[.M]] [--dry-run] [--close] [--resume]`

When the input is an existing `plan-*.md`, preserve the local plan-implementer
contract through this workflow:

```text
sky-take-ticket <relative-plan-path> [--fase N | --sprint N] [--paso N[.M]] [--dry-run] [--close] [--resume]
```

- Parse `Phase/Fase`, `Sprint`, `Step/Paso`, `Task/Tarea`, component, files,
  dependencies, prerequisites, acceptance criteria, deploy order, and feature
  flags without renumbering them.
- `--fase`/`--sprint` limits execution to that grouping; `--paso` limits it to
  the exact step and its satisfied prerequisites.
- `--dry-run` performs repository/prerequisite resolution and returns the
  execution scope without creating branches or editing files.
- `--resume` reconciles the plan with current repository/commit/MR evidence and
  continues after the last demonstrated completed step. A stale note alone does
  not mark a step complete.
- `--close` produces the terminal delivery and verification handoff without
  silently marking blocked or unverified criteria complete.

Before the first plan-driven mutation, present one execution block containing
only the selected plan steps, repositories, exact files, and dependent/later
steps left out of scope, then obtain explicit approval. `--dry-run` stops after
that preview. For each approved step, inspect the named files, preview the exact
files and change intent, and obtain confirmation before applying its diff.

For every cross-session plan handoff, `--resume`, or `--close`, read and apply
`references/plan-state-contract.md`. Persist the exact state under
`spec/.implementer-state/`, reconcile the plan digest and demonstrated Git
evidence before resuming, and write `spec/impl-<ticket>.md` on close. Never copy
an absolute path from the source plan into state or output.

## Workflow

1. Confirm expected behavior and affected boundaries. If the input is an
   existing plan or resumed implementation handoff, parse its repositories,
   dependencies, completed steps, pending steps, validation gates, and blockers.
   Resume from current repository evidence; do not repeat or silently discard
   completed work. Read the complete ticket and, when relevant, its parent epic,
   subtasks, linked specification, and release-scope dependencies. In low-budget
   mode, read related issues only when they can change scope or acceptance.
   Resolve the ticket description through `sky-refine-ticket`: inspect Jira's
   native value and populated description-like custom fields before declaring
   it missing, and preserve the selected field identity. Read the ticket's
   current `fixVersion` through
   `sky-manage-jira-release` and carry its exact Jira Release record into the
   delivery handoff. Missing or ambiguous release metadata does not block
   implementation, tests, commit, or MR drafting, but it must remain
   `Promotable: no`; creating a Release or changing `fixVersion` requires a
   separately approved exact Jira mutation.
2. Resolve every required repository. Search through `sky-find-gitlab-repo`
   when ownership or checkout location is not already confirmed, and use
   `sky-clone-gitlab-repo` only for an unambiguous missing checkout. For each
   candidate, consult its relative embedded `ARCHITECTURE.md` first through
   `sky-consult-knowledge-source`, then inspect current code/configuration for
   stale, missing, or contract-critical claims. In low-budget mode, a known
   single-repo owner may proceed from current code and the directly affected
   files; consult architecture when ownership or a changed boundary needs it. Then inspect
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
   Before editing, keep a complete ordered list of expected files and checks.
   For NestJS work, the default layer order is
   `application-core → infraestructure → user-interface → tests → changelog`;
   repository evidence may require a different topological order.
4. Create or use the ticket feature/fix branch in every repository that must change; never push
   directly to a protected delivery branch. Never auto-stash, reset, discard,
   or delete unrelated work. If a separate clean worktree is required, preserve
   and report the original checkout exactly.
5. Delegate production-code edits to `sky-implement-change` and implement the
   smallest change that satisfies the ticket. Keep this operation separate
   from test creation so each capability has an independently reviewable diff.
   Do not retain an incorrect behavior introduced by the active initiative
   unless an explicit requirement protects it.
6. For every changed payload, persisted value, route, event, or shared state, prove that the next
   consumer accepts it and preserves the required side effect. Independently
   inspect all in-scope producers and transformations: field meaning, units,
   currency and aggregation. A shared field name or a fixture already normalized
   by the implementer does not establish the producer contract.
7. After the implementation diff exists, delegate focused regression and
   contract-test creation to `sky-write-code-tests`. Run focused checks while
   building those tests only where they shorten feedback; do not hide
   production behavior changes inside the test operation.
8. Delegate the combined implementation and test diff to
   `sky-review-code-change` using an independent reviewer. The reviewer must not
   have authored the change; invoking the capability on the implementer is
   self-review and does not satisfy this gate. No fixed model or packaged agent
   is required. Preserve finding IDs; reproduce supported blocking defects,
   route code/test corrections through their owning capabilities, execute the
   failed cases plus focused regression, and obtain independent review of the
   corrected complete candidate. Continue this loop within existing authority
   without another user request. Style-only bot suggestions stay optional.
   Apply the review-loop reference above; unavailable independence or unresolved
   findings block readiness while independent authorized work continues.
9. Run one consolidated final validation per changed repository: build/typecheck, scoped
   lint/format check, related tests, contract checks, and the applicable smoke. If one check fails,
   rerun only the affected check while correcting it, then close with one clean consolidated pass.
   Do not rebuild after every edit or run workspace-wide lint unless explicitly requested.
10. Require current `REVIEW_LOOP_ACCOUNTED` from
   the checker packaged with `sky-review-code-change` plus final passing validation evidence, as
   defined by the review-loop reference above. Reconcile both after any source,
   test, dependency, target-base or rebase change; repeat only affected checks
   and obtain a current independent disposition. Keep records outside the
   application commit and MR body. Structural success is not semantic proof.
   Commit every required ticket branch, then delegate MR creation for every
   changed repository to `sky-create-mr` in the safe
   producer/consumer/configuration order. That capability owns the prerequisite
   push and remote-SHA read-back before opening or reusing the MR. Selecting this
   workflow includes those reversible delivery actions unless the user
   explicitly excludes one. Never release, deploy, or publish QA evidence from
   this workflow. MR creation order may document a recommended later
   merge/deploy order, but never authorizes either merge or deploy. For each
   repository, pass its committed `HEAD` as `--prepared-sha` and use the
   default `ensure` push policy; do not repeat clean-worktree, review, build,
   test, Git identity, tracking-ref, or commit-message checks inside MR creation. Pass a
   compact final-change summary only. Do not
   pass the full ticket delivery report, validation certificate, implementation
   diary, paths, commands, or handoff as the MR body, and do not reformat the
   MR capability's standard description.
11. Compare each modified repository's final diff with the knowledge-source
    assessment from step 2. Recommend an `ARCHITECTURE.md` refresh only when a
    material documented fact changed or the current document is contradicted:
    an endpoint, event, consumer, persistence model, external dependency,
    configuration contract, or main flow. Name the repository and exact changed
    fact in `## Siguiente paso`; do not recommend a rewrite for a change that
    leaves the documented architecture valid. When the user has explicitly
    authorized both the document update and its GitHub PR, invoke
    `sky-document-repository-architecture <repo> --github-pr` for each affected
    repository and include the verified PR URL. If only the document update
    was authorized, invoke the capability without `--github-pr` and report the
    local artifact. Without either authorization, leave an actionable proposal
    without writing or publishing shared documentation.
12. Resolve the full GitLab path of every modified repository from its current
    remote identity. A `pci` path segment or explicit repository ownership
    evidence confirms PCI scope; a suggestive name alone does not. For each
    confirmed PCI repository, append the final PCI alert required by
    `references/delivery-output-contract.md`. The alert requests the associated
    separate CAB/RFC documentation before continuing that flow; it does not
    claim the documentation is missing or create it. Record uncertain PCI
    identity as `Faltante` rather than silently classifying the repository as
    non-PCI.
13. Produce the verification handoff described in `references/verification-handoff.md`.
    For plan-driven work, include plan step → repository/commit/MR traceability
    and every incomplete or blocked step.

Keep bounded refinement, planning, and handoffs in active context. Create a durable Markdown
artifact only for multi-repo work, contract risk, a real cross-person/session handoff, or an explicit
request. The required local review-loop record and its report/validation evidence
are retained separately; do not generate one document per routine stage.

## Implementation Standard

Apply these Sky implementation rules through the owning capabilities.

### Configuration

- Never hardcode infrastructure hosts, Mongo/Rabbit URLs, ports, credentials,
  exchange/queue values, subscription keys, or invented environment fallbacks.
- Detect the repository's existing configuration pattern before adding a key.
  Do not mix config-server YAML, framework configuration, and direct
  `process.env` access without an evidenced repository convention.
- Prefer the repository's evidenced configuration contract. An equivalent
  runtime fallback may be investigated and used when it preserves that contract
  and stays within the original authority; require a DoR requirement or user
  decision only when the fallback changes behavior, scope, or side effects.

### Clean Architecture

- Preserve `user-interface → application-core ← infraestructure` dependency
  direction.
- `application-core` does not import infrastructure or user-interface code.
- DTOs in `application-core` remain TypeScript interfaces; decorated DTO
  classes belong in `user-interface`.

### Tests

- In repositories using `@suites/unit`, use `TestBed.solitary()` and
  `Mocked<T>` rather than direct construction or hand-written dependency mocks.
- Keep reusable fixtures under `src/test/data/*.json` when that repository
  convention exists.
- Cover the happy path and at least one dependency-error path; add the changed
  producer/consumer contract edge when a boundary changes.

### Real Path Coverage

When a rule applies to several reachable variants—template/raw HTML, sync/async,
retail/corporate, publisher/consumer, or enabled/fallback paths—search all real
domain terms and update every in-scope path. Do not close the ticket from one
convenient path while another still exposes the incorrect behavior.

For bug tickets, establish reproduction or the exact failed boundary before the
fix. For mixed `main` history that would drag unrelated changes, use
`sky-reconstruct-ticket-branch` rather than cherry-picking the mixed commit.

## Terminal States

- `MR_READY`: implementation, independent corrected review, current
  `REVIEW_LOOP_ACCOUNTED`, final consolidated validation, commit,
  source-branch push/read-back, and every required MR are complete.
- `BLOCKED`: a material non-inferable decision, irreversible risk, or indispensable
  access/evidence still prevents safe completion after equivalent in-scope paths were attempted or
  ruled out. Routine uncertainty is resolved from the ticket and repository evidence without
  pausing or creating an intermediate Markdown checkpoint.

Do not claim `MR_READY` while a downstream contract mismatch, review finding, validation failure, or
required repository/MR remains open.

## Output

Use the exact terminal report in
`references/delivery-output-contract.md`.

## Reference Loading

1. Read
   [references/delivery-output-contract.md](references/delivery-output-contract.md)
   before starting delivery so the required evidence is retained.
2. Read
   [references/verification-handoff.md](references/verification-handoff.md)
   before composing the verification envelope.
3. Read
   [references/plan-state-contract.md](references/plan-state-contract.md)
   before parsing, resuming, or closing plan-driven work.

The terminal report and verification envelope are workflow outputs. They are
never the MR description. `sky-create-mr` owns and preserves the MR format.

## Execution Rules

- Respect supplied plan phase/step dependencies and acceptance criteria. Do not
  start a dependent step while its prerequisite remains blocked.
- Use one coherent commit per repository for ordinary ticket delivery. For a
  supplied implementation plan, create one scoped commit per completed plan
  step, retaining its exact step ID in state and traceability. Never combine
  separately reviewable plan steps into one commit.
- Never use `git add .`, `git add -A`, `--no-verify`, `--no-gpg-sign`, branch
  force push, or direct push to `main`/`master`.
- Show included and excluded paths before commit whenever scope is mixed or
  ambiguous.
- Do not lower coverage, lint, type, or signature policy to make validation
  pass.
- A failed immediate-consumer contract, blocking review finding, or required
  local validation remains a delivery blocker even when the changed repository
  builds successfully.
