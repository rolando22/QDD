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
