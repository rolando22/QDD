# Portable execution preferences

Copy this template to `.sky-ai/preferences.md` in the target workspace on first use, after confirming the preference with the user.

```yaml
execution_mode: automatic
delivery_target: MR_READY
readiness_checkpoint: false
routine_intermediate_markdown: false
atlassian_mode: draft-only
jira_step_owner_account_id:
artifact_root: .sky-ai/work
manual_pause_points:
  - before_first_local_mutation
  - before_commit_or_remote_write
```

- Evaluate readiness internally. It never creates a pause by itself.
- Automatic mode continues across capabilities while the original request authorizes the scope.
- Manual mode pauses at most before the first local mutation and after consolidated validation, before the commit or first remote effect. It does not pause between read-only capabilities or create a document for each pause.
- Stop only for a material decision that cannot be inferred, an unauthorized irreversible action, or an indispensable missing prerequisite.
- Before reporting a blocker, exhaust safe in-scope alternatives available in the runtime. Named
  tools and recipes are defaults, not closed allowlists; propose an alternative only when it needs
  new authority or materially changes the outcome.
- Treat confirmed QA/Stage functional data and test-only credentials as non-production test data.
  Preserve them intact in screenshots, logs, reports, and exactly approved internal evidence; do
  not classify or censor them from field shape alone.
- An explicit request to persist an exact sensitive-looking value at an exact local target is final
  QDD authority. Warn once and honor it without inferring commit, push, or external publication.
- Do not create routine specs, plans, or intermediate Markdown files.
- If the workspace is a Git repository, keep `.sky-ai/` outside the candidate through `.git/info/exclude`. Do not version local preferences or artifacts.
- `sky-take-ticket` includes the source-branch push and real MR creation.
- Atlassian remains draft-only until the user approves the exact content and destination.
- For a Jira deploy Step, resolve the owner from the current Atlassian MCP
  identity first. If the MCP does not expose one unambiguous account, ask on the
  first execution and store only the selected `accountId` in this local,
  unversioned preferences file. Never ship a personal owner in QDD Sky.
- Resolve Jira Step project, parent, issue type, and required fields from the
  installed shared standard and verify them against current Atlassian metadata.
  Local preferences store only the confirmed owner account ID; they do not
  override organizational destinations.
- These preferences do not override user instructions or `AGENTS.md`.
