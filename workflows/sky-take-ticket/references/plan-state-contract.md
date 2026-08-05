# Plan-driven state contract

Apply this contract whenever `sky-take-ticket` receives an existing
`plan-*.md`, `--resume`, or `--close`. The state is workspace-relative and
portable; never persist an absolute path from the source plan or local machine.

## State location

Use exactly:

```text
spec/.implementer-state/<ticket>.json
```

When the plan has no ticket yet, use
`spec/.implementer-state/plan-<plan-slug>.json` until the ticket is known, then
rename the state record to the ticket key without losing history.

## Required state shape

```json
{
  "plan_path": "<workspace-relative path>",
  "plan_md5": "<md5 of the complete plan at parse time>",
  "ticket": "<TICKET or null>",
  "title": "<plan title>",
  "branch": "<type>/<TICKET>-<slug>",
  "repos": [
    {
      "component": "<component>",
      "repo": "<portable Git remote path or null>",
      "local_path": "<workspace-relative path or null>",
      "branch_created": false,
      "branch_exists_local": false,
      "branch_exists_remote": false
    }
  ],
  "groups": [
    {
      "id": "<sprint-1 | fase-1 | etapa-1>",
      "title": "<group title>",
      "type": "sprint | phase | stage",
      "status": "pending | in_progress | done",
      "steps": [
        {
          "id": "<original plan ID>",
          "title": "<step title>",
          "component": "<component>",
          "status": "pending | in_progress | done | blocked",
          "commit_sha": null,
          "files": ["<workspace-relative path>"],
          "deps": ["<original dependent step ID>"],
          "acceptance_criteria": ["<criterion>"],
          "block_reason": null
        }
      ]
    }
  ],
  "prerequisites": [
    {
      "id": "<original or stable generated ID>",
      "description": "<text>",
      "resolved": false,
      "blocks": "<plan scope>",
      "evidence": null
    }
  ],
  "started_at": "<ISO8601>",
  "updated_at": "<ISO8601>"
}
```

Do not remove required fields. Additional evidence fields are allowed only when
they do not rename or collapse the required state.

## Parse and reconciliation

1. Parse the complete plan before editing and preserve original group and step
   IDs, dependencies, prerequisites, files, and acceptance criteria.
2. Compute `plan_md5` over the exact plan bytes at parse time and persist the
   initial state before the first code mutation.
3. On `--resume`, load the state and compare the current digest:
   - same digest: reconcile each `done` step with current repository, commit,
     validation, and MR evidence, then continue from the first demonstrated
     pending step;
   - different digest: report the changed plan and require one explicit choice:
     merge, restart, or cancel;
   - merge: preserve a completed step only when the same step ID still exists
     and its recorded commit/files/acceptance evidence remains valid;
   - restart: replace parsed step state but never discard unrelated source
     changes or remote refs.
4. Update `status`, `commit_sha`, `block_reason`, prerequisite evidence, and
   `updated_at` after each demonstrated state transition. A note or stale state
   value alone never proves completion.
5. `--dry-run` may return the parsed scope without creating the state file when
   no cross-session handoff was requested. It never creates branches or edits
   source files.

## Closing artifact

On `--close`, write exactly:

```text
spec/impl-<ticket>.md
```

It must include, in this order:

1. ticket, plan path/digest, branch, and final state;
2. original plan step to repository/commit/MR traceability;
3. files changed and business outcome per step;
4. validation and acceptance-criterion evidence;
5. blocked/incomplete steps and exact reason;
6. QA setup, candidate identity, environment, fixtures, and rollback notes;
7. remaining release/Jira/remote actions not authorized by this workflow.

Never mark a blocked or unverified step complete to produce the closing
artifact. The implementation document is a QA/handoff artifact, never an MR
description.
