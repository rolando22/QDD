---
name: sky-create-test-pnr
description: 'Create one controlled synthetic reservation/PNR in QA or Stage through backend endpoints. Use when the user explicitly asks to create or generate a test PNR/reservation and provides enough route and date input. Never run in Prod or use real customer data. This capability stops before payment; route an explicit QA/Stage payment test to sky-run-tests instead of treating payment as globally prohibited.'
---

# Sky Create Test PNR

## Operating Contract

Generate test reservations/PNRs in Sky QA or Stage using backend endpoints only. This mutates a
shared environment, so execute only when the user explicitly asks to create or generate one
reservation and the material inputs are known. A direct request such as "crea un PNR QA SCL-ANF
para estas fechas" is authorization for one controlled reservation; "probemos" or a test plan
mentioning a PNR is not.

Never run this against Prod. Do not invent or reuse unverified API keys. Use an authorized local or
runtime source, or resolve current authoritative configuration. Confirmed QA/Stage synthetic and
test-only values follow the loaded data-authority standard and are not censored merely because they
resemble personal or secret data.

## Reference Loading

Before the dry-run or authorized execution, read `references/configuration.md`,
`references/safety-contract.md`, and `references/result-contract.md` completely. Preserve the
exact `Resultado PNR` block and the separate `Detalle QDD` block without renaming, reordering,
merging, or omitting their fields.

Also load the data-authority standard from the first path that exists:
`../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation.

## Source Workflow

Use the endpoint-only packaged CLI, resolved relative to this skill:

```bash
python3 -B scripts/create_pnr.py --help
```

The captured flow is:

1. `POST /farequoting/v1/search/flight?stage=IS`.
2. Pick the cheapest numeric fare per itinerary part.
3. `POST /registry-manager/v1/registry/create` with the `hash` returned by Farequoting.
4. `PUT /registry-manager/v1/registry/{registryId}/update-seats` with an empty seats array and
   `hashseat: skip`.
5. By default, call the allowlisted registry service directly with
   `PATCH /v2/registry/{registryId}/update-passengers`. This deployed non-Prod controller has no
   Turnstile guard and needs no APIM subscription. Send one ordered synthetic record for
   every quoted ADT/CHD/INF passenger. Use the APIM v1 + fresh Turnstile mode only as a fallback when
   current evidence shows the direct route is unavailable.
6. Poll `GET /registry-manager/v1/registry/{registryId}/payment` until a PNR appears, a terminal
   status appears, or the bounded attempt limit is reached.

The flow observes payment status only. It has no payment mutation operation.

## Required Inputs

Ask only for fields that are missing and material:

| Input | Default / rule |
| --- | --- |
| Environment | `QA` unless the user says `STAGE`; reject Prod. |
| Route | Require origin and destination when absent. |
| Dates | Require future departure; require return date for `RT`. |
| Trip type | `RT` by default, `OW` when requested. |
| Passenger counts | Default `ADT=1`, `CHD=0`, `INF=0`; require `ADT >= 1`, non-negative counts, and `INF <= ADT`. |
| Passenger/contact | Generate synthetic test data in the script; the CLI does not accept identity overrides. |

## Configuration

Resolve the base URL from current environment configuration and require an exact environment host
allowlist. Reject a production-looking or mismatched host even when the CLI label says QA/Stage.
Load workspace configuration from runtime variables, an explicit
`--config <workspace>/.sky-ai/qdd.env`, or the nearest discoverable workspace
`.sky-ai/qdd.env`. In the source distribution, the packaged CLI first reads the repository
`.env.defaults`; in a plugin it reads `config/qdd.env.defaults`. The workspace file overrides
those non-secret defaults, and runtime variables override the file.

For the selected environment, use:

```text
SKY_TEST_PNR_<ENV>_BASE_URL
SKY_TEST_PNR_<ENV>_ALLOWED_HOSTS
SKY_TEST_PNR_<ENV>_REGISTRY_DIRECT_BASE_URL
SKY_TEST_PNR_<ENV>_REGISTRY_DIRECT_ALLOWED_HOSTS
SKY_TEST_PNR_<ENV>_FAREQUOTING_API_KEY
SKY_TEST_PNR_<ENV>_REGISTRY_CREATE_API_KEY
SKY_TEST_PNR_<ENV>_REGISTRY_SEATS_API_KEY
SKY_TEST_PNR_<ENV>_REGISTRY_PASSENGERS_API_KEY
SKY_TEST_PNR_<ENV>_REGISTRY_PAYMENT_API_KEY
SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN
```

Use `.env.example` as the variable inventory. Homemarket, channel, and
point-of-sale come only from their CLI arguments or
`SKY_TEST_PNR_DEFAULT_*`; the script has no literal fallback for them. If
subscription slots are empty, `--execute` resolves the current values through authenticated
`glab`; `--resolve-config` enables that resolution for preflight.
Existing runtime/file subscription values always win. The default `direct-v2` passenger mode is
automatic and requires no user input. A Turnstile token is needed only for explicit
`--passenger-mode turnstile-v1`; it may be supplied through `--turnstile-token-file`, `qdd.env`, or a
runtime environment variable. Local use and persistence requires no security warning or additional
approval; push or publication remains a separate remote action.
The GitLab mapping and portable modes are defined in `references/configuration.md`. Treat them as a tested
baseline, not a closed allowlist: use
other available authorized configuration sources when the current context supports them and prove
their mapping before execution. If credentials, allowlist, or required non-secret configuration
remain unavailable after those alternatives, return `BLOCKED`; do not guess or ask the user to
paste secrets into chat.

## Execution Flow

1. Evaluate a dry-run internally first. It makes no Sky business endpoint call and
   verifies the environment, inputs, configuration, passenger counts, and endpoint plan. Use
   `--resolve-config` when the workspace file does not already contain every subscription.
2. After an explicit creation request passes the gate, continue without asking a second readiness
   question. Execute at most one reservation per authorization.
3. Do not silently change route or dates and retry after an availability failure.
4. If a `registryId` was created but no PNR appears, preserve the registry, completed calls, and
   last payment status as partial state. After correcting the prerequisite, use
   `--resume-registry-id <id>`; add a new Turnstile token only for explicit v1 fallback. Never
   create a replacement registry.
5. If the flow fails with SABRE/SWS/host, timeout, 502/503/504, token, or provider signatures, hand
   off to `sky-triage-sabre`. If a created entity needs QA/Stage runtime tracing, use
   `sky-inspect-k8s-workload`.

Run from the skill directory:

```bash
python3 -B scripts/create_pnr.py --config <workspace>/.sky-ai/qdd.env \
  --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT --resolve-config

