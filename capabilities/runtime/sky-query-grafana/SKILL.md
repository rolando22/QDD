---
name: sky-query-grafana
description: 'Read-only QA/TSTS/Stage log correlation in Sky Grafana, especially when Kubernetes logs or kubeconfig are unavailable. Use for a bounded service, UTC window, environment, and PNR/registryId/bookingId/request correlator.'
---

# Query Grafana Logs

## Boundary

Read application logs for QA, TSTS, or Stage at `https://grafana.skyairline.com/`.
This capability owns Grafana log evidence only. It does not claim pod health,
deployment image, database state, payment success, or a root cause from a quiet
query. Never use Prod data or mutate Grafana resources.

Before querying or reporting, read `references/query-recipes.md` and
`references/result-contract.md` completely. Preserve the exact result headings,
field labels, states, and order from the result contract. Load the data-authority
standard from `../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation.

## Input and access

Require an explicit QA, TSTS, or Stage environment, a service or bounded service
path, a UTC time window, and a stable correlator (PNR, registryId, bookingId,
request/trace ID, or a specific error signature). If the correlator is absent,
ask for it only when the service plus narrow window cannot identify a useful
read. Accept these inputs from the calling workflow or QA case without asking
again. Query only the requested environment. TSTS access or log coverage is not
required for a QA/Stage case and never blocks its independent execution or
diagnosis. Do not search an all-environment or unbounded log stream.

Check once for an already configured Grafana MCP/connector. Prefer it when its
read-only log tool can reach this Grafana instance through every applicable
access layer and scope the requested environment; a tool listing or login
redirect alone is not proof of access. If unavailable or unauthenticated,
continue immediately in an authorized browser and recommend the optional MCP
once when it would help repeated queries. Do not wait for installation or
configuration to finish an otherwise accessible browser investigation.

In the browser, use the existing corporate session. If Cloudflare Access appears
for the requested Grafana host, use its corporate Azure AD option when offered
and complete any subsequent Grafana login, then verify the final Grafana host
and a bounded read. Reuse an available SSO session; hand off an interactive
credential or MFA step to the user when required. Do not bypass Access, copy
browser cookies into the MCP, or request passwords or tokens in chat. The
example of another Access-protected site does not establish that Grafana
always presents this gate.

Do not assume a Grafana data source is Loki or that a label named
`environment`, `namespace`, or `app` exists: inspect the current data source and
labels first. Verify that the selected source/tenant and query filters identify
the requested environment before reading case data. An Access, Azure, or
Grafana login page alone does not prove log access.

## Query and interpretation

Follow `references/query-recipes.md`: select the verified environment source,
restrict the UTC window and service, query the exact correlator, then widen only
to the smallest neighboring hop or error family needed. Record source, query,
window, timezone, row limit, identifiers, timestamps, and representative lines.
Group repeated errors without dumping unrelated records.

For failed paid-PNR/booking cases, align Grafana entries with the payment HTTP
response and registry state. Distinguish a directly observed fraud rejection,
a booking-specific failure, and an environment-wide failure; label any
unsupported explanation as inference. A log line saying payment was sent or a
PNR exists does not prove settlement. When Kubernetes is unavailable, Grafana
can still establish application-log evidence; pod health and exact deployed
image remain unverified unless another read-only source proves them.

If access or environment isolation cannot be verified, return `NOT_EXECUTED`
with the exact missing prerequisite. If a valid bounded query has no matching
rows, return `NO_MATCH` for that query and keep the upstream/downstream hop
unverified. Never turn absence of logs into proof that the request did not occur.

## Optional MCP recommendation

The official Grafana MCP server may be installed separately when the team has
an approved read-only Grafana credential/auth route. If Cloudflare Access
protects the Grafana API, the MCP also needs an approved non-browser Access
route; a Grafana token alone or an existing browser SSO session does not supply
it. Configure read-only tools (`--disable-write` and a bounded Loki log limit
if Loki is verified); `query_loki_logs` is useful only when that source and its
permissions are present. Recommend this setup without blocking the current
browser path. Do not install an MCP, create a service account or Access token,
or persist credentials as part of this read-only capability.
