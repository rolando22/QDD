# Sky NestJS testing rules

## Required framework

When the repository uses `@suites/unit`, use `TestBed.solitary()` and
`Mocked<T>`. Do not instantiate interactors, controllers, subscribers, or other
classes with dependencies directly, and do not hand-roll dependency mocks when
the test bed can provide them.

```typescript
import { Mocked, TestBed } from '@suites/unit';
import * as testData from '@test/data/registry.json';

const { unit, unitRef } = await TestBed.solitary(
  CreateRegistryInteractor,
).compile();
const gateway = unitRef.get(RegistryGateway) as Mocked<RegistryGateway>;
```

## Layer rules

- `application-core` interactors: cover the happy path and at least one
  dependency-error path.
- Business guards: prove rejection and that the dependency was not called.
- `infraestructure` gateways: prove the Mongoose/HTTP call and mapped result.
- `user-interface` controllers: test request/response mapping when
  transformation logic exists; pure delegation needs only repository-required
  coverage.
- RabbitMQ subscribers: prove accepted payload, interactor mapping, error
  behavior, and consumer registration safety.

## Fixtures

Keep reusable fixtures under `src/test/data/*.json` and import through the
repository's test alias when configured. Avoid repeated magic strings across
layers.

## Contract tests

When repository A publishes an event consumed by repository B, keep a shared
example payload or equivalent producer fixture and prove the subscriber accepts
it. A consumer-required field missing from the publisher must fail in tests
before release.

For changed HTTP/event/persistence contracts, cover the immediate consumer and
observable mapping. Do not mark a producer-only test as complete contract
coverage.

## Minimum completion checklist

- Happy path covered.
- Dependency error covered.
- Business validation covered when guards exist.
- Null/undefined/empty-array edge cases covered when behavior distinguishes
  them.
- Fixtures stored under `src/test/data/*.json` when reusable.
- `Mocked<T>` used where the repository uses `@suites/unit`.
- RabbitMQ payload changes have a publisher/consumer contract test.

Meet the repository/CI coverage thresholds and required checks. If no numeric
threshold is declared, report it as undeclared. Reuse existing tests and add
only missing required behavior, concrete regression protection, or changed
contracts. Never lower an existing threshold or add unrelated cases to raise
coverage. Release, tag, and MR work alone do not justify new tests.

Prefer the repository's focused command. Common shapes are:

```bash
npm test -- --testPathPattern="create-registry.interactor"
npm test -- --coverage
```

Do not claim full coverage from an unexecuted or broader command that failed.
