---
name: sky-trace-rabbitmq
description: 'Trace one RabbitMQ message route from publisher through exchange, routing/binding, queue, consumer, ACK/NACK, DLX/DLQ, and immediate side effect. Use when an event does not arrive, messages accumulate, routing changes, or a subscriber fails. Do not modify broker topology, replay messages, implement fixes, or expand into full incident diagnosis.'
---

# Trace RabbitMQ

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Trace one named message/event route using code, configuration, manifests, and available read-only
runtime evidence. End with the route and gaps.

## Procedure

1. Locate the publisher and exact emitted payload/value.
2. Resolve exchange type and routing key from current code/config.
3. Resolve every matching binding and queue.
4. Locate the immediate consumer and verify payload validation/mapping.
5. Record ACK/NACK/retry semantics.
6. Trace DLX/DLQ declaration and recovery consumer when relevant.
7. Identify the consumer's immediate persistence or externally observable side effect.
8. When runtime access exists, compare bindings, consumers, `messages_ready`, and
   `messages_unacknowledged` with the static route.

Do not call two paths redundant merely because they write the same collection. Side-effect parity
belongs to the wider contract trace.

## Output

Use `references/trace-contract.md`. Mark every hop `CONFIRMED`, `INFERRED`, `NOT_VERIFIED`, or
`CONTRADICTED`. A static match does not prove the binding is live, and queue absence before deploy is
not failure evidence.
