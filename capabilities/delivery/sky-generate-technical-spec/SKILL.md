---
name: sky-generate-technical-spec
description: 'Transform a business brief, DOR, meeting notes, email, feature description, or mixed requirements document into a scoped technical specification. Use when the user asks what must be built or needs an implementation-ready spec. Do not invent requirements, plan file-level implementation, modify Jira/Confluence, or implement code.'
---

# Generate Technical Spec

## Owner

Own requirements extraction, scope separation, ambiguity detection, actors,
functional and non-functional requirements, business flows, data concepts,
integrations, acceptance criteria, and complexity. `sky-plan-change` owns the
repository/file implementation roadmap.

## Reference Loading

Read `templates/technical-spec.md` completely before drafting. Preserve its
title, numbered sections, order, field labels, and priority vocabulary.

## Procedure

1. Read every supplied source completely and identify its provenance.
2. Separate current-development requirements from existing behavior, context,
   prior work, and explicitly future phases.
3. When the source leaves that boundary materially ambiguous, present the
   extracted scope items and ask which belong to the current development before
   finalizing the specification. Do not create a routine pause when the user
   already supplied an explicit scope.
4. Record contradictions and missing decisions as open questions instead of
   resolving them silently.
5. Express functional requirements as measurable system capabilities and mark
   each `MUST`, `SHOULD`, or `NICE TO HAVE` only when the source supports that
   priority. Put an unsupported priority in `Puntos Abiertos y Preguntas`
   instead of extending the template vocabulary.
6. Keep business entities separate from inferred storage schemas. Name an API,
   event, collection, repository, or technology only when supplied or directly
   evidenced. For every evidenced persistence change, state schema, index,
   migration, backfill, compatibility, rollback, and data-volume impact; use
   `No aplica` with a reason when an item is intentionally absent.
7. When the supplied source names Jira issues, Confluence pages, or documented
   repositories, read those sources when access exists. Consult
   `sky-consult-knowledge-source` for the embedded architecture tree before
   broad code exploration. These are read-only context operations.
8. Write verifiable acceptance criteria and a justified complexity assessment.
9. Include code only when a supplied concrete delta or an exact contract excerpt
   is necessary to remove ambiguity. Represent it as a unified diff with
   `--- a/<path>`, `+++ b/<path>`, hunks, and at most three unchanged context
   lines. Never invent a path, surrounding code, or a full replacement file.
10. Return the exact technical-spec template and save it as
   `specs/spec-<DOR-title>.md` in the target workspace. If that path already
   exists, show the collision and require the user to choose update or a new
   name; never overwrite silently.

## Boundaries

- Do not write to Jira, Confluence, Google Docs, or another remote system.
- Do not create branches, inspect unrelated repositories, or implement.
- Do not turn an assumption into a requirement or a future idea into current
  scope.
- Omit personal paths, owners, tenants, and credentials by default. If the user explicitly requests
  an exact sensitive value in this exact local specification, warn once and honor that scope without
  inferring remote publication.
- An illustrative code block without unified-diff form is not allowed. If the
  source does not prove an exact diff, describe the required behavior instead.
