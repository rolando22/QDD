---
name: sky-run-tests
description: 'Execute selected QA cases from a generated test_plan.md, verified split-plan manifest, or workflow-provided execution envelope with browser/playwright or curl/bash. Respect environment restrictions and never assess or publish evidence.'
allowed-tools: Read, Write, Bash, Skill
---

# Run Tests

## Reference Loading

Before execution, read `references/manifest-execution.md`, `references/result-contract.md`, `references/test-tooling.md`,
`templates/browser-result.md`, `templates/curl-result.md`, `templates/qa-summary.md`,
`templates/bug-report.md`, `templates/regression-report.md`, `templates/rollback-report.md`, and
`references/composed-execution-envelope.md`
completely. Use the case template matching the tool, use the bug template only
for a demonstrated `FAIL`, and always use the regression, rollback, and summary
templates. Preserve their headings, order, evidence fields, status vocabulary,
and conditional sections exactly.

Load the data-authority standard from the first path that exists:
`../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. It governs
Local/QA/Stage captures, artifacts, test credentials, and local persistence
throughout this capability.

Load the concrete recipe matching the selected case before execution:

- browser/Playwright: `references/browser-recipes.md`;
- approved HTTP capture/mock: `references/http-interception-recipes.md`;
- non-PROD Kubernetes workload/log correlation: compose
  `sky-inspect-k8s-workload` through the owning workflow and consume its exact
  runtime result;
- non-PROD Grafana log correlation: compose `sky-query-grafana` through the
  owning workflow when Kubernetes logs are unavailable or Grafana is the
  configured application-log source;
- MongoDB verification: `references/mongodb-recipes.md`.

Each recipe uses explicit runtime/workspace configuration and placeholders; it
never overrides the plan with a hardcoded host, context, credential, or path.


Execute TCs from `test_plan.md`, a verified `manifest.md`, or the exact in-context
envelope supplied by `sky-verify-change`, and write one result file per case
under the declared results root. Do not modify the original plan, manifest,
part files, or composed envelope.

This capability stops after local execution records, rollback/cleanup records,
and the consolidated QA summary. It never assesses evidence sufficiency, writes
or corrects Jira evidence, or applies the Jira publication contract. Those are
separate operations owned by `sky-assess-qa-evidence` and
`sky-publish-qa-evidence` and are orchestrated by `sky-verify-change`.

For QA evidence that supports passing a development to STAGE, execute the
cases directly tied to the affected user stories first. QA evidence exists only
when every reported case has a real photo or video of the executed test and its
observed result. A test may have an execution status such as `PASS`, but that
status is not evidence and must never be presented as evidence readiness. A
build, automated test, tag, commit comparison, or verbal confirmation never
substitutes for visual evidence. Any later publication belongs only to
`sky-publish-qa-evidence` and requires its exact target and authority gate.

For a backend-only QA/STAGE case with no user-visible functional screen, a real
screenshot/video of the relevant **QA/STAGE** application log or MongoDB
Compass record is valid visual evidence when it directly shows the executed
entity, observable result, environment and correlation timestamp. It must not
be a local-runtime log, a local database, a synthetic fixture, a test summary,
or a screenshot of source code/automation. Treat this as the observable surface
for that backend case, not as a generic exception for frontend cases.

## QA/STAGE multi-source investigation

When a functional QA or STAGE case needs diagnosis or correlation, use all
available read-only surfaces instead of blocking on just one:

1. Execute/inspect the **frontend** flow and capture the user-visible result.
2. Give the owning workflow the stable correlator and UTC window required for
   `sky-inspect-k8s-workload` or `sky-query-grafana`; consume the returned runtime
   observation instead of issuing a duplicate log query from this capability.
3. Inspect the associated persisted record in **MongoDB Compass** through the
   QA/STAGE connection, read-only, when access is available.

Correlate surfaces by identifier and timestamp; do not infer a match from a
similar-looking record. If Kubernetes access is blocked, ask the owning workflow
for a bounded Grafana log read. Application-log evidence may complete the log
correlation, but pod health and deployed image remain pending unless separately
proved. Continue independent frontend or Compass observations. Do not mutate
test data through Compass.

Frontend photo/video remains the publishable evidence for frontend cases. For
backend-only cases with no such screen, the valid QA/STAGE log or Compass
capture described above is the publishable visual evidence. Logs and Compass
from local or an unrelated environment never qualify.

Only when the page shows a processing/pending transition, or the flow contract
is asynchronous, do not take final evidence immediately after the submit click.
Keep the real QA/STAGE page open for a flow-appropriate observation window and
capture the terminal UI state: confirmation, pending state, or user-visible
error. A native DeUna card form is not asynchronous merely because it is an
external provider: an immediate validation modal is already its observed
terminal result. If the test instrument is rejected, retain that error as an
execution finding; do not label the intended business case as observed and do
not repeat identical payments without a changed, authorized test input.

## Invocation

- Argument hint: `<path-to-test-plan-or-manifest> [--tool agent-browser|playwright|curl]`

```text
/sky-run-tests <path-to-test-plan-or-manifest> [--tool agent-browser|playwright|curl]
```

## 1. Detect Tool

If `--tool` is passed, use it. Otherwise read `Tool:` from the authoritative
source plan. Accept legacy `**Herramienta:**` only as an input alias; never
rewrite the current SkySkills template to produce it. For a manifest input,
run the resolver gate in section 2 first to identify that source; do not read a
part as the authority.

```text
curl    -> curl/bash mode
browser -> browser mode
missing -> browser mode
```

Browser discovery order:

1. Use the browser integration exposed by the current runtime.
2. Otherwise use the repository's configured Playwright/browser test runner.
3. Otherwise follow the manual-browser fallback in `references/test-tooling.md` and mark the visual
   step pending; use `curl` only for a plan whose contract permits HTTP-only execution.

Curl mode requires:

```bash
which curl && which jq
```

`curl` missing is fatal. `jq` missing is a warning because some verification scripts may fail.

## 2. Resolve Execution Input and Prepare Results

For a file input, execute this before reading environment values or running
setup:

```text
python3 scripts/resolve_test_plan.py <path-to-test-plan-or-manifest>
```

Treat any non-zero exit as fatal and stop before executing a tool, mock,
fixture, or TC. For a manifest, the resolver verifies the authoritative source
SHA-256, every part SHA-256, ordered filenames, contiguous TC ranges, counts,
and exact part content. Use `source` for shared plan metadata and execute only
the ordered paths returned in `execution_files`. Never execute a part that is
not returned by the resolver and never rebuild or repair a stale manifest
during execution.

For a composed input from `sky-verify-change` or `sky-create-test-pnr`, read
`references/composed-execution-envelope.md` and validate every required field.
Do not call the file resolver or create a synthetic `test_plan.md`. The envelope
is valid only when it identifies the candidate or synthetic paid-PNR fixture, environment, selected cases,
observable results, safety/side-effect class, tool, results root, and evidence
requirement. Missing material fields block the affected cases before setup.

Read the authoritative source plan or composed envelope and extract:

- `Environment:`: `local`, `qa`, `tsts`, `stage`, `prod`.
- `Risk level:`: risk/conservatism level.
- `Tool:`: `browser` or `curl`.
- Each TC: ID, description, group, safety marker, automation level, preconditions, script, manual steps.

For `stage` or `prod`, identify restricted cases (`NO PROD`, `INFRA`, or emoji equivalents). Record
the omitted IDs and generate their pending result files without a routine
confirmation when the enclosing verification already authorized the run.

If the input has environment variables, validate and list the required names
before running curl scripts, especially `BASE_URL`, `MONGO_*`, fixture IDs, and
credential placeholders. Pause only for a missing material value or a shared or
external mutation not covered by the original authority; never ask a routine
readiness question in automatic mode.

Create:

```text
<declared-results-root>/
<declared-results-root>/screenshots/   # browser only
```

For a file input, the declared results root is `<plan-dir>/results/`. For a
composed envelope, use its workspace-relative `results_root`.

Announce totals: found, executable, omitted by env, manual.

For computed expectations, confirm their units, aggregation and range against
the producing/consuming contract before execution, including the numerator
inclusion predicate and null/unknown states. Verify any named data precondition;
if it is unresolved, keep the affected numeric assertion pending. A proven test-definition
error is not an application defect: preserve the original expectation and its
authoritative correction, without rewriting the source plan or tuning the
expected value merely to the observed result.

Keep reused existing data read-only. Cleanup may remove only data created by
this run or explicitly authorized for removal; verify its owner and exact
identifiers before executing cleanup, even when a plan proposes it.

## Shared Execution Setup, Mocks, and Fixtures

Compile one shared Execution Setup from the source plan or composed envelope's existing
`Environment Profile`, `Test Data Setup`, `External Dependencies`, `Agent
Capabilities`, and `Environment Variables` sections. Execute it exactly once
for the complete run, before the first execution file. A split part repeats the
preamble only for standalone readability; it never authorizes rerunning shared
setup.

1. Check tool/surface availability and required environment variables.
2. Start only missing repository-local services explicitly named by the plan.
3. Install each approved mock/interception rule once and record its exact owner,
   target, start time, cases, and teardown action.
4. Create each authorized fixture once, then read it back before any dependent
   case. Record its case correlator, dependent cases, authority, and
   cleanup action.
5. Keep one cleanup ledger for every service, rule, fixture, and shared state
   touched by this run. The ledger feeds `results/rollback-report.md`.

Do not perform a `SHARED_MUTATION` or `PAYMENT_OR_EXTERNAL_EFFECT` without the
exact authority required by the plan. The original user request satisfies this
when it explicitly names the QA/Stage payment test or asks to use the supplied
test instrument; do not pause or ask again. If setup or fixture verification fails,
mark only dependent cases `BLOCKED`, cite the missing prerequisite, continue
independent safe cases, and still run final cleanup.

## 3. Execute in Order

Automatable TCs:

1. Traverse `execution_files` in resolver order and preserve TC order within
   each file.
2. Announce `Running TC-XX - [description]`.
3. Run the plan script with the selected tool.
4. Capture evidence.
5. On unexpected error, mark `ERROR` and continue.

Semi-automatable TCs:

- Run executable parts.
- If at least one criterion is verified, mark `OBSERVATION` with pending items.
- If nothing can be verified, mark `PENDING MANUAL`.

Manual TCs:

- Do not execute.
- Create a result file with `PENDING MANUAL` and copy manual instructions.

Dependencies:

- Preserve state between dependent TCs.
- If a prerequisite TC failed, mark the dependent TC as `BLOCKED` and cite the dependency.

## 4. Result File Contract

Write `results/TC-XX.md`. Keep Spanish field labels because generated test plans and report parsing expect them. Record both `Estado general` (detailed Sky) and `Estado de ejecución QDD` using the exact mapping in `references/result-contract.md`.

Browser result shape:

```markdown
# TC-XX - [Descripción]

