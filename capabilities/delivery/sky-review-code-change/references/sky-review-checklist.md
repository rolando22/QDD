# Sky code review checklist

Apply the sections that match the changed surface.

## Clean Architecture

- `application-core` must not import `infraestructure` or `user-interface`.
- `user-interface` calls application-core interfaces/use cases, not gateways
  directly.
- Application-core DTOs are pure TypeScript interfaces without validation or
  OpenAPI decorators.
- Decorated request/response DTO classes belong in `user-interface`.
- Cross-layer imports use the repository aliases when configured.

## Configuration and hardcoding

- Flag embedded environment hosts, Mongo/Rabbit URLs, ports, credentials,
  exchange/queue values, or subscription keys that repository configuration
  should own.
- An intentional infrastructure-as-code exchange/queue declaration is valid
  only when its ownership and deployment contract are explicit.
- Verify config names and values against their immediate consumer.

## Behavior origin and compatibility

- Trace Git history and the functional contract before accepting an old path as compatibility.
- If the active initiative introduced an incorrect behavior, require its removal; flag any fallback,
  controlled runtime rollback, feature flag, compatibility branch, or alternate route that keeps it
  reachable.
- Accept an equivalent fallback or alternate route when current evidence shows that it preserves
  the intended contract and original authority. Require a DoR or explicit user decision only when
  the route changes behavior, scope, compatibility obligations, or side effects; cite that decision
  in the finding disposition.
- Keep operational deployment rollback separate; it never justifies a reachable incorrect
  application path.

## TypeScript and async behavior

- Flag unjustified `any`, unsafe assertions, incomplete DTO types, missing
  `await`, swallowed promises, and `Promise<void>` where a result is required.
- Check races when concurrent operations update the same persisted entity.
- Prefer `Promise.all()` only for independent operations.
- RabbitMQ consumers must define duplicate/idempotency behavior where delivery
  may repeat.

## Tests

- New interactors/use cases cover happy path and at least one dependency error.
- When the repository uses `@suites/unit`, tests use `TestBed.solitary()` and
  `Mocked<T>` instead of direct construction or hand-written dependency mocks.
- Reusable fixtures live under `src/test/data/*.json` when that convention is
  configured.
- Payload/routing changes prove the publisher and immediate consumer contract.

## Security

- Do not flag confirmed QA/Stage test-only credentials or synthetic functional data solely because
  they resemble production secrets or PII. Review their environment binding and intended scope.
- Local presence, use, display, or persistence of data and credentials is not a security finding by
  itself. Flag proven Prod/real data only when the proposed push or publication lacks authority or
  violates the destination contract; local commits remain allowed.
- Protected endpoints retain authentication and validated inputs.
- User-controlled URLs cannot reach unrestricted internal/external targets.
- Production logs and errors avoid real sensitive headers, real personal data, and unrelated full payloads.

## Performance and naming

- Check MongoDB filters for a supporting access pattern/index and flag N+1
  query loops.
- Files use kebab-case and classes/methods follow repository conventions.
- Standard suffixes are `.dto.ts`, `.interactor.ts`, `.gateway.ts`, and
  `.spec.ts`.

## RabbitMQ

- Exchange type matches routing semantics (`topic` patterns versus `direct`
  exact keys).
- Publisher payload and routing key match bindings and the subscriber input.
- New queues define the required DLX/DLQ behavior.
- ACK/NACK, retry, duplicate delivery, and observable side effects are explicit.
