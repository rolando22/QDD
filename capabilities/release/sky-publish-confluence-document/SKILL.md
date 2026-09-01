---
name: sky-publish-confluence-document
description: 'Create or update one approved Confluence page from an existing final local document. Use when the user explicitly asks to publish that content to a concrete destination or to a standard Sky destination (deploy document, or per-epic implementation document). Do not use to draft content, add Jira links/comments, or publish other local or private material.'
---

# Publish Confluence Document

## Owner

Own one Confluence page mutation and its read-back verification. This is a
generic publication capability; the source document remains owned by its writer.

## Reference Loading

Read `references/confluence-publication-contract.md` completely before
previewing or reporting a publication. Its field names, order, and terminal
states are mandatory.

For a Sky deploy document, read the first existing shared standard relative to
this package:

1. source distribution: `../../../docs/standards/sky-delivery-destinations.md`;
2. flat installed runtime: `../_qdd-docs/standards/sky-delivery-destinations.md`.

The standard destination is site `skyagile.atlassian.net`, space `SKY Digital`
(`SD`, ID `33293`), below parent `Deploy` (ID `3565158405`). Verify those values
through current Confluence metadata before previewing the write. A contradiction
returns `BLOCKED_STANDARD_DRIFT`; do not silently choose another parent.

For a Sky implementation document, the standard destination is the same site
and space, below parent `Implementaciones Técnicas` (ID `4011524105`), one
page per Jira epic or standalone ticket titled exactly `<ROOT-KEY> <título>`.
Verify those values through current Confluence metadata the same way before
previewing the write.

## Authorization gate

Before writing, show:

- exact local source;
- final title;
- space/site and parent;
- create versus update;
- material content summary.

Proceed without a second routine pause when the user's publication request
already names that exact content and destination, including an unambiguous
request to publish a Sky deploy document to its standard destination.
Otherwise obtain explicit approval.

## Step 1: Validate The Final Source

Read the final local document and confirm it contains no secrets, raw logs,
private memory, credentials, or unintended personal paths. The writer's exact
headings/tables remain unchanged.

## Step 2: Resolve The Destination

Use Atlassian MCP reads to verify current site, space, and parent identifiers.
For a Sky deploy document or a Sky implementation document, use its standard
destination unless the user explicitly approved another exact destination.
For an implementation document, search the standard parent's children for an
existing page whose title starts with the epic or standalone-ticket key.
Detect an existing page with the same intended identity before selecting
`create` versus `update`.

## Step 3: Preview And Publish

Render the exact preview from the reference when needed. Create or update
exactly one page through Atlassian MCP and send the final local document as the
page body without adding release notes, QA evidence, or process narration.

## Step 4: Verify And Report

Re-read title, parent, version, body availability, and URL. Return the exact
result contract. Report `DONE` only when live read-back proves the approved
page and destination; otherwise report the precise permission/tool/config
blocker.

Do not add Jira Release links, comments, transitions, or status changes.
