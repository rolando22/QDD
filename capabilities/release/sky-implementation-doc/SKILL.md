---
name: sky-implementation-doc
description: 'Draft or refresh one living Sky implementation document for a Jira epic or a standalone ticket: what was built, in which repositories, and why, derived from its current tickets and their GitLab merge requests. Use when the user asks to document, summarize, or update the technical implementation history of an epic, feature, or isolated bug/task. Do not use to write deploy documents, release notes, QA evidence, postmortems, or to create Confluence/Jira records.'
---

# Implementation Document — Sky

## Objective

Maintain one durable technical history per epic or standalone ticket: which
tickets shipped, which repositories were touched, which merge requests
implemented each one, and why each change was made. This is an engineering
changelog, not a deploy handoff or a release announcement — those remain owned
by `sky-write-deploy-doc` and `sky-write-release-notes`.

## Owner

Own only the local implementation-document content for one epic or standalone
ticket. Publication to Confluence remains a separate, explicitly approved
step.

## Invocation

- Argument hint: `[--epic <EPIC-KEY> | --ticket <TICKET-KEY>]`

With no arguments, ask only for the epic or ticket key when it cannot be
inferred from the conversation. This capability always targets exactly one
root — one epic, or one standalone ticket with no epic parent — per run; never
merge multiple epics or unrelated standalone tickets into one document.

## Reference Loading

Read `references/implementation-document-contract.md` completely before
drafting or refreshing the document. Preserve its headings, section order,
tables, and conditional-section rules exactly.

Also read the first existing shared delivery standard:

1. source distribution: `../../../docs/standards/sky-delivery-destinations.md`;
2. flat installed runtime: `../_qdd-docs/standards/sky-delivery-destinations.md`.

Use its Jira browse base for every ticket link and its "Confluence
implementation documentation" entry to know where the published copy of this
document, if any, already lives.

## Step 1: Resolve The Existing Document

Before drafting, check whether a document for this exact epic or standalone
ticket already exists:

- a local path supplied by the user, or
- a Confluence page below the standard `Implementaciones Técnicas` parent
  whose title starts with the root key (the epic key, or the standalone
  ticket key).

When found, read it and treat it as the baseline to refresh rather than
starting blank. When nothing is found, this is a new document.

## Step 2: Read The Root Ticket And Its Current Children

Read the given key first to resolve what it actually is:

- **Epic**: read it and every current child ticket (stories, tasks, bugs).
  Record key, type, title, and status for each. The document label is
  `**Épica:**`.
- **Standalone ticket** (any issue type with no epic parent, e.g. an isolated
  bug or task): treat it as the document's sole ticket; there are no children
  to read. The document label is `**Ticket:**` instead of `**Épica:**`, and
  the `Estado` table has exactly the one row. Do not search for or invent a
  parent epic that does not exist.

Read only: this capability does not transition status or comment.

When refreshing an existing epic document, compare its previously listed
tickets against the current children. A previously listed ticket that no
longer resolves in Jira (deleted, or moved out of the epic) is retired: remove
it from `Estado` and `Qué se implementó`, and add one retirement note under
`Estado` using the exact wording from the reference. Its merge requests, if
already documented, remain in the global `Merge Requests` table — that table
records GitLab facts, not Jira membership. A standalone ticket's document has
no children and so nothing to retire from `Estado`; it is fully retired only
when the ticket itself no longer resolves.

## Step 3: Identify Repositories Involved

For each ticket, search its description/comments for GitLab repository
URLs/names, and search GitLab for merged and open merge requests whose title
or description mentions the ticket key — GitLab MCP first; when it lacks the
needed MR view, record that limitation and use authenticated API/CLI. Record
every distinct repository with its type (Backend, Microfrontend, etc.) and its
functional role in this specific implementation. Never invent a repository
from a business-component name alone.

## Step 4: Collect Merge Requests Per Ticket

For each ticket, collect every matching MR that actually implements or fixes
something for that ticket: number, URL, repository, original title, author,
current state, and merge date when merged. An open MR is `⚠️ PENDIENTE`, never
silently omitted or presented as merged.

Exclude an MR that only references the ticket key in passing without
implementing it — most commonly a release/version-bump/changelog MR that lists
several ticket keys in its description or commit list but whose actual diff is
release metadata (`CHANGELOG.md`, version files, lockfiles). Confirm exclusion
from the MR's diff/file list or its own description, not from the title alone;
when genuinely unsure whether an MR implements the ticket, keep it and note
the uncertainty in the handoff rather than silently dropping it.

## Step 5: Build The Rationale For Each MR

For each MR, write one short technical rationale bullet: what changed and why,
grounded strictly in the MR description, the linked ticket's
description/comments, or commit messages — never invented. When no such
evidence exists, keep only the MR title and date with no rationale bullet
rather than fabricate one. When refreshing, preserve the previously written
rationale for an unchanged MR verbatim; only revise it when new evidence
directly contradicts it.

## Step 6: Generate Or Refresh The Document

Render `references/implementation-document-contract.md` exactly. Update
`Última actualización` to the current date on every refresh. Keep confirmed
facts, inference, and missing evidence separate while gathering; the rendered
document itself carries only confirmed content plus explicitly marked pending
items (`⚠️ PENDIENTE`) and retirement notes.

## Step 7: Local Preview And Handoff

Write or update one local document at the user-supplied path or a root-key
slug path in the active workspace. Return its path, content preview, and
publication state using the exact final handoff from the reference.

Use `sky-publish-confluence-document` only after the user requests or approves
the exact content and destination — the standard destination is the
`Implementaciones Técnicas` parent from the shared delivery standard, one page
per epic or standalone ticket. Drafting or refreshing this document never
authorizes the Confluence write.
