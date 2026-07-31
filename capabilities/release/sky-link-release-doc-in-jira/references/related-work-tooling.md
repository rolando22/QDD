# Jira Release Related Work tooling

## Tool order

1. Use Atlassian MCP for Jira reads, `fixVersion`, comments, Confluence, and
   Related Work when the connector exposes the required operation.
2. Use a single main-epic/owner-issue comment when the user selects the comment
   ledger.
3. For Jira Version Related Work when MCP lacks that operation, use the
   packaged helper relative to this capability:

   ```bash
   python3 scripts/jira-version-related-work.py \
     --site <site-resolved-from-current-Atlassian-context> \
     --auth-mode basic \
     --version-id <id> list
   python3 scripts/jira-version-related-work.py \
     --site <site-resolved-from-current-Atlassian-context> \
     --auth-mode basic \
     --version-id <id> add \
     --category "Implementación" --title "<title>" --url "<url>"
   ```

4. Use an authenticated browser only after explicit approval when neither MCP
   nor REST can complete the approved Related Work mutation.

An unavailable MCP operation is a tool-surface limitation. A REST `401` or
`403` is authentication/scope/project-permission evidence; report the exact
class without exposing response credentials.

## Authentication

The helper reads secrets only from the runtime environment.

The Jira destination is one explicit runtime input: pass exactly one of
`--site` or `--cloud-id`. If neither CLI value is supplied, configure exactly
one of `ATLASSIAN_SITE` or `ATLASSIAN_CLOUD_ID`. A CLI destination is never
overridden by environment state; ambiguous environment configuration blocks.
Resolve the selected value from the active Atlassian MCP identity/site or the
installed workspace configuration. The helper has no built-in tenant fallback.

- Atlassian Account API token: select `--auth-mode basic` (or
  `ATLASSIAN_AUTH_MODE=basic`) and provide only `ATLASSIAN_EMAIL` plus
  `ATLASSIAN_API_TOKEN`; authentication is Basic `email:token`.
- OAuth 2.0 3LO: select `--auth-mode bearer` (or
  `ATLASSIAN_AUTH_MODE=bearer`) and provide
  `ATLASSIAN_OAUTH_ACCESS_TOKEN` plus the cloud-ID destination.
- `ATLASSIAN_CLOUD_ID` routes Jira calls through
  `https://api.atlassian.com/ex/jira/<cloud-id>`.

The helper never infers auth mode from whichever token happens to exist and
does not fall back to `JIRA_*` aliases. Missing values block before any request.

Never print, persist, or ask the user to paste tokens into a document. Consume
and redact HTTP error response bodies because an intermediary may echo request
or identity data.

Read Related Work requires `read:jira-work` or
`read:project-version:jira`. Create/update requires `write:jira-work` or
`write:issue:jira`, plus the project permissions Jira requires for the Release.

## Duplicate and category rules

The helper lists existing Related Work first and skips a duplicate URL or title
unless `--allow-duplicate` was explicitly approved.

- Deploy docs, Jira Steps, rollout records: `Implementación`.
- Release summaries and supporting/design documents: `Support`.
- Communication material: the project's existing `Communication` or
  `Comunicación` spelling.
- Dashboards and monitors: `Analytics`.

After any write, list/re-read the Related Work and prove the expected category,
title, and URL before reporting `DONE`.
