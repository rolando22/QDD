# Portable PNR configuration

The capability ships with two tested configuration modes. They are a portable baseline, not an
exhaustive restriction: use current authorized context and tools to discover another valid source
when needed, then verify every value-to-consumer mapping. Never ask the user to paste a
subscription key into chat.

## Mode 1: transferable workspace file

Place the user-provided file at `<workspace>/.sky-ai/qdd.env` and restrict it to the current user:

```bash
chmod 600 <workspace>/.sky-ai/qdd.env
```

The CLI discovers that path from the current workspace. `--config` remains available when the file
is elsewhere. Runtime `SKY_TEST_PNR_*` variables take precedence. Keep `.sky-ai/` untracked.

## Mode 2: current GitLab configuration

When one or more subscription slots are empty, `--execute` resolves them automatically and
`--resolve-config` enables the same resolution for a dry-run. Resolution uses an authenticated
`glab` session and reads the environment file from `main`. Values may remain in process memory or be
used/persisted through an available local configuration source without a security warning or
approval pause. This does not infer push or publication authority.

| Slot | GitLab project | QA/Stage variable |
| --- | --- | --- |
| `farequoting` | `48582467` | `VUE_APP_FAREQUOTING_SUSCRIPTION_KEY` |
| `registryCreate` | `48582467` | `VUE_APP_REGISTRY_SUSCRIPTION_KEY` |
| `registrySeats` | `54655193` | `VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY` |
| `registryPassengers` | `48172866` | `VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY` |
| `registryPayment` | `51525388` | `VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY` |

QA reads `.env.qa`; Stage reads `.env.stage`. TSTS has no verified GitLab mapping in this package:
provide its exact endpoints, allowlists and subscriptions in the private workspace config or a
current authorized runtime source. These TSTS slots are needed only when TSTS
is the selected target; their absence does not affect QA or Stage execution.
If that mapping has moved, the AI may use an available
GitLab MCP/connector, repository search, secret manager, runtime injection, or another authorized
read-only source to find the current mapping. Validate its environment, producer, and immediate
consumer before use; never treat an old checkout as current without verification. Return `BLOCKED`
only after the available authorized alternatives are exhausted.

## Paid PNR instrument and travel date

The distribution defaults include the synthetic DeUna instrument in
`SKY_TEST_DEUNA_CARD_NUMBER`, `SKY_TEST_DEUNA_CARD_CVV`, and
`SKY_TEST_DEUNA_CARD_EXPIRY`. The installer copies these into the private
`<workspace>/.sky-ai/qdd.env` on a new installation; existing private files
are preserved, so the packaged defaults remain the fallback when those slots
are absent. A runtime variable may override each value.
Use them only after verifying the selected QA/TSTS/Stage payment UI and endpoint.
The instrument does not authorize payment by itself: the user's request must
explicitly ask for a paid PNR. Pass `--payment-intent` to both CLI preflight and
creation; it rejects departure dates on or before today + 15 days. The CLI
still creates a reservation only; the browser payment case belongs to
`sky-run-tests`.

## Automatic passenger update and Turnstile fallback

The default `direct-v2` mode calls the allowlisted non-Prod registry service origin directly:
`PATCH /v2/registry/{registryId}/update-passengers`. Current QA evidence proves this deployed
controller is reachable and has no Turnstile guard. External APIM `/registry-manager/v2/...`
returns 404, so do not prepend the APIM product path to this direct call. The direct URL and its
separate exact host allowlist come from `SKY_TEST_PNR_<ENV>_REGISTRY_DIRECT_BASE_URL` and
`SKY_TEST_PNR_<ENV>_REGISTRY_DIRECT_ALLOWED_HOSTS`.

This is the initial automatic path: do not ask the user for a token or browser interaction before
trying it. It does not bypass a challenge; it uses the backend's purpose-built v2 controller.

Use `--passenger-mode turnstile-v1` only after current evidence shows the direct route is
unavailable. That fallback calls APIM
`PATCH /registry-manager/v1/registry/{registryId}/update-passengers` and requires a fresh
`x-turnstile-token`.

A Turnstile token is short-lived and may be single-use. It may remain in `qdd.env`, another local
file, or runtime memory; local storage is not security-gated. Use one of these execution-time modes:

1. When the host has a controllable browser (for example Agent Browser, Playwright, or a native
   browser tool), open the legitimate QA/Stage passenger-detail flow, execute its configured
   Turnstile widget, capture the callback token in process memory or a private temporary file by
   default, and invoke the CLI immediately.
2. Without browser control, ask the user to obtain a fresh token from that same legitimate
   non-Prod flow and place it in a local file. Accept the path so the value need not be transmitted
   through chat.
3. A different current authorized route or tool may be used when the AI proves the target
   environment, endpoint publication, authentication contract, and immediate consumer first.
   This is an evidence baseline, not a closed list.

In fallback mode, pass the token with `--turnstile-token-file <path>`, `qdd.env`, or the runtime
variable `SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN`. The explicit file takes precedence. The token may be
logged, displayed, or committed locally when relevant to the requested task; push or publication is
not implied. Local persistence does not authorize reuse after expiry or bypassing the challenge.

## Preflight commands

From the installed skill directory:

```bash
python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --resolve-config
```

This may read GitLab configuration but does not call Sky business endpoints. Authorized creation:

```bash
python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --execute
```

If a failed attempt already returned a `registryId`, preserve it and resume instead of creating a
second registry:

```bash
python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --resume-registry-id <existing-registry-id> --execute
```

Fallback only after direct-v2 is proven unavailable:

```bash
python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --return-date YYYY-MM-DD --flight-type RT \
  --resume-registry-id <existing-registry-id> --passenger-mode turnstile-v1 \
  --turnstile-token-file <private-temporary-file> --execute
```
