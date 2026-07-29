---
name: sky-jira-report
description: 'Generate a current read-only Jira report for an explicit sprint, workload, blockers, epic, or executive scope. Use when the user asks for Jira status reporting. Do not use to edit issues, assign owners, transition status, add comments, create releases, publish externally, or infer unavailable dates or metrics.'
---

# Jira Report

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own a current read-only Jira synthesis. It does not own Jira mutation or external
publication.

## Modes

- `sprint`: ticket/status and story-point progress.
- `workload`: active work by assignee.
- `blockers`: explicit blockers, linked blockers, and stale movement.
- `epic`: child-ticket progress for one epic.
- `executive`: compact shareable summary.

## Procedure

1. Use Atlassian MCP to resolve project, sprint/epic, mode, fields, and report
   timestamp.
2. Query all relevant issues with pagination.
3. Use Jira `statusCategory` for done/open classification while preserving the
   actual returned status labels.
4. Calculate only metrics supported by returned fields.
5. For closing risk, require current sprint end date; otherwise report it as
   unavailable instead of guessing.
6. Separate explicit blockers from heuristic stale-work alerts.
7. Return the requested report in chat unless the user explicitly requests a
   local artifact.

Do not write, transition, assign, comment, or publish the report.
