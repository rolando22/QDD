# Local validation policy

Select commands from repository configuration; never invent scripts.

## Minimum by change

| Change | Minimum gate |
|---|---|
| TypeScript logic | typecheck/build, related tests, lint check |
| Vue/UI | build/typecheck, component tests, focused local smoke |
| HTTP contract | producer and consumer tests plus contract assertion |
| RabbitMQ | publisher/consumer tests plus routing configuration inspection |
| Persistence | schema/mapping tests and migration or compatibility check |
| Documentation only | format/link checks that already exist |

Do not install dependencies, rewrite lockfiles, auto-fix, or run global workspace
commands unless the request explicitly includes them. Record missing tools as
`NOT_RUN`, not success.
