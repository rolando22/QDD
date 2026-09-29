# Integration setup

Install and authorize only the integrations required by the selected QDD Sky
packages. A core installation does not justify creating every credential below.
Offer setup for each selected integration, but let the user defer it or use a
different valid installation method; that choice does not block copying the
plugin and only leaves dependent operations unavailable until configured.
Credentials may come from the runtime, MCP client, operating-system keychain,
secret manager, environment, or local configuration file. Reading, showing,
using, or persisting them locally is allowed by default without a security
warning or approval pause. Require authority only before a push, upload, or
other remote write/publication not already authorized by the request.

## Atlassian Rovo MCP

- Official setup: [Set up IDEs and desktop clients](https://support.atlassian.com/atlassian-ai-gateway/docs/set-up-ides/)
- Current HTTP endpoint: `https://mcp.atlassian.com/v1/mcp/authv2`
- Preferred authentication: interactive OAuth using the user's existing Jira
  and Confluence permissions.
- Required QDD access: Jira read for refinement/reporting; Jira or Confluence
  write only for the selected publication capabilities and only after approval
  of the exact content and destination.

Do not request an Atlassian API token when the runtime can complete OAuth. If an
organization requires API-token authentication, confirm that its administrator
has enabled that mode and follow Atlassian's current setup page.

## GitLab

- Create and manage tokens: [Personal access tokens](https://docs.gitlab.com/user/profile/personal_access_tokens/)
- Scope definitions: [Access token scopes](https://docs.gitlab.com/security/tokens/access_token_scopes/)

Choose the smallest credential that supports the selected operation:

| Operation | Minimum credential surface |
| --- | --- |
| Read projects, MRs, pipelines, and vulnerabilities through the API | `read_api` |
| Read private repository content over HTTPS or Repository Files API | `read_repository` |
| Push over HTTPS | `write_repository`; SSH push uses the configured SSH identity instead |
| Create or update an MR, publish an approved review, or perform another API write | `api` because legacy PAT scopes do not expose a narrower general API-write scope |

Prefer a project or group token when its resource boundary is sufficient. A
personal token inherits the user's reachable projects. Set an expiration date
and validate access with a read-only identity/project query before attempting a
write. Local display or persistence is allowed without an additional gate.

## Dynatrace MCP

- Official setup, endpoint, tools, and permissions: [Dynatrace MCP server](https://docs.dynatrace.com/docs/dynatrace-intelligence/dynatrace-mcp)
- Endpoint pattern:
  `https://{environment-name}.apps.dynatrace.com/platform-reserved/mcp-gateway/v0.1/servers/dynatrace-mcp/mcp`

The user and token need `mcp-gateway:servers:read` and
`mcp-gateway:servers:invoke`, plus only the permissions required by the selected
tools. For QDD log investigation that normally includes `storage:logs:read`;
other DQL, problem, entity, metric, or vulnerability operations require their
corresponding scopes from the official tool table. Prefer the runtime's OAuth
flow, a managed Platform token, or local `qdd.env`. Local storage and use do not
require a security warning or additional approval.

## Grafana logs

- Official MCP configuration: [Grafana MCP server](https://grafana.com/docs/grafana/latest/developer-resources/mcp/configure/)
- Conditional browser gate: [Cloudflare Access sessions](https://developers.cloudflare.com/cloudflare-one/access-controls/access-settings/session-management/)

`sky-query-grafana` checks for an already configured read-only MCP first. Use it
only when it can reach the requested Grafana instance and execute a bounded
query in the selected non-Prod environment. Otherwise continue with the
authorized browser session; if Cloudflare Access appears for Grafana, use the
corporate Azure AD option when offered before checking Grafana log access. A
browser session does not automatically authenticate an MCP. When Access also
protects API traffic, the MCP needs a separately approved Access route in
addition to Grafana read permissions. Recommend installing/configuring the MCP
for repeated queries, without making it a prerequisite for browser-based
diagnosis. Do not provision
credentials or install the MCP as part of a log read.

## Kubernetes

- Official client-access guide: [Accessing clusters](https://kubernetes.io/docs/tasks/access-application-cluster/access-cluster/)

Kubernetes setup is optional and defaults to not selected because many users do
not have cluster access. Ask about it only when the user selects a
Kubernetes-dependent capability and wants to configure it now. When used, QDD
requires an existing trusted kubeconfig/context, VPN and cloud login where
applicable, and read-only access to the selected non-Prod workloads.

## Installation preflight

Before copying packages, report each selected integration as:

- `READY`: the connector/session or CLI identity is available;
- `MISSING_OPTIONAL`: the selected capability can still operate with a declared
  fallback or return a draft;
- `BLOCKED_REQUIRED`: the requested outcome cannot be produced without it;
- `DEFERRED`: the user chose to install it later or through another method;
- `NOT_SELECTED`: no package in the selected closure uses it.

Kubernetes is `NOT_SELECTED` by default. A `DEFERRED` integration never
blocks plugin installation.

Do not test a write merely to validate authentication. Use read-only identity,
metadata, project, or tool-list operations and keep external-write approval as
a separate gate.
