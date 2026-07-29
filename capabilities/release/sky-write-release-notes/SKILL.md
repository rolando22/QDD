---
name: sky-write-release-notes
description: 'Write or refresh evidence-backed release notes for a Sky initiative, ticket set, or declared release. Use when the user asks for release notes or the release workflow needs that durable product. Do not use to create branches, commits, tags, MRs, Jira issues, or Confluence pages.'
---

# Write Release Notes

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own only the local release-notes document: included tickets, repositories, MRs,
commits, pending items, and evidence gaps.

## Procedure

1. Resolve the requested ticket set or Jira Release through Atlassian MCP.
2. Identify repositories from ticket evidence; ask only when no reliable source
   identifies them.
3. Refresh GitLab MR state and commits through GitLab MCP. When it lacks the
   required MR/commit view, record the limitation and use authenticated GitLab
   API/CLI. Include opened MRs as pending; never infer merge state from a local
   checkout.
4. Keep `Confirmed`, `Inference`, and `Missing evidence` separate.
5. Write or update one user-requested `release_notes.md`. Preserve unchanged
   sections when refreshing an existing file.
6. Return the path and any release blockers.

The request to write release notes authorizes this local document only. Do not
write Jira/Confluence or continue into release preparation.
