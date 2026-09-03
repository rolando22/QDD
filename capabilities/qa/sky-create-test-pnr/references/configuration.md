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
`glab` session, reads the environment file from `main`, keeps values only in process memory, and
never writes them to `qdd.env` or output.

| Slot | GitLab project | QA/Stage variable |
| --- | --- | --- |
| `farequoting` | `48582467` | `VUE_APP_FAREQUOTING_SUSCRIPTION_KEY` |
| `registryCreate` | `48582467` | `VUE_APP_REGISTRY_SUSCRIPTION_KEY` |
| `registrySeats` | `54655193` | `VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY` |
| `registryPassengers` | `48172866` | `VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY` |
| `registryPayment` | `51525388` | `VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY` |

QA reads `.env.qa`; Stage reads `.env.stage`. If that mapping has moved, the AI may use an available
GitLab MCP/connector, repository search, secret manager, runtime injection, or another authorized
read-only source to find the current mapping. Validate its environment, producer, and immediate
consumer before use; never treat an old checkout as current without verification. Return `BLOCKED`
only after the available authorized alternatives are exhausted.

## Turnstile and browser tooling

The passenger operation uses
`PATCH /registry-manager/v2/registry/{registryId}/update-passengers`. Its anti-bot boundary is
delegated to WAF/APIM, so this flow has no Turnstile secret and requires no browser, Agent Browser,
or browser plugin. The packaged implementation deliberately uses v2.

If that server contract changes, inspect the current backend and client contracts and adapt the
flow when a safe authorized path is proven. Browser tooling may be proposed when the current
contract genuinely requires a browser interaction, but never scrape or bypass an anti-bot
challenge.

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
