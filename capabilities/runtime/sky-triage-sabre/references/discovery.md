# SABRE discovery protocol

Use this protocol when the supplied service or error does not resolve the
provider-facing path.

## Repository discovery

1. Search the current workspace for SABRE/SWS/host signals, including
   `SabreSonic`, `LLSRQ`, `BinarySecurityToken`, provider URLs, session
   managers, SOAP clients, and known error codes.
2. Resolve missing candidates through `sky-find-gitlab-repo`; inspect remote
   code only through an available read-only GitLab source. Clone only through
   `sky-clone-gitlab-repo` when the user request authorizes a checkout.
3. Prioritize direct host integrations, then their immediate callers, session
   managers, parsers/mappers, and downstream business consumers.
4. For each candidate record repository/path, exact signal, provider-facing
   operation, config source, and evidence status. Persist repository and file
   paths relative to the declared workspace; never store its absolute path.
5. Write generated `repo-index.json`, `discovery-tasks.md`, and
   `error-catalog.json` under
   `<workspace>/.sky-ai/work/sky-triage-sabre/` by default. Packaged references
   are immutable seed resources.
6. Remote discovery requires one exact `--gitlab-group` or
   `SKY_GITLAB_GROUP_PATH`; do not assume an organization/group.

## Runtime confirmation

1. Correlate candidate signatures with the exact environment, UTC window,
   service, and stable identifiers.
2. Promote a candidate signature to confirmed only when runtime evidence
   reaches the same code/config path.
3. Keep unmatched signatures as candidates; do not use catalog confidence as
   proof of an incident cause.

## Priority queue

- `P0`: direct provider/SWS/host integrations for the observed operation.
- `P1`: missing repository or remote-code candidates that can close the path.
- `P2`: catalog enrichment from confirmed code and sanitized runtime signals.
- `P3`: documentation and follow-up checks.

When the user requests a reusable catalog, create one compact local artifact
with stable signature text, classification, likely services, quick checks,
evidence source, and `candidate | confirmed` status. Preserve case-relevant
confirmed QA/Stage test data, but omit unrelated payload fields and data proven
to belong to Prod or real people/customers. If a source line contains
`BinarySecurityToken`, the reusable catalog records only
`BinarySecurityToken: PRESENTE/REDACTED` by default. This compact-catalog choice
does not alter source evidence or prevent explicitly authorized exact local
persistence elsewhere.
