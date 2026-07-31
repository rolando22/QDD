# RabbitMQ trace output contract

Preserve this exact heading order, labels, and table columns. Add confirmed
evidence to the existing fields; do not replace the standard envelope with a
second trace format.

```markdown
## RabbitMQ Flow: [flow name]

### Publisher
- Repo/File: `<repo/path:line or symbol>`
- Exchange: `<exchange>` (`<type>`)
- Routing key: `<key>`
- Payload: `<DTO or directly evidenced shape>`

### Exchange
- Declared in: `<repo/path:line or symbol>`
- Type: `<direct/topic/fanout/headers>`

### Bindings → Consumers
| Queue | Binding key | Consumer | Repo | Status |
| --- | --- | --- | --- | --- |
| `<queue>` | `<binding>` | `<handler>` | `<repo>` | `<OK / gap>` |

### DLX
| Queue | DLX exchange | DLQ consumer | Status |
| --- | --- | --- | --- |
| `<queue>` | `<dlx>` | `<yes / no / not verified>` | `<OK / gap>` |

### Findings
1. [Evidence-backed incompatibility or gap.]

### Suggested fixes
1. [Smallest contract-aligned correction; omit when no fix was requested.]

Recommended next skill:
- `/sky-plan-change` if publisher and consumer both change.
- `/sky-investigate-issue` if messages are currently failing.
- `/sky-write-code-tests` if publisher/consumer contract tests are missing.
```

For each reported value retain its exact evidence and certainty during the
trace. `Status: OK` requires compatible producer payload, exchange/routing,
binding/queue, consumer handler, ACK/NACK or retry behavior, DLX/DLQ behavior,
persistence, and immediate business side effect when they apply. Put a missing
or contradictory hop in `Findings`; never hide it by marking the row `OK`.

A static code match never proves the runtime binding is live. Do not infer a
payload field, consumer, persistence effect, or downstream action from a queue,
URL, or repository name. When current runtime evidence is unavailable, retain
the code/config conclusion and name the exact missing runtime proof in
`Findings`.
