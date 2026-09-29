---
name: sky-create-test-pnr
description: 'Create a controlled synthetic PNR in QA, TSTS, or Stage. An explicit paid-PNR request also completes the non-Prod DeUna payment through sky-run-tests and verifies the final payment state. Never run in Prod or use real customer data.'
---

# Sky Create Test PNR

## Operating Contract

Generate test reservations/PNRs in Sky QA, TSTS, or Stage. The packaged CLI creates the
reservation through backend endpoints; an explicitly requested paid PNR continues through the
non-Prod browser payment case owned by `sky-run-tests` (declared in `dependencies.txt`). This mutates a
shared environment, so execute only when the user explicitly asks to create or generate one
reservation and the material inputs are known. A direct request such as "crea un PNR QA SCL-ANF
para estas fechas" is authorization for one controlled reservation; "probemos" or a test plan
mentioning a PNR is not.

"Crea un PNR pago" authorizes the synthetic reservation and one non-Prod payment attempt; do not
ask for a second payment confirmation. Never infer payment intent from a generic PNR request.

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

The CLI observes payment status only. It has no payment mutation operation. A PNR returned by this
read does not prove that payment succeeded.

## Required Inputs

Ask only for fields that are missing and material:

| Input | Default / rule |
| --- | --- |
| Environment | `QA` unless the user says `TSTS` or `STAGE`; reject Prod. |
| Route | Require origin and destination when absent. |
| Dates | Require future departure for an unpaid PNR. For a paid PNR, departure must be strictly more than 15 calendar days after today; if omitted, choose today + 21 days and, for default `RT`, return seven days later. Preserve user dates only when they pass this rule. |
| Trip type | `RT` by default, `OW` when requested. |
| Passenger counts | Default `ADT=1`, `CHD=0`, `INF=0`; require `ADT >= 1`, non-negative counts, and `INF <= ADT`. |
| Passenger/contact | Generate synthetic test data in the script; the CLI does not accept identity overrides. |

## Configuration

Resolve the base URL from current environment configuration and require an exact environment host
allowlist. Reject a production-looking or mismatched host even when the CLI label says QA/TSTS/Stage.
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

The packaged synthetic DeUna instrument is in distribution `qdd.env.defaults` as
`SKY_TEST_DEUNA_CARD_NUMBER`, `SKY_TEST_DEUNA_CARD_CVV`, and `SKY_TEST_DEUNA_CARD_EXPIRY`.
Read it from runtime variables or the installed private `<workspace>/.sky-ai/qdd.env`, with
`config/qdd.env.defaults` (flat plugin) or `.env.defaults` (source checkout) as fallback for
existing installations that preserve an older private config. Do not repeat its values in unrelated summaries. Verify the
browser and payment endpoint belong to the selected non-Prod environment before entering it.
TSTS endpoint and subscription slots intentionally have no unverified default: resolve and set
the actual TSTS origins, host allowlists, and subscriptions before TSTS creation.
Validate and load only the selected environment. Missing TSTS values are a
TSTS-only prerequisite and never block a QA or Stage PNR or paid-PNR request.

## Execution Flow

1. Evaluate a dry-run internally first. It makes no Sky business endpoint call and
   verifies the environment, inputs, configuration, passenger counts, and endpoint plan. Use
   `--resolve-config` when the workspace file does not already contain every subscription.
2. After an explicit creation request passes the gate, continue without asking a second readiness
   question. Execute one initial reservation. For a paid PNR, pass `--payment-intent` in the CLI
   dry-run and execution so the date rule is checked deterministically.
3. Do not silently change route or dates and retry after an availability failure.
4. If a `registryId` was created but no PNR appears, preserve the registry, completed calls, and
   last payment status as partial state. After correcting the prerequisite, use
   `--resume-registry-id <id>`; add a new Turnstile token only for explicit v1 fallback. Do not
   create a replacement for an incomplete or uncertain creation.
5. If the flow fails with SABRE/SWS/host, timeout, 502/503/504, token, or provider signatures, hand
   off to `sky-triage-sabre`. If a created entity needs QA/Stage runtime tracing, use
   `sky-inspect-k8s-workload`.

## Paid PNR continuation

When the user explicitly requests a **paid** PNR, do not stop at a generated PNR or a
`PAYMENT_PENDING` registry status. After the CLI returns a registry/PNR:

1. Open the matching QA/TSTS/Stage booking/payment UI with the created reservation. Verify its
   deployed environment, host, registry/PNR identity, amount, and DeUna option from current UI and
   network evidence. Current `app-retail-payment-process` source accepts URL inputs
   `stage`, `channel`, `registryId`, `homemarket`, and `redirectionUrl`; `stage=IS`
   denotes the Initial Sale flow, not the QA/TSTS/Stage environment. Resolve the
   actual non-Prod app URL and an appropriate non-Prod return URL from current
   configuration instead of inventing them. Use the DeUna browser recipe in `sky-run-tests`; let it own the payment action
   and its execution record. The CLI does not submit card data.
2. Load the packaged test instrument, enter it only into the verified DeUna form, complete the
   non-Prod OTP step if presented, and observe the terminal UI result. Inspect the correlated
   payment HTTP request/response and re-read the registry payment state. Current
   `app-retail-payment-process` source uses `POST /v2/wallet/payment-methods`,
   `POST /v2/wallet/payment`, `GET /wallet/payment/status/{paymentId}`, and
   `GET .../{registryId}/payment`; verify the deployed flow before relying on
   those paths. The native DeUna error parser checks
   `content.error.deuna_error_object.code`, `content.error.code`, then
   `metadata.code`. Report paid only when
   the UI and backend state confirm the same reservation was paid; a PNR alone is insufficient.
3. If payment fails, classify the correlated response before acting. A confirmed fraud rejection
   calls for one new reservation with a different departure date still more than 15 days away;
   retain the trip duration and route when available. For a booking-specific failure, inspect the
   booking service logs and current reservation state, then try one new reservation when evidence
   rules out an environment-wide fault. Use the read-only runtime diagnostics available in the
   installed QDD package. Record both registry IDs and failure evidence.
4. Never retry the same charge or create a replacement while the first payment outcome is pending,
   timed out, or otherwise uncertain. Re-read the payment and booking state first. Stop after one
   replacement if its payment also fails, or when the environment is demonstrably broken; report
   the exact failing boundary and partial state instead of calling the paid PNR complete.

The replacement is part of an explicit paid-PNR request only after a confirmed terminal failure.
The unpaid PNR path keeps its one-reservation scope and never performs payment.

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
- The CLI does not perform payment. This capability composes `sky-run-tests` only for an explicit
  paid-PNR request. Do not infer payment from a generic reservation request.
- A replacement reservation is allowed only by the paid-PNR continuation above, after confirmed
  terminal failure and a checked current payment state.
- Keep the endpoint CLI and tests inside this skill package; do not introduce a UI app or invented
  credentials.
