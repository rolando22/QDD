# DQL recipes

## Full trace

```dql
fetch logs, from: now()-2h
| filter trace_id == "TRACE_ID"
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp asc
| limit 200
```

## Service control

```dql
fetch logs, from: now()-2h
| fieldsSummary k8s.deployment.name
```

## Error family

```dql
fetch logs, from: now()-2h
| filter contains(k8s.deployment.name, "SERVICE")
| filter loglevel == "ERROR" or loglevel == "FATAL"
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp desc
| limit 200
```

## Cross-service session/auth signature

Use this when unrelated deployments show a common session, token, or
authentication symptom. Replace `SIGNATURE` with the exact sanitized error
fragment when one is known; do not broaden it to every generic authorization
failure.

```dql
fetch logs, from: now()-30m
| filter loglevel == "ERROR" or loglevel == "FATAL"
| filter contains(content, "SIGNATURE")
| summarize events = count(), by: {k8s.deployment.name}
| sort events desc
```

When there is no exact signature yet, use this discovery cut and inspect the
returned content before classifying a shared dependency:

```dql
fetch logs, from: now()-30m
| filter loglevel == "ERROR" or loglevel == "FATAL"
| filter contains(content, "session")
    or contains(content, "Session")
    or contains(content, "token")
    or contains(content, "authentication")
| fields timestamp, k8s.deployment.name, content, trace_id
| sort timestamp desc
| limit 200
```

Several deployments in the same window support a shared session/auth
hypothesis only when their exact signature and dependency are compatible. Do
not label every service error as a Session Manager outage from keyword counts.

## Post-recovery session/auth check

Run only after a separately authorized operator reports recovery. Substitute
the affected deployment and exact signature, and keep the post-action window
bounded.

```dql
fetch logs, from: now()-10m
| filter contains(k8s.deployment.name, "SERVICE")
| filter loglevel == "ERROR" or loglevel == "FATAL"
| filter contains(content, "SIGNATURE")
| fields timestamp, k8s.deployment.name, content, trace_id
| sort timestamp desc
| limit 50
```

An empty result confirms only that the selected signature was not observed in
that deployment/window. Correlate it with expected traffic or a successful
business request before declaring recovery.

For an asynchronous consumer, use a positive activity cut as well:

```dql
fetch logs, from: now()-10m
| filter contains(k8s.deployment.name, "SUBSCRIBER")
| filter loglevel == "INFO"
| filter contains(content, "BUSINESS_CORRELATOR")
| fields timestamp, k8s.deployment.name, content, trace_id
| sort timestamp desc
| limit 50
```

## General SABRE/SWS family

```dql
fetch logs, from: now()-24h
| filter contains(content, "Sabre")
    or contains(content, "SABRE")
    or contains(content, "LLSRQ")
    or contains(content, "ITINERARY REQUIRED")
    or contains(content, "ERR.SSW.PRICING.UNABLE_TO_REPRICE")
    or contains(content, "Unable to reprice")
| filter loglevel == "ERROR"
    or loglevel == "WARN"
    or contains(content, "timeout")
    or contains(content, "503")
    or contains(content, "504")
    or contains(content, "ECONNRESET")
    or contains(content, "socket hang up")
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp desc
| limit 300
```

## SABRE/SWS ranking by service

```dql
fetch logs, from: now()-24h
| filter contains(content, "Sabre")
    or contains(content, "SABRE")
    or contains(content, "LLSRQ")
| filter loglevel == "ERROR"
    or loglevel == "WARN"
    or contains(content, "timeout")
    or contains(content, "503")
    or contains(content, "504")
    or contains(content, "ECONNRESET")
    or contains(content, "socket hang up")
| summarize events = count(), by: {k8s.deployment.name, loglevel}
| sort events desc
```

## Network and provider intermittency family

```dql
fetch logs, from: now()-24h
| filter contains(content, "timeout")
    or contains(content, "ETIMEDOUT")
    or contains(content, "ECONNRESET")
    or contains(content, "socket hang up")
    or contains(content, "503")
    or contains(content, "504")
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp desc
| limit 300
```

Interpretation rules:

- Correlated timeout/503/504 signals across several provider-facing services
  support possible shared/provider degradation; they do not prove it without
  matching destination and time evidence.
- Repetition in one service supports a local parser, contract, configuration,
  or retry hypothesis until another boundary is confirmed.
- `ITINERARY REQUIRED TO COMPLETE TRANSACTION` is a functional host response;
  inspect the prior reservation/request state.
- An isolated warning without a failed business effect is not an outage.

## WARN, DLX/DLQ, retry, and NACK family

```dql
fetch logs, from: now()-2h
| filter contains(k8s.deployment.name, "SERVICE")
| filter loglevel == "WARN"
    or loglevel == "ERROR"
    or loglevel == "FATAL"
    or contains(content, "DLX")
    or contains(content, "DLQ")
    or contains(content, "dead-letter")
    or contains(content, "retry")
    or contains(content, "redeliver")
    or contains(content, "NACK")
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp asc
| limit 500
```

## Correlator coverage across hops

Replace the correlator expression only after a control query proves the tenant
field names.

```dql
fetch logs, from: now()-2h
| filter trace_id == "TRACE_ID"
    or contains(content, "BUSINESS_CORRELATOR")
| fields timestamp, k8s.deployment.name, loglevel, content, trace_id
| sort timestamp asc
| limit 500
```

This timeline supports hop-by-hop annotation. Presence in two deployments is not
proof of publisher, consumer, ACK/NACK, persistence, or side effect; identify
each signal explicitly from the ordered rows.

## RabbitMQ metric discovery

Run this cut before trusting configured metric keys:

```dql
metrics from: now()-2h
| filter contains(metric.key, "rabbit")
| dedup metric.key
| sort metric.key asc
```

The current Sky tenant configuration resolves the queue fields to:

- `rabbitmq.queue.messages`;
- `rabbitmq.queue.messages_ready`;
- `rabbitmq.queue.messages_unacknowledged`;
- `rabbitmq.queue.consumers`;
- dimension ``dt.entity.rabbitmq:queue``.

## RabbitMQ queue metrics

```dql
timeseries {
  messages = avg(rabbitmq.queue.messages),
  messages_ready = avg(rabbitmq.queue.messages_ready),
  messages_unacknowledged = avg(rabbitmq.queue.messages_unacknowledged),
  consumers = avg(rabbitmq.queue.consumers)
}, by: {`dt.entity.rabbitmq:queue`}, interval: 1m, from: now()-2h
```

Interpret a growing `messages_ready` backlog only after confirming that the
topology is deployed and publishers target the queue. Sustained
`messages_unacknowledged` requires ACK/NACK/consumer correlation. A missing queue
before deployment is expected, not a failed flow.

Use current tenant schema as truth. A zero-result query is not evidence of absence until a broad
control query proves the fields and window are correct.
