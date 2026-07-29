# Contract-risk review

For every changed payload, field, enum, URL segment, routing key, persisted value,
configuration name, or shared state:

1. Locate the producer and exact emitted value.
2. Locate transport/routing configuration.
3. Locate the immediate consumer and its validation/mapping.
4. Confirm persistence representation.
5. Confirm the required observable side effect.
6. Inspect later consumers when the value is forwarded.
7. Require focused contract protection where feasible.

A rejected, unmapped, or differently interpreted value is a blocker. Static code
compatibility is not runtime delivery evidence.
