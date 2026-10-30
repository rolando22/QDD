---
name: sky-plan-tests
description: 'Generate a Sky QA test_plan.md from a feature spec or implementation plan. Use when the user asks for "generar test plan", "plan de QA", "TCs", "casos de prueba", backend curl plans, frontend browser plans, and --env local|qa|stage|prod.'
allowed-tools: Read, Write, Bash
---

# Plan Tests

## Reference Loading

Before generating the plan, read `templates/test-plan.md` completely. Also read
`references/test-plan-split-contract.md` completely. The template's heading order, TC
labels, environment markers, evidence conventions, and conditional sections are an exact output
contract. Read `dependencies.txt` when the plan delegates repository discovery or contract tracing.


Generate a standardized `test_plan.md` for Sky QA. Each TC must include ID, safety marker, preconditions/data setup, steps, expected result, evidence to capture, and either runnable automation or a manual execution note.

## Visual Evidence Planning Contract

This skill plans what must be tested and which real photo or video must be
captured; it does not execute tests, produce QA evidence, or prepare Jira
comments. `/sky-run-tests` owns execution, observed results, and local visual
evidence capture. `/sky-publish-qa-evidence` owns any explicitly approved Jira
evidence write and its live Jira DONE validation.

Prioritize one to three happy-path cases that validate the acceptance criteria
of the user stories affected by the ticket. Add an error or alternative case
only when that story directly adds or modifies that behavior (for example, a
new error feedback). Do not pad the plan with speculative edge cases, generic
regressions, or niche scenarios unrelated to those stories.

For every case intended to support promotion to STAGE, name the exact real
photo/video to capture during execution and the observable functional result it
must show. Builds, automated-test summaries, logs, tags, commit comparisons,
and verbal confirmations are useful diagnostics but never planned substitutes
for that visual evidence. For backend-only cases, identify an actual test
client or observable response surface to photograph/record. If none is known,
mark `evidencia visual pendiente de definir`; do not invent one.

Plan media that can be inserted visibly inside the Jira comment. The future
published `Evidencia` field will contain only inline image/video media; runtime
correlation, filenames, links, local paths, captions, and technical notes stay
in the local execution record. The exact publication and DONE contract belongs
to `/sky-publish-qa-evidence`.

## Invocation

- Argument hint: `<path-to-spec> [--tool browser|curl] [--env local|qa|stage|prod]`

```text
/sky-plan-tests <path-to-spec> [--tool browser|curl] [--env local|qa|stage|prod]
```

Defaults: infer `--tool` from the spec; default `--env qa`.

Examples:

```text
/sky-plan-tests docs/my-feature/spec.md
/sky-plan-tests docs/plan-backend.md --tool curl --env local
/sky-plan-tests docs/plan-backend.md --tool curl --env prod
```

## Tool Detection

Infer the test tool from the spec if `--tool` is missing:

| Signal | Tool |
| --- | --- |
| HTTP endpoint, no MFE/frontend | `curl` |
| NestJS, Express, microservice | `curl` |
| Vue, MFE, sessionStorage, browser flow | `browser` |
| Backend + frontend mixed | `browser`, but still include data setup |

When `curl` is inferred, say:

```text
Detected context: backend API. Generating test plan with curl scripts. Pass --tool browser to force frontend mode.
```

## Environment Policy

The selected `--env` controls available resources and conservatism.

| Resource | local | qa / stage | prod |
| --- | :---: | :---: | :---: |
| Database | docker exec + mongosh | environment credentials | not available |
| App logs | logs/all.log or docker logs | `sky-query-grafana` or `sky-inspect-k8s-workload`, selected by configured access | restricted |
| Own service chaos | docker stop/start | coordinate with infra | forbidden |
| External QA service chaos | mock/local interception | coordinate with infra | forbidden |
| Test data seed | allowed | isolated fixtures only | forbidden |

| Env | Data-changing TCs | Chaos TCs | Rule |
| --- | --- | --- | --- |
| local | allowed | allowed for own docker services | permissive |
| qa | allowed with isolated fixtures | coordinate | moderate |
| stage | only with confirmed fixtures | do not run | conservative |
| prod | do not run | forbidden | read-only only |

Security markers:

| Marker | Meaning | Runnable in |
| --- | --- | --- |
| `NO PROD` | Mutates data or needs DB seed | local, qa |
| `INFRA` | Requires stopping/modifying services | local, qa with coordination |
| `ALL` | Read-only and safe | local, qa, stage, prod |

In `--env prod`, `NO PROD` and `INFRA` cases must be generated as not executable / pending; do not omit them from the plan.

Classify every case by side-effect and authority:

| Effect class | Meaning | Planning rule |
| --- | --- | --- |
| `READ_ONLY` | observes UI/API/runtime/state without mutation | may be planned for any allowed environment |
| `LOCAL_MUTATION` | changes only an isolated local runtime | local only; include cleanup |
| `ISOLATED_FIXTURE` | creates/updates a uniquely scoped QA/Stage fixture | require fixture identity and cleanup |
| `SHARED_MUTATION` | changes shared environment state/config/infrastructure | mark approval/coordination required; never assume authority |
| `PAYMENT_OR_EXTERNAL_EFFECT` | triggers payment/provider/customer-facing external effect | record exact authorization and environment gate; an explicit QA/Stage test request with a supplied test instrument already satisfies payment authority and must not trigger a second confirmation |

The plan records authority; it never grants it. `sky-run-tests` verifies the selected case and
existing authority before a non-read-only effect, but does not re-prompt when the original request
already authorized that exact QA/Stage test.

