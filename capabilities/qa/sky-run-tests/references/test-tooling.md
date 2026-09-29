# Portable QA tooling and orchestration

Discover tools from the current runtime and repository. Never assume a globally
installed binary, package owner, personal path, port, credential, or cluster.

| Need | Preferred surface | Portable fallback |
| --- | --- | --- |
| UI/network/screenshots | available browser connector or repository Playwright | manual browser steps marked pending |
| HTTP requests | repository test client or `curl` plus JSON parser | exact request draft, not executed |
| HTTP interception/mock | available interceptor such as `peekr`, repository mock server, or test framework | focused unit/contract mock at the external boundary |
| Database verification | approved DB connector/client using runtime-injected connection | read-only query draft |
| Non-Prod workload/logs | `sky-inspect-k8s-workload` for pod state; `sky-query-grafana` for bounded application logs when Kubernetes is unavailable or Grafana is configured | exact query/command draft |
| Local dependencies | repository-native compose/dev scripts | `BLOCKED` with missing service |

## HTTP interception

Use an interceptor only when the selected case explicitly requires a controlled
external response and the environment permits it.

1. Discover the configured upstream URL and exact route from current config.
2. Prefer route-specific rules. A host-wide response can invalidate unrelated
   calls and must be isolated to the case.
3. Record the rule, target, response, start/end time, and cases using it.
4. Verify teardown/read-back before reporting cleanup complete.
5. Never redirect QA/Stage/Prod traffic or change shared DNS/hosts without exact
   authorization.

## Parallel execution

- Independent read-only cases may execute concurrently.
- Cases sharing a fixture form one ordered chain.
- Infrastructure-mutating cases execute in a separate ordered round after
  approval and after read-only cases finish.
- Use stable case-based filenames (`BUG-TC-XX.md`, `TC-XX.md`) so executors do
  not race on a shared counter.
- `sky-run-tests` performs shared setup once, collects all ordered case results,
  attempts cleanup in reverse dependency order, and then produces the defect,
  regression, cleanup, and consolidated summary artifacts. Part executors never
  write shared reports or rerun shared setup.
