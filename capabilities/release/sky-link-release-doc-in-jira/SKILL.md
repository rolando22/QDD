---
name: sky-link-release-doc-in-jira
description: 'Attach one approved release-documentation URL to an exact Jira Release or explicitly selected Jira issue. Use when the user asks to link published release documentation in Jira. Do not use to create the source document, infer the target, change issue fields, comment broadly, or mutate Confluence.'
---

# Link Release Documentation in Jira

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own one Jira documentation-link mutation and its read-back. Prefer Jira Release
Related Work when the link must appear on the Release page; use a comment only
when the user explicitly selects that ledger and exact issue.

## Authorization gate

Require exact:

- Jira Release version ID or issue key;
- URL and human title;
- category;
- Related Work versus comment;
- create/update intent.

## Procedure

1. Use Atlassian MCP to read the target and existing links/comments.
2. Preview the concrete Jira mutation.
3. Execute only the approved write through Atlassian MCP.
4. Re-read the target through Atlassian MCP and verify URL, title/category or
   comment body.
5. Report `DONE` only after live read-back; otherwise `PENDING` with the blocker.

Do not modify status, labels, description, fixVersion, release state, or other
issues. Confluence publication approval never implies this Jira write.
