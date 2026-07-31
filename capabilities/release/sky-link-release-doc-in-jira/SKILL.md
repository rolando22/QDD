---
name: sky-link-release-doc-in-jira
description: 'Attach one approved release-documentation URL to an exact Jira Release or explicitly selected Jira issue. Use when the user asks to link published release documentation in Jira. Do not use to create the source document, infer the target, change issue fields, comment broadly, or mutate Confluence.'
---

# Link Release Documentation in Jira

## Owner

Own one Jira documentation-link mutation and its read-back. Prefer Jira Release
Related Work when the link must appear on the Release page; use a comment only
when the user explicitly selects that ledger and exact issue.

## Reference Loading

Read `references/jira-release-documentation-contract.md` completely before
previewing either ledger. For a comment, preserve the exact heading, Release
line, link labels/order, omission rules, fallback note, and final report. For
Related Work, preserve the exact category/title/URL preview and verification
report.

Read `references/related-work-tooling.md` before selecting Atlassian MCP, the
packaged Jira REST helper, or an approved browser fallback. Tool availability
does not change the output contract or approval boundary.

## Authorization gate

Require exact:

- Jira Release version ID or issue key;
- Related Work versus comment;
- URL(s) and human title(s);
- category for Related Work, or vertical/initiative plus ordered link set for a
  comment;
- create/update intent.

## Procedure

1. Resolve and verify the exact Jira Release record through
   `sky-manage-jira-release`, then use Atlassian MCP to read the target and
   existing links/comments. A suggested or pending Release is not a write
   destination.
2. Preview the concrete Jira mutation in the exact reference format.
3. Execute only the approved write. Use Atlassian MCP when it exposes the
   selected ledger; otherwise use the packaged REST helper for Jira Version
   Related Work. Browser interaction is an explicit fallback only.
4. Re-read the target through the same source or an independent Atlassian read
   and verify URL, title/category or comment body.
5. Report `DONE` only after live read-back; otherwise `PENDING` with the blocker.

Do not modify status, labels, description, fixVersion, release state, or other
issues. Confluence publication approval never implies this Jira write.
