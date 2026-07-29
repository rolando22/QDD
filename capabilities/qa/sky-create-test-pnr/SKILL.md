---
name: sky-create-test-pnr
description: 'Create one controlled synthetic reservation/PNR in QA or Stage for testing. Use only when the user explicitly asks to create or generate a test PNR/reservation with enough route and date input. Do not run in Prod, use real customer data, perform payment, or expand into QA verification.'
---

# Create Test PNR

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

This capability mutates a shared non-production environment. A direct request such as "crea un PNR
QA SCL-ANF para estas fechas" is authorization for one controlled reservation. "Probemos" or a test
plan mentioning a PNR is not.

## Safety Gate

Before any endpoint call:

1. require QA or Stage explicitly;
2. resolve the base URL from current environment configuration;
3. require the host to match an environment-specific allowlist;
4. reject production-looking or mismatched hosts even when the CLI label says QA;
5. require future dates, valid passenger counts, and synthetic data;
6. require secrets through environment variables, never chat or tracked files;
7. stop before payment or any separately authorized external effect.

If the allowlist or credentials are unavailable, return `BLOCKED`. Do not guess.

Load non-secret defaults from runtime variables or
`<workspace>/.sky-ai/qdd.env`. The selected environment uses
`SKY_TEST_PNR_<ENV>_BASE_URL` and `SKY_TEST_PNR_<ENV>_ALLOWED_HOSTS`;
homemarket, channel, and point of sale use the documented
`SKY_TEST_PNR_DEFAULT_*` variables. Route and dates come from the authorized
request.

## Execution

- Evaluate a redacted dry-run internally first. After an explicit creation request passes the safety
  gate, continue without asking a second readiness question.
- Use `scripts/create_pnr.py`, resolved relative to this skill package. It performs no network call
  unless `--execute` is present and never accepts a base URL on the command line.
- Configure only the selected environment with:
  `SKY_TEST_PNR_<ENV>_BASE_URL`, `SKY_TEST_PNR_<ENV>_ALLOWED_HOSTS`,
  `SKY_TEST_PNR_<ENV>_FAREQUOTING_API_KEY`,
  `SKY_TEST_PNR_<ENV>_REGISTRY_CREATE_API_KEY`,
  `SKY_TEST_PNR_<ENV>_REGISTRY_SEATS_API_KEY`,
  `SKY_TEST_PNR_<ENV>_REGISTRY_PASSENGERS_API_KEY`,
  `SKY_TEST_PNR_<ENV>_REGISTRY_PAYMENT_API_KEY`, and
  `SKY_TEST_PNR_<ENV>_TURNSTILE_TOKEN`.
- Use `.env.example` as the packaged secret-variable inventory. The shared
  `.env.defaults` supplies only non-secret values.
- The deterministic port currently supports exactly one synthetic adult. Reject other passenger
  mixes instead of creating a registry whose search and passenger payloads disagree.
- Passenger name, document, birth date, email, and phone are fixed synthetic
  constants in the script and cannot be overridden from the CLI.
- Create at most one reservation per authorization.
- Do not change route/dates and retry implicitly after availability failure.
- Preserve partial state such as registry ID and last status.
- Redact tokens, API keys, session identifiers, and personal data.

Run the redacted dry-run and the authorized call from the skill directory:

```bash
python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --flight-type OW

python3 -B scripts/create_pnr.py --env QA --origin SCL --destination ANF \
  --departure-date YYYY-MM-DD --flight-type OW --execute
```

The only payment-related call is a `GET` that observes registry status and extracts the PNR. The
script has no payment mutation operation.

## Output

```text
Ambiente:
Ruta/fechas:
Pasajeros sintéticos:
ID del registry:
PNR:
Estado terminal:
Llamadas realizadas:
Estado parcial:
Evidencia:
```
