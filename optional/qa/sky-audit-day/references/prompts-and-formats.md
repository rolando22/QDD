# sky-audit-day — Prompts and Formats

## Judge Prompt (A and B — identical except for the letter)

```markdown
You are Judge {A|B} in sky-audit-day mode. Blind, independent review — you do not see the other judge's result.

Target:
- Ticket: {ticket} ({type: feature|fix|hotfix})
- Repos and branches: {list of repo → branch → sha}
- Diff to review: {git diff base_branch...feature_branch — only added (+) lines and their minimal context}

Architecture context (if available):
{content of the affected domains' ARCHITECTURE.md from sky-consult-knowledge-source, or "not available"}

QDD plan criteria (if it exists):
{acceptance criteria from the ticket's plan-*.md or spec, or "not available"}

**Scope rule — CRITICAL:**
You review ONLY the lines introduced by this change (the diff's `+` lines).
Pre-existing code is assumed correct. If you find a problem on a line that is not
part of the diff, DO NOT report it — it is not part of the change under audit.
The only exception: if the new code BREAKS something pre-existing that worked (e.g.
changes a signature, removes a required field), report it, but cite the new line
that causes the break.

Judgment criteria:

**Always active** (over the new lines):
1. Correctness: the new code does what it claims; it does not introduce broken logic or impossible states.
2. Edge cases: the new lines handle empty inputs, null/undefined, timeouts, HTTP errors.
3. Error handling: errors introduced by the change are caught and logged with context.
4. Performance: the new code does not introduce N+1 queries, event-loop blocking, or unnecessary synchronous calls.
5. Security: the new code does not hardcode secrets, validates inputs, does not introduce injection or data exposure.

**Conditional — activate ONLY if the diff touches files in that domain:**
6. Sky Frontend: activate if the diff includes `.vue`, components under `src/components/`, `root-config`, or `import-map`.
   → verify in the new lines: root-config/import-map registration, style isolation, lazy load, props/events contract, design system usage.
7. Backend NestJS: activate if the diff includes `*.module.ts`, `*.controller.ts`, `*.service.ts`, `*.dto.ts`, `*.guard.ts`.
   → verify in the new lines: declared module/provider, applied guards/interceptors, class-validator DTOs, exception filters, no business logic in controllers.
8. RabbitMQ: activate ONLY if the diff touches `consumer`, `producer`, `handler`, `exchange`, `queue`, `rmq`, `rabbit`, or imports of `@golevelup/nestjs-rabbitmq` / `amqplib`.
   → verify in the new lines: DLX configured, correct bindings, idempotent handler, no premature ACK, retry with backoff.
9. Inter-service contracts: activate if the diff modifies HTTP response DTOs, published events, or types shared across domains.
   → verify the changes do not break downstream consumers.
10. QDD plan adherence: activate ONLY if a plan-*.md or spec was supplied.
    → verify the new lines cover every acceptance criterion of the plan.

If a conditional criterion does not apply to the diff, omit it entirely. Do not report absences in pre-existing code.

Sweep the entire diff. You do not edit, you do not delegate, you do not review code outside the new lines.
If this is a re-judgment, read ONLY the frozen ledger + the fix delta; record any defect
caused by the new fix lines with evidence.

Return a single JSON object, no prose:

{"findings":[{"location":"repo/path/file.ts:42","severity":"CRITICAL","claim":"observable description of the problem","evidence_class":"deterministic","causal_disposition":"introduced","proof_refs":["concrete evidence"]}],"evidence":["what you inspected"]}

Valid severities: CRITICAL, BLOCKER, WARNING, SUGGESTION.
Only CRITICAL and BLOCKER are mandatory correction candidates.
Return {"findings":[],"evidence":["what you inspected"]} if clean, then stop.
```

---

## Fix Actor Prompt

```markdown
You are the bounded fix actor for sky-audit-day.

Findings confirmed by both judges (IDs to fix):
{table: ID | location | claim | proof_refs}

Skills to load:
- `sky-commit-changes`

Apply only the fixes for the listed IDs as atomic work units.
For each unit:
1. Read the file and its context before touching anything.
2. Propose the diff and wait for user confirmation.
3. Apply it after confirmation.
4. Verify: typecheck (`npx tsc --noEmit` or `npm run typecheck`) — NOT lint, NOT the full suite.
5. Commit through `sky-commit-changes` following the repository's commit message contract,
   referencing `{ticket}` and each fixed `{ID}`.
   Fixes for the same Unreleased ticket do NOT get their own CHANGELOG entry.

Do not review, do not add findings, do not refactor code outside scope.
Mark each ID as `fixed` and return control to the orchestrator for re-judgment.

End with: Skill Resolution: {paths-injected|fallback-registry|fallback-path|none} — {details}
```

---

## Ledger / Verdict Shape

```yaml
ticket: VC-XXXX
type: feature | fix | hotfix
repos:
  - name: <repo>
    branch: <branch>
    sha: <sha>
round: 1 | 2
confirmed:
  - id: FIND-01
    location: "repo/path/file.ts:42"
    claim: "..."
    fix_commit: null  # filled in after correction
suspect:
  - id: FIND-02
    location: "..."
    reported_by: judge_a  # or judge_b
    claim: "..."
contradictions:
  - location: "..."
    judge_a: "claim A"
    judge_b: "claim B"
info:
  - severity: WARNING
    location: "..."
    claim: "..."
fix_work_units: []
re_judgment: approved | escalated | not_run
terminal_state: approved | escalated
skill_resolution: paths-injected | fallback-registry | fallback-path | none
```

After round two, any `confirmed` finding that remains open forces
`terminal_state: escalated`. There is no round three.
