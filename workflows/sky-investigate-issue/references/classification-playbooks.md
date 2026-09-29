# Investigation classification playbooks

Use these playbooks only after environment, time window, candidate identity,
and at least one stable correlator are known. They classify the next read-only
cut; they never authorize restart, replay, rollback, configuration change, or
code edit.

## P1 — Cross-cutting session or authentication dependency

Suspect this class when several unrelated services show the same session,
token, or authentication signature in the same time window and the affected
services do not share a new candidate change.

1. Use the `Cross-service session/auth signature` recipe from
   `sky-query-dynatrace` or the environment log capability to group the exact
   signature by deployment and time bucket.
2. Verify whether failures begin and recover together across services.
3. Inspect current authentication/session configuration and preserve relevant
   local values without a security warning, approval pause, or redaction.
4. Classify `ROOT_CAUSE_CONFIRMED` only when the shared dependency and temporal
   correlation are directly evidenced. Otherwise retain `CAUSE_LIKELY` and name
   the missing dependency-health proof.

The handoff identifies the shared owner and smallest recovery verification. If
a separately authorized operator performs recovery, run the `Post-recovery
session/auth check` recipe in a bounded window and verify both error cessation
and return of the affected business signal. An empty error query alone is not
proof when expected traffic is absent. This workflow does not restart the
dependency or change credentials.

## P2 — RabbitMQ consumer, binding, or recovery failure

Suspect this class when a visible flow remains pending after a publish, consumer
activity stops, messages accumulate, or DLQ evidence appears.

1. Use `sky-trace-rabbitmq` to prove publisher → exchange/routing → binding and
   queue → consumer → ACK/NACK/retry → DLX/DLQ → immediate business effect.
2. Use `sky-inspect-k8s-workload` for current non-PROD consumer state and the
   last correlated processing/error event. If Kubernetes logs are unavailable,
   use `sky-query-grafana` for that application-log event while leaving consumer
   pod health unverified.
3. Separate these outcomes: no live consumer, binding mismatch, poison message,
   retry exhaustion, downstream persistence failure, or missing runtime access.
4. A quiet log window alone does not prove a hung consumer; require expected
   traffic, queue depth/broker evidence, or a correlated publish.

The handoff may recommend a separately authorized restart or replay, but this
workflow never executes either operation.

## P3 — Candidate or deploy regression

Suspect this class when the first confirmed failure aligns with a deployed
candidate change.

1. Use `sky-verify-deployment` to establish exact expected and observed
   SHA/tag/image identity.
2. Compare the candidate with its proven previous baseline and inspect the
   changed flow/contract, not only the tag timestamp.
3. Correlate the first error with deployment completion and show whether the
   same scenario worked on the previous candidate.
4. A temporal coincidence, passing build, or tag ancestry alone is insufficient
   for `ROOT_CAUSE_CONFIRMED`.

Return the smallest fix-forward or rollback evidence needed. Do not execute a
rollback from investigation.

## Data and persistence symptom

When a duplicate, missing, or inconsistent document is observed, trace the
request/event/job that writes it, every writer of the same entity, downstream
consumers, persistence, and observable side effects before calling one path
redundant. Discover collection/schema names from current code or architecture
evidence; never infer them from the symptom. Database inspection is read-only
and uses the environment's approved credential source.

## Local code failure

For a failing local test or reproducible code path, establish expected versus
observed behavior, stack trace, introducing history when relevant, immediate
consumer contract, and a minimal failing case. Return this evidence to
`sky-take-ticket` or `sky-fix-qa-findings`; investigation does not implement the
fix or create the regression test itself.
