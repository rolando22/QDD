# Bounded Grafana log reads

1. Open `https://grafana.skyairline.com/` in an authorized browser session and
   follow Azure SSO. Confirm the Grafana host after login. A redirect to Azure
   or a login screen alone is not evidence that logs are accessible.
2. In Explore, inspect available data sources and the configured source/tenant
   for QA, TSTS, or Stage. Verify the environment selector and actual label
   names from the UI or current data-source configuration; do not assume Loki,
   a data-source UID, or Kubernetes label names.
3. Set an absolute UTC window around the failed action. Start with the request
   timestamp plus a small margin (for example, five minutes either side), a
   verified service selector, and an exact PNR, registryId, bookingId, trace ID,
   or request ID. Limit returned rows (initially at most 200) and record the
   query as executed. If the source is Loki, use its LogQL stream selector plus
   a line filter for the correlator; escape the correlator as a literal string.
4. If no match, verify the time zone, source, service routing and identifier,
   then widen once to a neighboring service or a bounded error signature.
   Record every scope change. Do not interpret an empty query as an absent
   booking or payment without independent evidence that relevant logs were
   ingested and the expected traffic occurred.
5. For payment diagnosis, align log timestamps and identifiers with the browser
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
- https://grafana.com/docs/grafana/latest/developer-resources/mcp/configure/command-line-flags/
- https://grafana.com/docs/loki/latest/query/log_queries/
