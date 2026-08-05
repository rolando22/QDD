---
name: sky-write-deploy-doc
description: 'Draft a local Sky deploy document for a complex or explicitly documented release. Use when the user requests the document or deploy risk requires a real handoff. Do not use to create Confluence pages, Jira records, documentation links, tags, or deployments.'
---

# Write Deploy Document

## Objective

Generate the complete local deploy document used for a complex release:
related issues, every deployable component/tag/ticket, and only the supported
operational sections. Publication and Jira linking remain separate owners.

## Owner

Own only the local deploy-document content. Do not create a routine document for
every release.

## Invocation

- Argument hint: `["<deploy-title>" --epic <KEY[,KEY]> --tasks <KEY[,KEY]> --qa <KEY>]`

With no arguments, gather the required data interactively from available Jira
reads and ask only for values that cannot be resolved. The explicit form is:

```text
/sky-write-deploy-doc "<deploy-title>" --epic <EPIC-KEY> --tasks <TASK-KEYS> --qa <QA-STEP-KEY>
```

Accept comma-separated keys or repeated values. Automatically read current
epic children; never require the caller to duplicate them in `--tasks`.

## Reference Loading

Read `references/deploy-document-contract.md` completely before drafting or
updating the document. Preserve its headings, section order, tables, Jira links,
and conditional-section rules. Omit an inapplicable optional section; never
replace the contracted document with a prose summary.

Also read the first existing shared delivery standard:

1. source distribution: `../../../docs/standards/sky-delivery-destinations.md`;
2. flat installed runtime: `../_qdd-docs/standards/sky-delivery-destinations.md`.

Use its Jira browse base for every ticket link.

## Step 1: Gather Information

Resolve or ask only for missing deploy title, main epic(s), standalone
tasks/bugs, existing QA Step, every component/repository with type/tag/ticket,
target environment, and evidence-backed operational dependencies. Never ask
again for facts available from current Jira/Git evidence.

## Step 2: Read Jira

Read each ticket. For every named epic, automatically read its current
children and keep standalone tasks/bugs separate. Read only: this capability
does not create the missing QA Step, change statuses, or write comments.

## Step 3: Generate The Document

Render `references/deploy-document-contract.md` exactly. Include deploy order
only for a real dependency and RabbitMQ only when the change modifies its
topology. Keep configuration, database/migration, feature-flag, rollback, and
operational details in their owning artifacts instead of extending this exact
format. Separate unresolved inputs from confirmed
instructions; never invent a tag, queue, owner, test result, or rollback.

Keep QA execution/results/visual evidence outside this document. A routine
repository/tag inventory uses `sky-create-jira-deploy-step`, not a full deploy
document.

## Step 4: Local Preview And Handoff

Write one local document only when requested or required for a complex handoff
involving messaging, multi-repository contract ordering, or another real
handoff need. Return its path, content preview, and
publication blockers using the exact final handoff from the reference.

Use `sky-publish-confluence-document` only after the user requests or approves
the exact content and destination. Use `sky-link-release-doc-in-jira` only for
an independently approved Jira ledger mutation.

Writing the draft does not authorize Confluence or Jira mutation.
