---
name: sky-publish-confluence-document
description: 'Create or update one approved Confluence page from an existing final local document. Use when the user explicitly asks to publish that content to a concrete space and parent. Do not use to draft content, infer a destination, add Jira links or comments, or publish other local or private material.'
---

# Publish Confluence Document

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own one Confluence page mutation and its read-back verification. This is a
generic publication capability; the source document remains owned by its writer.

## Authorization gate

Before writing, show:

- exact local source;
- final title;
- space/site and parent;
- create versus update;
- material content summary.

Proceed without a second routine pause when the user's publication request
already names that exact content and destination. Otherwise obtain explicit
approval.

## Procedure

1. Read the final local document and confirm it contains no secrets, raw logs,
   private memory, credentials, or unintended local paths.
2. Use Atlassian MCP to resolve current site, space, and parent identifiers.
3. Create or update exactly one page through Atlassian MCP.
4. Re-read title, parent, version, body availability, and URL.
5. Report confirmed publication or the exact permission/tool blocker.

Do not add Jira Release links, comments, transitions, or status changes.
