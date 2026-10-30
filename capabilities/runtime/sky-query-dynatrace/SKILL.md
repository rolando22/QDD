---
name: sky-query-dynatrace
description: 'Generate Dynatrace DQL and operational triage for Sky PROD errors: SABRE, timeouts, 503/504, send-receipt-ms, subscribers, intermittent failures. Use when the user asks for "DQL", "buscar errores en Dynatrace", "trace_id", or PROD logs.'
---

# Query Dynatrace

## Reference Loading

Read `references/dql-recipes.md` and `references/query-output-contract.md` completely before
querying or reporting. Use the recipes as the canonical syntax source; substitute only the requested
service, window, trace, and content filters. Preserve the exact compact output headings, ordered
broad/specific cuts, and next cut.


## Dynatrace MCP

Use the Dynatrace integration available in the current runtime. Resolve tenant, authentication, and
tool availability from that integration or runtime configuration; never assume a personal config
file, installation path, tenant URL, or cached identity. If direct execution is unavailable, return
the exact DQL draft and mark it `NOT_EXECUTED`. Local token use, display, and persistence is allowed
without a security warning or approval pause. A push, upload, or remote publication retains its own
authority gate.

---

## Rules

- If the user requests PROD general, don't ask for PNR or environment.
- Don't use `-cert` examples unless the user explicitly asks for CERT.
- Start broad and narrow down: service/error family → trace_id → specific content.
- Distinguish warnings from missing data, functional service errors, incomplete SABRE responses, and signals of external intermittency.
- If the user brings a `trace_id`, give the full trace query first.
- For Sky Kubernetes logs in Dynatrace/Grail, filter services by `k8s.deployment.name` first. `dt.entity.service.name` is often null in these logs; only use it after a control query proves it is populated.

## Workflow

1. Extract from the request: service, time window, exact error text, `trace_id`, and whether scope is general PROD or a specific case.
2. Choose the first cut:
   - `trace_id` present → full trace.
   - service present → errors/warnings from the service.
   - shared session/auth symptom → cross-service signature ranking, then the
     bounded post-recovery cut only after an external recovery action.
   - SABRE/general intermittency → general SABRE + ranking by service.
   - network/timeouts → network error family.
3. Deliver 1-3 queries, not a long list. The goal is for the dev to paste them in order.
4. Below each query, explain what to look at and what conclusion it enables.
5. Close with the next cut: widen the window, drill into trace, compare services, or recommend `/sky-investigate-issue`. Stop after this bounded query/triage result.

## Validated DQL Syntax

- Use `fetch logs, from: now()-24h` for time windows.
- Use `matchesValue(k8s.deployment.name, "repo-*")` for Sky services in Kubernetes logs.
- If a service query returns zero unexpectedly, immediately run a control query by `k8s.deployment.name` before concluding no data. Do not keep narrowing on `dt.entity.service.name` when it is null.
- For levels: `loglevel == "ERROR" or loglevel == "FATAL"`; avoid `in [...]`.
- For time-based ranking use `summarize ..., by: {bin(timestamp, 30m)}` only if the field exists in the environment; if it fails, remove the bin and group by service/level.

## Quick Read

| Signal | Reading |
| --- | --- |
| Many services with timeout/503/504 against SABRE in the same window | Probable external intermittency or shared degradation |
| Single service with the same error repeated | Probable local bug, parsing or contract issue in that service |
| `Email not found in Sabre reservation response` | Warning of missing data; check if the reservation response doesn't include email or if the parser is looking at the wrong path |
| `ITINERARY REQUIRED TO COMPLETE TRANSACTION` | SABRE/incomplete reservation functional error; correlate with trace and previous request |
| Isolated WARN with no subsequent error | Don't treat as outage; check business impact before escalating |
