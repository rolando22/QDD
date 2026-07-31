---
name: sky-trace-rabbitmq
description: 'Trace RabbitMQ from publisher to exchange, bindings, queues, consumers, DLX/DLQ, and side effects. Use when the user asks for messaging issues, RabbitMQ changes, "trazá el flujo", "no llega el evento", or subscriber failures.'
---

# Trace RabbitMQ Message Flow

## Reference Loading

Read `references/trace-contract.md` completely before tracing. Preserve its exact producer,
exchange, binding, queue, consumer, retry, DLX/DLQ, persistence, side-effect, mismatch, certainty,
and missing-evidence fields. Consult the relative knowledge source first, then verify every claim
against current repository/config evidence.


Use native search tools (`Grep`, `Glob`, `Read`) first. They avoid extra permissions and are faster than broad shell searches.

## 1. Locate the Publisher

Search for publish/emit calls:

```text
Grep pattern: \.publish\(|\.emit\(
glob: *.ts
path: /Sky
output: content with lines
```

If needed, search also:

```text
amqpConnection\.publish|channel\.publish|this\.client\.emit
```

From the publisher, extract:

- Exchange name or config key.
- Routing key.
- Payload type/shape.
- Source repo/file/line.

## 2. Locate Exchange Declaration

Search the exchange name/config key in `/Sky`. Verify:

- Exchange type: `direct`, `topic`, `fanout`, or `headers`.
- For `topic`: `*` matches exactly one word, `#` matches zero or more.
- For `direct`: exact routing-key match.
- For `fanout`: routing key is ignored.
- Repo declaring the exchange.

## 3. Find Queue Bindings

Search by exchange and routing key. For each binding, verify:

- Binding key matches the publisher routing key.
- Queue name and declaring repo.
- Whether the same event intentionally reaches multiple queues.
- Whether another consumer already performs part of the business work.

Before adding a binding, check whether the flow already tickets, creates an order, updates registry, sends mail, or publishes another event elsewhere.

## 4. Locate Consumers

For each queue:

```text
Grep queue name in *.ts under /Sky
Grep @MessagePattern|@EventPattern|RabbitSubscribe in *.ts under /Sky
```

Read each consumer and verify:

- Payload type matches the publisher payload.
- Required fields really exist.
- Ack/nack behavior is clear.
- Business effect: status update, SABRE ticketing, order creation, downstream publish, HTTP call, email, audit, etc.
- Duplicate effects are identified before suggesting changes.

## 4.5. Validate Expected Architecture

Do not call the trace complete just because one binding does not match. Check the intended business route:

- Direct owner service vs intermediate subscriber.
- Partial processing in one service followed by another exchange.
- Recent rollback/decoupling commits that explain the route.
- Whether `stage`, `channel`, or another name is being mistaken for the real routing key.

If the dev questions the route, pause implementation and trace their alternative path first.

## 4.6. Compare Functional Contracts

If two routes end at the same queue, persistence use case, table, or collection, do not assume one is redundant. Trace after each use case:

- Events published after persistence.
- HTTP calls downstream.
- Consumers of those downstream routing keys.
- Business effects: receipts, ticketing, fulfillment, travel-bank, corporate registry, email, audit.

Before recommending deletion or suppression, answer:

1. Do both paths publish the same later events?
2. Do they reach the same consumers?
3. Do they have different side effects while writing the same entity?
4. Is the real fix deduplication/idempotency instead of removing a path?

## 5. Verify DLX/DLQ

Search:

```text
x-dead-letter|deadLetter|DLX|DLQ
```

Verify:

- Each queue has the expected `x-dead-letter-exchange`.
- The DLX exchange is declared, not only referenced.
- The DLQ has a consumer when business recovery requires one.

## Output

Use `references/trace-contract.md` as the only output format. Populate every hop with producer,
exchange/routing, binding, queue, consumer, state, ACK/NACK/retry behavior, DLX/DLQ, persistence,
immediate side effect, mismatch, confirmed evidence, inference, and missing evidence. Close with the
applicable next owner: `sky-plan-change`, `sky-investigate-issue`, or `sky-write-code-tests`.

## Common Signals

| Symptom | Likely cause |
| --- | --- |
| Message published but not processed | Binding key does not match routing key. |
| Consumer receives but fails silently | Payload type mismatch or missing field. |
| Messages accumulate in DLQ | Consumer fails in a loop; inspect logs. |
| `exchange not found` | DLX is referenced but not declared. |
| Fanout with routing keys | Wrong exchange type; likely needs topic/direct. |

Always end with the next recommended skill so the trace can become a fix, plan, or test.
