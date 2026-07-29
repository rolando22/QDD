---
name: sky-create-mr
description: 'Create a real Sky GitLab merge request from a ready source branch. Use when the user asks for an MR/PR or a workflow promises MR_READY; the request authorizes only the prerequisite source-branch push, never merge, Jira, release, or deploy.'
---

# Create Merge Request

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Confirm repository, source branch, target, ticket or release scope, commits, and
   final validation certificate.
2. Require a clean worktree so the MR cannot omit visible local changes. Use
   `sky-push-branch` if the exact source SHA is not remote. Before creating the
   MR, require the source branch to track `refs/heads/<same-source-name>` and
   local `HEAD`, the tracking ref, and a fresh `git ls-remote --heads` result
   for that configured remote ref to match.
3. Build a concise business/code description. Exclude agent process, commands,
   validation chatter, tag mechanics, and internal handoff notes.
4. Query the exact source/target pair through GitLab MCP before creating. If an
   open MR already exists, read it back and return that MR instead of creating a
   duplicate. If the exact pair has only a closed or merged MR, report that
   state and require a material decision before creating another.
5. Use the same GitLab MCP for exact MR creation and read-back. When that
   capability is unavailable, record the limitation and use `glab`. Create a
   normal MR, not Draft, with repository-appropriate squash and source branch
   cleanup settings.
6. Read back title, source/target, URL, state, commits, and pipeline availability.

After the source branch is synchronized, the deterministic fallback is
`scripts/create-mr.sh` with explicit title, description file, and target branch.
When a ticket link is included, load `SKY_JIRA_BROWSE_BASE_URL` from runtime
configuration or `<workspace>/.sky-ai/qdd.env`. Ticket keys match `PROJECT-123`.

Do not merge, approve, alter Jira, create tags, or deploy.
