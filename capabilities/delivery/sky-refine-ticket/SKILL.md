---
name: sky-refine-ticket
description: 'Analyze a Sky ticket for readiness, scope, ambiguity, candidate repositories, complexity, and contract risk. Use for refinement or "review this ticket first"; do not use to implement, plan the file-by-file solution, or write to Jira.'
---

# Refine Ticket

## Outcome

Return a read-only readiness assessment that lets an automatic workflow continue.
Readiness is not a user approval checkpoint.

## Operating Contract

Analyze Jira ticket context, likely repository ownership, cross-vertical and
contract risk, actionable ambiguity, and complexity without modifying any
source or remote record. Separate direct ticket/code evidence from inference.

## Ticket Context

Read the complete issue through Atlassian MCP. When present and relevant, also
read:

- the parent epic;
- subtasks and linked implementation issues that can change scope;
- attachments or linked specifications named by the acceptance criteria;
- the current `fixVersion`/Jira Release record as context, without changing it.

Sky tickets store their operational description in the custom Jira field whose
display name is exactly `Descripcion`, not in Jira's native `description` field.
Resolve that custom field from current Jira field metadata and retain its field
ID and value as the canonical description source. A non-empty native
`description` may be reported as supplemental context, but it never replaces,
overrides, or gets silently merged into `Descripcion`. If the custom field is
missing, ambiguous, or empty, record the canonical description as missing and
keep that evidence separate from any native-description text.

For an explicit sprint-refinement request, query the current sprint and assess
each requested pending ticket independently. Do not silently turn a single
ticket request into a sprint report.

## Procedure

1. Read the ticket and linked material through Atlassian MCP using the context
   order above.
2. Separate confirmed requirements, assumptions, contradictions, and missing data.
3. Consult `sky-consult-knowledge-source` for candidate repositories before
   broad source search, then verify stale or contract-critical claims in the
   current checkout. Identify included and excluded behavior, acceptance
   criteria, candidate repos, environments, external effects, and likely
   contracts.
4. Classify complexity:
   - `XS` / 1 SP: one file, one repo, no contract change;
   - `S` / 2 SP: two or three files, one repo, low contract risk;
   - `M` / 3-5 SP: several files, one or two repos, or a known HTTP/MQ contract;
   - `L` / 8 SP: multiple repos or cross-service contract coordination;
   - `XL` / 13+ SP or split: cross-vertical scope or several broad contracts.
   Explicitly check shared vertical ownership, HTTP consumers, RabbitMQ
   topology/payload, shared persistence, backward compatibility, and rollout
   order before selecting the size.
5. Decide `READY`, `READY_WITH_ASSUMPTIONS`, or `NOT_READY`. Continue with
   reasonable documented assumptions unless a missing decision would materially
   change behavior, scope, safety, or an irreversible action.

Ask only actionable questions: service ownership, HTTP versus event boundary,
required payload, affected verticals, edge cases, mockups/examples, dependency
ticket, compatibility/migration, or delivery order. Do not ask the user to
resolve repository identity that can be proven from GitLab or source evidence.

Do not create a branch, durable implementation plan, code change, Jira comment, or
transition. Do not ask “should I continue?” for `READY` or
`READY_WITH_ASSUMPTIONS`. Recommend the next operation without invoking it when
this capability was called directly.

## Output

Use
[references/refinement-output-contract.md](references/refinement-output-contract.md).

## Reference Loading

Read
[references/refinement-output-contract.md](references/refinement-output-contract.md)
before producing the readiness assessment. Preserve its heading order, repo
impact notation, compatibility-decision fields, estimate, checklist, and
recommended-operation block.
