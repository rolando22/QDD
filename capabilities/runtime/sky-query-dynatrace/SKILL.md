---
name: sky-query-dynatrace
description: 'Generate or execute focused Dynatrace DQL for logs, traces, service errors, and time-correlated runtime signals. Use when the user asks for DQL, Dynatrace evidence, a trace_id query, PROD logs, or an observability cut. Do not diagnose the entire incident, mutate monitoring configuration, or claim unexecuted queries returned evidence.'
---

# Query Dynatrace

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Return one to five ordered DQL cuts. Discover and use a read-only Dynatrace MCP first. When the
runtime has no Dynatrace MCP or it lacks DQL execution, record that limitation and use the configured
read-only API or authenticated browser. A runtime without an executable route receives paste-ready
queries marked `NOT_EXECUTED`. Never fabricate results.

## Operational configuration

Load runtime variables first, then `<workspace>/.sky-ai/qdd.env`. Use:

- `SKY_DYNATRACE_BASE_URL` and `SKY_DYNATRACE_LOGS_PATH`;
- `SKY_DYNATRACE_DEFAULT_WINDOW`;
- `SKY_DYNATRACE_K8S_DEPLOYMENT_FIELD`;
- the four `SKY_DYNATRACE_RABBIT_*_METRIC` values;
- `SKY_DYNATRACE_RABBIT_QUEUE_DIMENSION`.

Missing tenant or required schema values return `BLOCKED_CONFIG`. Authentication is supplied by the
MCP, runtime secret provider, API session, or authenticated browser and is never persisted.

## Inputs

- service/deployment or discovery keyword;
- time window;
- exact error/signature;
- trace ID or business correlator;
- environment and question to decide.

## Query Order

1. If a trace ID exists, start with the complete trace.
2. Otherwise discover the actual service field/value before narrowing.
3. Query the error/WARN/DLX/retry or behavior family.
4. When the question crosses asynchronous hops, add correlator coverage and queue
   `messages`, `messages_ready`, `messages_unacknowledged`, and `consumers` only after discovering
   the tenant's actual metric keys. Prefer the configured values after a live discovery query proves
   they still exist.

For Kubernetes/Grail logs, use the configured deployment field after a control query proves it is
populated.
Use `contains` for partial names; do not use wildcard strings with exact-match operators.

Read `references/dql-recipes.md` for generic shapes. Adapt fields to current observed schema.

## Output

For each query provide:

- DQL;
- `EXECUTED` or `NOT_EXECUTED`;
- whether execution was attempted and the redacted failure class when unavailable, denied, or
  timed out;
- integration used; for fallback, MCP status `UNAVAILABLE | INSUFFICIENT` and the exact missing
  capability;
- returned evidence when executed;
- what the result confirms or rules out;
- the next narrower cut.

Separate warnings, functional failures, missing optional data, and network/provider signals.
`EXECUTED` requires a usable query result; an unavailable tool, authentication failure, denial, or
timeout before results remains `NOT_EXECUTED`. Query text and configured tenant values are not
evidence until execution succeeds.

A missing queue or empty metric row before topology deployment is not failure evidence. After
deployment, a queue row alone still does not prove delivery or loss: correlate publisher, binding,
consumer, ACK/NACK, and side effect. If the tenant does not expose broker metrics, end with a bounded
handoff recommending direct `sky-trace-rabbitmq`; do not invoke it or expand into an incident
workflow.
