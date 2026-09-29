# Bounded Grafana log reads

1. Check once for a configured read-only Grafana MCP/connector that reaches the
   requested instance and can run the required bounded log query. Use it first
   when access and environment isolation work. If absent or blocked by login,
   recommend optional setup once and continue by browser in the same run. Do
   not infer that browser SSO authenticates the MCP.
2. Open `https://grafana.skyairline.com/` in an authorized browser session. If
   Cloudflare Access appears for this host, select its corporate Azure AD
   option when offered; continue through any Grafana login. Reuse an existing
   session, or hand off interactive credentials/MFA to the user. Confirm the
   final Grafana host, authenticated profile and log access. An Access/Azure
   login screen alone is not evidence that logs are accessible; do not bypass
   the gate.
3. In Explore or the configured log dashboard, inspect available data sources
   and the configured source/tenant for QA, TSTS, or Stage. Verify the environment
   selector and actual label names from the UI or current data-source
   configuration; do not assume Loki, a data-source UID, or Kubernetes label
   names.
4. Set an absolute UTC window around the failed action. Start with the request
   timestamp plus a small margin (for example, five minutes either side), a
   verified service selector, and an exact PNR, registryId, bookingId, trace ID,
   or request ID. Limit returned rows (initially at most 200) and record the
   query as executed. If the source is Loki, use its LogQL stream selector plus
   a line filter for the correlator; escape the correlator as a literal string.
5. If no match, verify the time zone, source, service routing and identifier,
   then widen once to a neighboring service or a bounded error signature.
   Record every scope change. Do not interpret an empty query as an absent
   booking or payment without independent evidence that relevant logs were
   ingested and the expected traffic occurred.
6. For payment diagnosis, align log timestamps and identifiers with the browser
   payment request/response and the registry payment read. A fraud code or
   booking exception must be present in the correlated source before assigning
   that class. If the same error affects unrelated reservations in the same
   window, investigate an environment issue before creating more fixtures.

When Kubernetes access is available, `sky-inspect-k8s-workload` still owns pod
health, restarts, events and image identity. This Grafana capability returns
application-log observations only. The official Grafana MCP is an optional
transport, not an installation prerequisite. It exposes `query_loki_logs` when
Loki is configured; constrain read permissions and output size.

Official references:

- https://grafana.com/docs/grafana/latest/developer-resources/mcp/reference/mcp-tools-table/
- https://grafana.com/docs/grafana/latest/developer-resources/mcp/configure/
- https://grafana.com/docs/grafana/latest/developer-resources/mcp/configure/command-line-flags/
- https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/
- https://grafana.com/docs/loki/latest/query/log_queries/
