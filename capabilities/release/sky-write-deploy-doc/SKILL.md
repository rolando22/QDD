---
name: sky-write-deploy-doc
description: 'Draft a local Sky deploy document for a complex or explicitly documented release. Use when the user requests the document or deploy risk requires a real handoff. Do not use to create Confluence pages, Jira records, documentation links, tags, or deployments.'
---

# Write Deploy Document

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own only the local deploy-document content. Do not create a routine document for
every release.

## Procedure

1. Gather confirmed tickets, repositories, versions/tags, target environment, and
   existing QA Step through read-only evidence.
2. Include deploy order only when a real dependency exists.
3. Include RabbitMQ, configuration, database/migration, feature-flag, rollback,
   and operational prerequisites only when supported by evidence.
4. Separate unresolved inputs from confirmed instructions; never invent a tag,
   queue, owner, test result, or rollback.
5. Keep QA execution/evidence outside this document.
6. Write one local document only when requested, required for a complex handoff,
   or needed by the release workflow's declared output.
7. Return its path and publication blockers.

Writing the draft does not authorize Confluence or Jira mutation.
