---
name: sky-audit-day
description: 'Trigger: sky-audit-day, audit-day, double review, blind review, audit feature, audit fix, audit hotfix. Blind double pass over a feature/fix/hotfix diff in Sky Airline: same mechanics as judgment-day but with real-stack criteria (Vue 3 + single-spa, NestJS, RabbitMQ) and sky-consult-knowledge-source context.'
---

# sky-audit-day — Blind Double Pass Over Sky Work

Same mechanics as `judgment-day`: two blind, independent judges, a findings
ledger, one bounded fix actor, at most two rounds. The difference is the
**criteria**: the judges know Sky's real stack and can consult
`sky-consult-knowledge-source` to reason against the documented architecture
of the affected subsystems.

## Invocation

- Argument hint: `<ticket> [--type feature|fix|hotfix] [--repos repo1,repo2] [--plan <plan-path>]`

## Activation Contract

Load when the user asks for a double-pass review of a feature, fix, or
hotfix. Replaces `judgment-day` for Sky work; do not run both on the same
target.

## Hard Rules

- Two blind judges in parallel, read-only, no communication between them.
- The orchestrator (never the judges) merges findings, launches the fix
  actor, and updates the ledger.
- Never launch `review-refuter`; agreement between both judges is the
  corroboration mechanism.
- Correction only for CRITICAL/BLOCKER findings confirmed by both judges.
- Maximum two fix + re-judgment rounds. Whatever remains after round two →
  `ESCALATED`.
- Judges read `sky-consult-knowledge-source` output when available; if
  missing, they judge without it (never a blocker).
- If a `plan-*.md` or QDD spec exists for the ticket, judges verify
  adherence.

## Sky Judgment Criteria (passed to both judges)

```
Always-active criteria: correctness, edge cases, error handling, performance, security,
Sky naming and structure (feature/VC-XXXX-* branch, CHANGELOG in Spanish, versioned
package.json, commits with emoji + type + scope).

Conditional criteria — activate only if the diff touches files in that domain:
- Frontend (Vue 3 + single-spa): activate if there are .vue files, components, root-config,
  or import-map.
  → root-config/import-map registration, style isolation, lazy load, props/events contract,
  design system usage.
- Backend NestJS: activate if there are *.module.ts, *.controller.ts, *.service.ts, *.dto.ts,
  *.guard.ts.
  → declared module/provider, guards/interceptors, class-validator DTOs, exception filters.
- RabbitMQ: activate ONLY if the diff touches consumer, producer, handler, exchange, queue,
  rmq, rabbit, or imports of @golevelup/nestjs-rabbitmq / amqplib.
  → DLX, bindings, idempotency, no premature ACK, retry with backoff.
- Inter-service contracts: activate if response DTOs, published events, or shared types
  are modified.
  → verify downstream consumers.
- QDD plan adherence: activate only if a plan-*.md or spec is supplied.
```

## Decision Gates

| Condition | Action |
|---|---|
| Target or ticket unclear | Ask exactly one question and stop. |
| Both judges confirm CRITICAL/BLOCKER | Ask before correction; then launch the bounded fix actor. |
| Only one judge reports it | Record as `suspect`; do not auto-correct. |
| Judges contradict each other | Escalate for human decision. |
| Re-judgment fails before round 2 | The orchestrator may launch the final fix round. |
| Something remains open after round 2 | `ESCALATED`; there is no round 3. |

## Execution Steps

### A0 — Resolve target

1. Identify the ticket (`VC-XXXX`) and its type (`feature` / `fix` / `hotfix`).
2. Identify the involved repos: from the `--repos` argument, from
   `plan-*.md`, or via `sky-find-gitlab-repo`.
3. For each repo, determine the active branch (`feature/VC-XXXX-*` or the
   supplied branch) and the **base branch** (usually `main` or `develop`).
4. **Build the change diff** — this is what the judges review, not the whole
   repo:
   ```bash
   git -C <repo> diff <base_branch>...<feature_branch> -- <relevant_paths>
   ```
   If the diff exceeds ~500 lines, split it by file and pass it in blocks.
   Judges operate **only on added (`+`) lines** of this diff.
5. If the workspace has `sky-consult-knowledge-source` available, resolve
   the `ARCHITECTURE.md` documents for the affected domains through it.
6. If a `plan-*.md` or ticket spec exists, read it — its acceptance criteria
   get passed to the judges.
7. Build the **immutable target**: diff per repo + shas + resolved
   architectures + plan criteria.

### A1 — Launch judges in parallel

Launch Judge A and Judge B simultaneously with the prompt from
`references/prompts-and-formats.md`. Both receive exactly the same target;
neither sees the other's result.

Wait for both to finish. If one fails with no result, relaunch it once. If
it fails again, stop and report.

### A2 — Merge the ledger

Categorize every finding:

- **`confirmed`** — same `location` + compatible `claim` in both judges →
  correction candidate.
- **`suspect`** — only one judge reports it → not auto-corrected.
- **`contradiction`** — same `location`, opposing claims → escalate.
- **`info`** — WARNING / SUGGESTION from either judge.

Persist the ledger (engram `topic_key: sky-audit-day/<ticket>/ledger` or a
`audit-ledger-<ticket>.md` file in the working directory).

### A3 — Bounded correction (if there are `confirmed` CRITICAL/BLOCKER findings)

1. Ask the user before round 1: show the confirmed-findings table and
   request approval.
2. After approval, launch the fix actor with the confirmed IDs (see the
   prompt in `references/`).
3. The actor commits each fix through `sky-commit-changes`.
4. Launch both judges again **only over the frozen ledger + fix delta**
   (re-judgment of scope).
5. Repeat at most once more.

### A4 — Final verdict

Emit exactly one of:
- `AUDIT: APPROVED ✅` — no confirmed CRITICAL/BLOCKER findings after the
  last round.
- `AUDIT: ESCALATED ⚠️` — unresolved findings or contradictions remain
  without a human decision.

## Output Contract

```yaml
ticket: VC-XXXX
type: feature | fix | hotfix
repos: []
round: 1 | 2
confirmed: []        # CRITICAL/BLOCKER agreed by both judges
suspect: []          # only one judge
contradictions: []   # judges in conflict → requires human decision
info: []             # WARNING / SUGGESTION
fix_work_units: []   # commits produced by the fix actor
re_judgment: approved | escalated | not_run
terminal_state: approved | escalated
skill_resolution: paths-injected | fallback-registry | fallback-path | none
```

## References

- [references/prompts-and-formats.md](references/prompts-and-formats.md) —
  judge and fix-actor prompts adapted to Sky.
- `sky-consult-knowledge-source` — architecture of the affected subsystems
  (consult when available).
- `sky-commit-changes` — Sky commit convention used by the fix actor.