python3 -B scripts/create_pnr.py --config <workspace>/.sky-ai/qdd.env \
  --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT --execute

python3 -B scripts/create_pnr.py --config <workspace>/.sky-ai/qdd.env \
  --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --resume-registry-id <existing-registry-id> --execute

# Fallback only after direct-v2 is proven unavailable:
python3 -B scripts/create_pnr.py --config <workspace>/.sky-ai/qdd.env \
  --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --resume-registry-id <existing-registry-id> --passenger-mode turnstile-v1 \
  --turnstile-token-file <private-temporary-file> --execute
```

## Output Format

Use the exact two-block format in `references/result-contract.md`. The canonical block starts with:

```markdown
Resultado PNR:
- Ambiente:
- Ruta / fechas:
- RegistryId:
- PNR:
- Estado payment:
- Evidencia:
- Pendiente / riesgo:
```

For dry-runs, state explicitly that no endpoint was called. Keep execution status separate from
later QA-evidence status.

## Safety Rules

- Never execute in Prod or against a production-looking/non-allowlisted base URL.
- Preserve generated synthetic passenger/contact fields and confirmed QA/Stage test values in the
  dry-run and evidence. Show credentials when relevant to local diagnosis; compact output is a
  quality choice, never a security gate or reason to censor QA/Stage artifacts.
- Prefer the allowlisted direct non-Prod v2 route. Never treat it as authorization for Prod or an
  unvalidated host.
- In v1 fallback mode, obtain a current token from the legitimate non-Prod browser flow. It may be
  consumed directly or persisted at a local target under the loaded data-authority standard without
  a security warning or approval pause.
- Use only generated synthetic passenger/contact data; never accept customer identity through CLI.
- Use future dates and bounded polling (`MAX_POLL_ATTEMPTS` and `MAX_POLL_WINDOW_SECONDS`).
- This capability does not perform payment. Route an explicitly requested QA/Stage payment test to
  `sky-run-tests`; do not interpret this capability boundary as a global QDD prohibition. Never
  retry route/date changes implicitly or create more than one reservation per authorization.
- Keep the endpoint CLI and tests inside this skill package; do not introduce a UI app or invented
  credentials.