## Input Spec Handling

Accept classic feature specs and block-based implementation plans. Extract:

- Epic/ticket key, feature name, target environment URL, main endpoints.
- Acceptance criteria.
- Error handling requirements.
- Non-functional requirements such as idempotency, atomicity, timeout.
- Dependencies between steps.
- Critical findings from real code.
- Persisted state (MongoDB/PostgreSQL) and external services.

If incomplete:

- Missing epic key: use `[EPIC-KEY PENDING]` and continue.
- Missing environment URL: use `[URL PENDING]` and add it to variables.
- Missing endpoint: inspect the available controller, DTO and gateway before
  asking. Resolve route, HTTP method, parameters, headers and response fields
  from source even when environment access is pending; leave only unresolved
  values pending and never invent a request contract.
- Unclear flows: infer and mark as `Inferred from spec - verify with team`.
- Empty/unreadable file: abort with `Error: could not read spec at <path>.`

## Process

1. Read the spec.
2. Detect `--tool` and `--env`.
3. Resolve the environment access profile.
4. Extract metadata and main flows. Derive numeric expectations from the actual
   contract: units, currency, passenger aggregation, range and denominator.
   Before substituting numbers, write the counted-item predicate and list each
   input it reads. In the existing Preconditions bullets, separate supplied
   facts from missing predicate inputs and state the denominator's range.
   One known flag does not establish another field used by the predicate.
   Substitute only when every required input is supported; otherwise keep a
   symbolic expected or an explicit condition on the missing facts. Distinct
   metrics may cover different ranges; a shared label is insufficient.
5. Add data setup when persisted state exists. Reused existing data stays
   read-only; plan cleanup only for data created by this run or explicitly
   authorized for removal, with exact ownership and identifiers.
   In the existing `Test Data Setup` section, name each fixture's creation,
   read-back, dependent cases, and cleanup action without adding a new output
   heading or table.
6. Add external dependency section when needed. In that existing section, name
   shared service/mock startup once and its teardown action.
7. Select only the functional areas directly affected by the implementation;
   do not mechanically generate every standard group.
8. Assign global sequential IDs: `TC-01`, `TC-02`, ...; never restart per group.
9. Assign safety marker: `ALL`, `NO PROD`, or `INFRA`.
10. Decide automation level by tool and environment.
11. For automatable/semi-automatable TCs, write ready-to-run browser or curl scripts.
12. Specify the real photo/video to capture for each promotion-relevant case.
13. Save the file next to the spec as `test_plan_[EPIC-KEY]_[feature-slug].md`; without epic key use `test_plan_[feature-slug].md`.
14. If the plan exceeds the splitter thresholds, run
    `scripts/split_test_plan.py <test-plan>` and use the generated manifest as
    the execution entry point. Never split a TC across files.
15. End by recommending `/sky-run-tests <path-to-test-plan-or-manifest>`.

## Standard TC Groups

These are a menu, not a mandatory checklist. Include only groups that verify
the ticket's changed path; the main happy path is the default priority.

Browser plans:

- Initialization and first access.
- Main happy path.
- UI events such as login, purchase, navigation.
- Backend/API behavior seen from the UI.
- Security: cookies, tokens, permissions.
- Validations and user-facing errors.

Curl/backend plans:

- Happy path.
- Alternative valid states.
- Idempotency.
- Atomicity/consistency under partial failure.
- Database side effects.
- Validation and error handling.
- Edge cases with optional/missing fields.
- Backward compatibility.

## Automation Criteria

Browser:

- Automatable: URL/method/status, cookie presence/value via CDP, screenshots.
- Semi-automatable: request/response body captured with network route before navigation, complex UI interaction.
- Manual: cookie attributes such as HttpOnly/Secure/SameSite, DevTools-only console inspection.

Curl:

| Verification | local | qa / stage | prod |
| --- | :---: | :---: | :---: |
| Status + response body | yes | yes | yes |
| DB state after call | docker exec | creds required | no |
| App logs | logs/all.log/docker logs | manual Loki/kubectl | restricted |
| Own service chaos | docker stop | coordinate | no |
| External QA service failure | mock/intercept | coordinate | no |

## Output Structure

Write the plan with the exact structure in `templates/test-plan.md`. Do not maintain a second
inline template. Preserve the current SkySkills headings, order, tables, safety
markers, environment profile, evidence conventions, test-data setup, external
dependencies, case summary, execution checklist, and environment variables.
Operational fixture/mock ownership and cleanup detail belongs inside the
existing `Test Data Setup` and `External Dependencies` sections; do not invent
additional template sections for it.

## Important Rules

- Use global sequential TC IDs.
- Browser scripts that need network bodies must register network routes before navigation.
- Curl plans must separate request examples from verification scripts.
- For local MongoDB, read container name and credentials from `docker-compose.yaml`.
- QA external services must not be stopped with docker; use mock/interception or unit tests.
- Manual TCs must name the exact tool per environment.
- Keep promotion-relevant cases focused on the affected user stories' happy path;
  include an error/edge case only when it is a direct acceptance criterion of
  that story.
- A generated plan is never evidence and must not claim a case/evidence is
  ready, `PASS`, certified, or complete.
- Do not generate Jira comment text. Route execution to `/sky-run-tests` and
  route any explicitly approved evidence publication and DONE validation to
  `/sky-publish-qa-evidence`.
- Final response must include the generated file path and recommend `/sky-run-tests`.
- Splitting is mechanical packaging only: preserve every TC byte-for-byte,
  maintain global TC order, and fail on duplicate or missing IDs.
