# Safety contract

Required before execution:

- explicit QA or Stage;
- environment host allowlist match;
- future travel dates;
- at least one adult and only the explicitly requested non-negative adult,
  child, and infant counts;
- infant count less than or equal to adult count;
- one ordered synthetic passenger record per requested passenger and synthetic
  contact data;
- subscriptions available from the private workspace file or current GitLab configuration;
- an allowlisted direct non-Prod registry v2 origin; a fresh Turnstile token only when explicit v1
  fallback mode is selected;
- one-reservation scope;
- no payment.

Hard reject:

- Prod or production-looking host;
- environment/host mismatch;
- real customer data;
- repeated creation after a partial success.

Do not hard-reject confirmed QA/Stage test data or test-only credentials. Use them when required for
the authorized operation. If the user explicitly asks to persist an exact value locally, warn once
and honor that scoped choice; it does not authorize commit, push, or external publication.

## Deterministic implementation

`scripts/create_pnr.py` resolves its package from `__file__`, requires HTTPS and an exact
environment-specific hostname allowlist, and reads configuration from `SKY_TEST_PNR_<ENV>_*`
variables, the workspace `qdd.env`, distribution defaults, or current GitLab source files through
authenticated `glab`. GitLab values stay in process memory by default. Both API and direct-registry origins
require exact environment-specific host allowlists. There is no CLI host override, payload
printing mode, or payment mutation. In v1 fallback, the fresh Turnstile token is accepted from a
protected file or runtime environment; explicit local persistence follows user authority.

Credentialed HTTP requests reject redirects instead of forwarding subscription
keys or tokens to a second origin. Every constructed request must also remain on
the validated base origin. A redirect or cross-origin URL is `BLOCKED`, even
when the destination looks non-production.

Polling is bounded to at most 30 attempts, at least 0.5 seconds between
attempts, and a maximum configured window of 120 seconds.

The fixed call sequence is:

1. search flights;
2. choose the cheapest numeric fare per itinerary;
3. create the registry through the current registry-manager endpoint with the Farequoting hash;
4. update empty seats;
5. update every requested passenger through the direct v2 controller by default; use published
   APIM v1 and a fresh Turnstile token only as an explicit fallback;
6. poll payment status with `GET` until a PNR or terminal status appears.

HTTP response bodies are not included in errors because they can mix unrelated or unknown-origin
content. Dry-run output exposes set/missing credential state and the complete generated synthetic
passenger payload.

When a failure happens after registry creation, resume that registry with
`--resume-registry-id`; repeated creation is forbidden. Resume skips search, creation, and seats.
