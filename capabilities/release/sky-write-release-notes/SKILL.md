---
name: sky-write-release-notes
description: 'Write or refresh evidence-backed release notes for a Sky initiative, ticket set, or declared release. Use when the user asks for release notes or the release workflow needs that durable product. Do not use to create branches, commits, tags, MRs, Jira issues, or Confluence pages.'
---

# Write Release Notes

## Owner

Own only the local release-notes document: included tickets, repositories, MRs,
commits, pending items, and evidence gaps.

## Reference Loading

Read `references/release-notes-contract.md` completely before creating or
refreshing `release_notes.md`. Preserve its artifact name, section order,
tables, link rules, pending marker, date/SHA formats, and conditional warnings.

## Step 1: Get The Tickets

Read the supplied epic and its current children, or read every explicitly
listed ticket. Collect exact key, title, type, status, description, comments,
parent, and `fixVersion` values. Resolve the Jira Release record through
`sky-manage-jira-release` and preserve all values/certainty. Release-note
generation never authorizes Release creation or ticket association.

## Step 2: Identify Affected Repositories

Search ticket descriptions and comments for GitLab repository URLs/names and
record each repository's functional role. Ask for repositories only when no
reliable ticket or explicit input identifies them; never invent a repo from a
business component name.

## Step 3: Search Merge Requests

For each repository, search both open and merged MRs whose title or description
mentions any included ticket. Use GitLab MCP first; when it lacks the needed
MR/commit view, record that limitation and use authenticated API/CLI. Include
every opened MR as `⚠️ PENDIENTE`; never infer merge state from local Git.

Collect MR number, URL, repository, original title, author, current state,
merge date when merged, and ticket keys found in the title. Search may use the
description, but the contracted `Tickets` cell is derived from the title only.

## Step 4: Get Commits

Read the current commit list of every selected MR through GitLab. Record first
eight SHA characters, full commit URL, `YYYY-MM-DD` date, author, and original
message. Keep repository order equal to `Repositorios afectados`.

## Step 5: Generate The Document

Keep `Confirmed`, `Inference`, and `Missing evidence` separate while gathering
facts. Write one `release_notes.md` at the user path or the initiative slug in
the active workspace using the exact reference contract.

## Step 6: Update An Existing Document

When refreshing, check new epic children, MR state transitions, new MRs, and
current MR commits. Update only changed ticket/repository/MR/commit sections;
preserve verified introductory wording and unchanged rows.

## Handoff

Return the exact final handoff from the reference, including path and any
pending MR/evidence blocker, without inventing a second summary format. The release notes are input to
`sky-create-release-branch`; do not continue into branch/tag/Jira/Confluence
mutation unless separately requested.

The request to write release notes authorizes this local document only. Do not
write Jira/Confluence or continue into release preparation.