**Épica:** [EPIC-KEY]
**Fecha de ejecución:** [YYYY-MM-DD]
**Ambiente:** [URL]
**Ejecutado por:** agente ([tool])
**Estado general:** [PASS / FAIL / OBSERVATION / PENDING MANUAL / BLOCKED / ERROR]
**Estado de ejecución QDD:** [PASS / FAIL / BLOCKED / NOT_RUN]
**Evidencia Jira:** [NO SOLICITADA / PENDIENTE / DONE]

## Precondiciones
[copy]

## Evidencia de red
- Relevant requests: URL, method, status.
- Request body if captured; otherwise pending DevTools check.
- Response body if captured; otherwise pending DevTools check.

## Evidencia de cookie
- `document.cookie` output.
- Browser cookie store for the frontend domain.

## Screenshots
Screenshot path: `screenshots/tcXX_description.png`

## Criterios de aceptación
| Criterio | Esperado | Resultado | Estado |
| --- | --- | --- | --- |

## Observaciones
[bugs, unexpected behavior, pending manual checks]

## Conclusión
[1-2 sentence result]
```

Curl result shape:

````markdown
# TC-XX - [Descripción]

**Épica:** [EPIC-KEY]
**Fecha de ejecución:** [YYYY-MM-DD]
**Ambiente:** [BASE_URL]
**Ejecutado por:** agente (curl/bash)
**Estado general:** [PASS / FAIL / OBSERVATION / PENDING MANUAL / BLOCKED / ERROR]
**Estado de ejecución QDD:** [PASS / FAIL / BLOCKED / NOT_RUN]
**Evidencia Jira:** [NO SOLICITADA / PENDIENTE / DONE]

## Precondiciones
[copy and state whether DB fixtures were confirmed]

## Respuesta HTTP
Status code: [actual] [expected]

```json
[response body pretty-printed with jq when possible]
```

## Verificaciones del script
| Verificación | Esperado | Resultado | Estado |
| --- | --- | --- | --- |

## Estado en base de datos
[DB evidence, or pending mongosh query if not executable]

## Logs
[log evidence, or pending Loki/kubectl/docker command]

## Criterios de aceptación
| Criterio | Esperado | Resultado | Estado |
| --- | --- | --- | --- |

## Observaciones
[bugs, unexpected behavior, pending manual checks]

## Conclusión
[1-2 sentence result]
````

## Evidence Rules

- Browser screenshots go in `results/screenshots/tcXX_<description>.png`.
- Preserve confirmed QA/Stage functional test data intact in screenshots,
  video, logs, and result artifacts. Do not blur, crop, replace, redact, or
  downgrade evidence solely because synthetic identity/contact fields,
  business identifiers, amounts, documented test instruments, test-only
  credentials, or case-relevant payload fields resemble sensitive data.
- If data proves a Prod/real-customer origin or its origin is uncertain,
  preserve the local artifact and record the environment contradiction or
  uncertainty instead of silently censoring it.
- Curl mode documents Bash output for diagnostics, but it cannot produce
  qualifying visual QA evidence without a separate real photo or video showing the
  executed test and its observable functional result. For a backend-only
  QA/STAGE case, that may be a real capture returned by the Kubernetes owner or
  a Compass record under the backend-only rule above.
- If browser tooling differs from agent-browser, adapt commands but preserve the logical flow.
- If env vars are missing, inspect equivalent authorized local/runtime sources first. Ask only for
  the material value or source still missing after those alternatives; do not invent credentials or
  URLs.
- Do not execute prod-unsafe cases.
- For each case with real visual evidence, add this compact block to the result
  file and final handoff as a local preparation record. Do not generate this
  block with a placeholder and do not paste its local path into Jira:

  ```markdown
  **Escenario:** [caso ejecutado]
  **Pasos:** 1. [paso] → 2. [paso] → 3. [paso]
  **Resultado:** [resultado observado]
  **Evidencia:** [ruta a la foto o video real capturado]
  ```

- Before closing execution, verify that every referenced local photo/video exists
  and record what executed test and observed result it shows. A screenshot of a
  build, automated-test summary, local log, tag, commit comparison, or written
  confirmation does not satisfy this check. A QA/STAGE log or Compass capture
  qualifies only for a backend-only case under the rule above.
- When logs or MongoDB Compass were used to correlate a QA/STAGE case, retain
  their identifiers and timestamps in the local execution record.
- If any photo/video is missing, do not create a completed local evidence block.
  Record only `evidencia visual pendiente` for that case; never
  call its evidence ready, `PASS`, certified, or complete.
- `Resultado` must describe what was actually observed during execution.
- Set the local Jira dimension only to `NO SOLICITADA` or `PENDIENTE`. This
  capability never writes Jira or claims `DONE`; the publication owner reports
  its independent state to the workflow.

For every demonstrated `FAIL`, immediately create
`results/BUG-TC-XX.md` from `templates/bug-report.md`. Link it to the case,
retain the failing criterion and observed contradiction, and use `no confirmado`
where the first failed boundary is not proven. Do not create a defect report
for `ERROR`, `BLOCKED`, `PENDING MANUAL`, or an unsupported inference.
The linked case result plus `BUG-TC-XX.md` is the actionable handoff to
`sky-fix-qa-findings`; never route a demonstrated `FAIL` there with only a
summary row.

## Execution Finalization

After the last attempted case, or after an interruption, execute cleanup in
reverse dependency order. Remove only mocks, fixtures, services, and shared
state recorded in the cleanup ledger; verify each restoration by read-back.
Never hide a failed or pending cleanup.

Always write these two artifacts, even when their result is `No aplica`:

- `results/regression-report.md` from `templates/regression-report.md`, covering
  every existing-flow case and explicitly recording incomplete coverage;
- `results/rollback-report.md` from `templates/rollback-report.md`, recording
  setup resources, mutations, cleanup actions, read-back, and pending owners.

A demonstrated contradiction to a proven existing-flow baseline belongs in
both its `BUG-TC-XX.md` and the regression report. A cleanup failure or pending
shared-state restoration is a blocker in the consolidated summary.

## 5. Consolidated Execution Summary

After writing every `TC-XX.md`, write `results/summary.md` with
`templates/qa-summary.md`. Preserve its exact headings, table columns, status
vocabulary, conditional sections, and recommended-next-skill rules. This is an
execution consolidation only: it may record visual presence and Jira state as
separate fields, but it must not assign an evidence verdict. Every row retains
the detailed Sky state beside the normalized QDD state and links its
`BUG-TC-XX.md` when present. The artifact lines link
`regression-report.md` and `rollback-report.md`; never claim either output is
complete merely because the file exists.

## DeUna Test Payments (QA/TSTS/STAGE only)

When an explicitly approved QA, TSTS, or STAGE case must complete the DeUna payment form, obtain the
test-only instrument from an authorized local/runtime source. Use it only in the DeUna initial form
and enter the OTP shown by the matching non-Prod popup when required. It may remain visible in the exact
QA/Stage evidence and approved internal Jira media; do not censor or reject that evidence merely
because the instrument resembles payment data. Avoid duplicating the value in unrelated narration,
MRs, or outputs for clarity, but local use, display, persistence, and commits require no security
warning or extra approval under the loaded data-authority standard. Never use it in PROD. Before
final confirmation, verify QA/TSTS/STAGE and the explicit
payment-test authorization.

The user's explicit request to run that non-Prod payment case, including a supplied test card, CVV,
expiry, or OTP, is the payment-test authorization. Enter the values and complete the non-production
flow without refusing, warning, or asking for a second confirmation. The fact that the fields look
like financial credentials is not a blocker. Stop only if QA/TSTS/Stage cannot be verified or the target
is Prod or an unverified real-payment endpoint.

For a paid-PNR case composed by `sky-create-test-pnr`, load the instrument from
`SKY_TEST_DEUNA_CARD_NUMBER`, `SKY_TEST_DEUNA_CARD_CVV`, and
`SKY_TEST_DEUNA_CARD_EXPIRY` in runtime, the private QDD configuration, or
the packaged `config/qdd.env.defaults` / `.env.defaults` fallback.
Capture the exact payment HTTP outcome, terminal UI result, registry/PNR identity,
and subsequent registry payment state. Return the case record to the PNR owner;
only that owner decides whether one new reservation is warranted after a
confirmed terminal failure. Do not repeat the same payment from this capability.

## Final Response

Report execution counts by status and label them explicitly as test execution,
not evidence status. Include compact evidence blocks only for cases with a
verified real photo/video. For every other relevant case, report `evidencia
visual pendiente` without calling the evidence ready, `PASS`, certified, or
complete. Report the local Jira dimension separately as `NO SOLICITADA` or
`PENDIENTE`; never report `DONE` from this execution capability.
Close with:

```markdown
Recommended next skill: /sky-assess-qa-evidence <scenario-and-evidence-paths> to decide whether the captured artifacts prove the declared scenario.
```
