---
name: sky-trace-contract
description: 'Trace and verify a complete Sky cross-repo contract from producer through payload, routing, consumer, persistence, and observable side effect. Use for HTTP, RabbitMQ, shared data, URL, or multi-repo compatibility risk; do not implement fixes or claim unobserved runtime behavior.'
---

# Trace Contract

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Identify the input, producer, exact emitted value, and source evidence.
2. Trace transport and routing: HTTP path/schema, exchange/binding, import map,
   configuration, or equivalent.
3. Inspect the immediate consumer's validation, mapping, defaults, and rejection
   paths.
4. Continue through persistence and the required observable side effect.
5. Inspect later consumers when the changed value is forwarded.
6. Separate code/config proof from runtime evidence. A static match does not prove
   delivery.
7. Treat rejected, unmapped, or differently interpreted values as blockers.

Return the matrix in [references/contract-template.md](references/contract-template.md).

## Independent assurance

For a high-risk contractual or multi-repo change, invoke the packaged
`contract_trace_auditor` after the primary matrix and candidate diff are
complete. Pass only the trace, intended behavior, repositories, evidence and
open gaps. The auditor challenges the result; it does not repeat discovery.

If the runtime has no agent support, audit the same criteria inline. Absence of
the agent does not block the operation unless the user explicitly requested an
independent review. Keep the result in active context unless a real handoff
requires persistence.

Do not edit, publish, or invoke a workflow.
