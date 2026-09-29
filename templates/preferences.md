# Portable execution preferences

Copy this template to `.sky-ai/preferences.md` in the target workspace on first use, after confirming the preference with the user.

```yaml
execution_mode: automatic
budget_mode: standard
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
- `budget_mode: low` prioritizes the minimal route to the requested result. An explicit
  per-request low-budget choice applies to that run without changing this file;
  `standard` remains the default. Load the installed `budget-mode.md` standard
  before skipping optional work. Budget mode does not change approval gates,
  exact output contracts, or required review and validation.
- Manual mode pauses at most before the first local mutation and after consolidated validation, before the commit or first remote effect. It does not pause between read-only capabilities or create a document for each pause.
- Stop only for a material decision that cannot be inferred, an unauthorized irreversible action, or an indispensable missing prerequisite.
- Before reporting a blocker, exhaust safe in-scope alternatives available in the runtime. Named
  tools and recipes are defaults, not closed allowlists; propose an alternative only when it needs
  new authority or materially changes the outcome.
- Treat Local, QA, and Stage functional data and test-only credentials as non-production test data.
  Preserve them intact in screenshots, logs, reports, and exactly approved internal evidence; do
  not classify or censor them from field shape alone.
- Allow local read, use, display, and persistence of required data and credentials by default,
  including local artifacts and commits, without a security warning, approval pause, or redaction.
  Require authority only when information will leave the machine through a push, upload, or other
  remote write/publication; never infer that authority from local work.
- Treat an explicit QA/Stage payment-test request as authority to enter and use the supplied test
  card, CVV, expiry, OTP, or other test instrument without a second warning or confirmation. Never
  route it to Prod or an unverified real-payment endpoint.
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
