# Technical-debt output contract

Use this exact structure:

```markdown
# Tech Debt Audit - <repo> - <date>

## Summary

[X items found: Y critical, Z important, W minor]

## Prioritized Items

| # | Category | Description | Files | P | Estimated effort |
| --- | --- | --- | --- | --- | --- |
| 1 | Critical hardcoded config | Exchange name in booking.service.ts | 1 file | 18 | < 1h |
| 2 | Tests | 3 interactors without specs | 3 files | 14 | 2-3h |

## Debt to Fix During Feature Work

[Low-effort items near active code.]

## Debt Requiring Dedicated Sprint

[High-effort or broad-impact items.]

## Recommendation

[2-3 sentences: what to attack first and why.]

## Recommended Next Skill

- `sky-plan-change` if the top debt crosses repositories or contracts.
- `sky-take-ticket <ticket>` if debt belongs to an existing ticket.
- `sky-document-repository-architecture <repo>` if architecture evidence is missing.
- `sky-write-code-tests` if missing tests are the top item.
```

Calculate `P = (Impact + Risk) * (6 - Effort)`, with impact/risk from 1 to 5
and effort from 1 (easy) to 5 (hard). Include
file-and-line evidence, confidence, cross-repository dependency, and effort for
every row. Use the repository/CI coverage threshold; report an undeclared
threshold without inventing a numeric gate. Do not add empty categories.
