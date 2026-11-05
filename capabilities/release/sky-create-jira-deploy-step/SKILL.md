---
name: sky-create-jira-deploy-step
description: 'Draft, create, or narrowly refresh the standard Jira deploy Step containing only the ascending Historias list and the exact Repo/Tag/Changelog/Historias table, then link confirmed in-scope tickets through Jira Relates work. Use when a release needs a Paso regular, Paso Urgente, or Paso Hotfix in the configured Sky deploy project. Do not use for QA evidence, a complex deploy document, status transitions, or any Jira write without approval of the exact draft, related tickets, and destination.'
---

# Create Jira Deploy Step

## Owner

Own the standard Jira deploy Step artifact: resolved destination/owner,
covering summary, ascending `Historias:` list, one
Repo/Tag/Changelog/Historias table, initial `Backlog` invariant, exact approval,
write, read-back, and idempotent `Relates` links to confirmed in-scope tickets.
`sky-write-deploy-doc` owns complex deploy documents; QA capabilities own test
execution and evidence.

## Reference Loading

Read `references/jira-step-contract.md` completely before drafting, creating,
or updating a Step. Its draft envelope, description table, links, icons,
approval boundary, owner/config resolution, `Backlog` invariant, and final
report are mandatory. Its Related Work resolution, idempotency, and read-back
rules are also mandatory.

Also read the first existing shared standard relative to this package:

1. source distribution: `../../../docs/standards/sky-delivery-destinations.md`;
2. flat installed runtime: `../_qdd-docs/standards/sky-delivery-destinations.md`.

It owns the Jira site, project, default parent, supported issue types, and
`Criticidad` field/options. If it is missing, return `BLOCKED_CONFIG`.

## Configuration and identity gate

1. Load the configured project/default parent/type/field values from the shared
   standard, then use Atlassian MCP reads to verify them against current Jira
   metadata and discover the current account identity and initial workflow
   status.
2. Resolve the Step owner/assignee first from the unique identity exposed by
   Atlassian MCP. If the MCP identity is missing, does not map uniquely to a Jira
   account, or differs from an already configured owner, stop and ask on the
   first execution.
3. Persist a user-confirmed owner only in workspace-local configuration such as
   `<workspace>/.sky-ai/preferences.md` under
   `jira_step_owner_account_id`. Never write an account ID or personal name
   into this repository.
4. When the shared standard and current Jira metadata disagree, return
   `BLOCKED_STANDARD_DRIFT`. When owner or required live metadata cannot be
   resolved uniquely, return `BLOCKED_CONFIG`. Do not draft a guessed
   destination or attempt a write.

## Procedure

1. Require the vertical label, deploy classification, every story/bug key in
   scope, and the exact repository/tag set with the keys each tag carries.
   Map normal feature/story to `Paso regular`, an urgent non-hotfix deploy to
   `Paso Urgente`, and a production bug fix to `Paso Hotfix`. Verify each new row's current repository, tag URL, and
   changelog path at that tag before marking it green.
2. Read the target Jira configuration and any existing Step. Detect duplicates
   before proposing create.
3. Build `relatedTicketKeys` from keys explicitly named by the user and tickets
   confirmed by the release tag/changelog or release manifest. Apply the
   exclusions in the reference, sort the keys ascending, and read each key's
   Jira summary. Write one summary that covers every key, then render the
   exact local draft. The Jira description is only the contracted
   `Historias:` list and table; destination, summary, Related Work preview,
   and approval question stay outside it.
4. Obtain explicit approval for the exact summary, `Historias:` list, table,
   project, parent, issue type, owner, required fields, Related Work keys, and
   create/update intent. A general release, tag, MR, or Confluence approval does not
   authorize these Jira writes.
5. For `Paso regular`, create only when Jira metadata proves it will start in
   `Backlog`. Do not use a transition or follow-up status edit to force it. For
   urgent/hotfix Steps, preserve the currently configured initial workflow
   state and verify it by read-back; never transition it in this capability.
6. For a narrow refresh, change only approved table rows and the matching
   `Historias:` entries and summary. A new row is never yellow. Change an
   existing green row to yellow only when later work has made its tag stale
   and the approved reason is included.
7. Re-read the issue. Verify key, summary, description, parent, issue type,
   owner, required fields, and exact configured initial status. For a
   `Paso regular`, that status must be `Backlog`.
8. When `relatedTicketKeys` is non-empty, resolve the symmetric Jira link type
   `Relates`, skip existing links, create only the missing links, and re-read
   `issuelinks` to verify the final set. Attempt this after the status read even
   when the status itself is noncompliant; never change status as a workaround.
9. Return the reference's final report. If a regular Step was created in any
   status other than `Backlog`, report `BLOCKED_STATUS` and its actual status
   without modifying it.

## Boundaries

- Do not add MRs, QA cases/results/evidence, deploy order, dependencies,
  rollback, notes, Confluence links, or prose to the description. Tickets and
  changelogs appear only in the contracted `Historias:` list and table cells.
- Do not transition, relabel, comment on, or otherwise broaden the Jira
  mutation.
- Do not replace `Relates` links with another link type, description text,
  comments, remote links, or parent/child relationships.
- A draft is local output. Jira creation/update always requires approval of the
  exact rendered artifact, Related Work set, and destination.
