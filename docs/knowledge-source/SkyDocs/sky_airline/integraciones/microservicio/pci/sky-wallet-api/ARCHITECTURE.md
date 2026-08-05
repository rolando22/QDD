# sky-wallet-api
> Version: 1.16.0 | Last updated: 19-06-2026

API publica de Wallet para pagos retail, corporativos y backoffice. Recibe llamadas de MFEs, portales y webhooks de medios de pago, normaliza headers/origen/IP/dispositivo y delega la ejecucion principal a `sky-ms-wallet` y servicios vecinos de vouchers, RUC, exchange, giftcard, credito y orden.

No es un microservicio NestJS: es un facade Express/TypeScript con una superficie grande de proxy HTTP bajo `/wallet` y `/v2/wallet`.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `app-retail-payment-process` via Wallet API for payment methods, create payment, captures, Deuna/Niubiz tokens, giftcard/travel-voucher, RUC and status.
- **Called by**: `app-retail-payment-link` via Wallet API for `POST /wallet/link/get-by-url` and `GET /wallet/order/:pnr`.
- **Called by**: `portal_wallet_back_office` via Wallet API for wallet auth, payment status and checkout iframe.
- **Called by**: payment gateways/webhooks for Webpay, Niubiz, SafetyPay, Mercado Pago, Banco Estado, Worldpay, Machpay, Binance, PayPal and FPay callbacks.
- **I call**: `sky-ms-wallet` for the main wallet/payment/link/status/capture surface.
- **I call**: `wallet-credit-line-bl`, `wallet-giftcard-ms`, `wallet-ruc-ms`, `wallet-logs-ms`, `wallet-exchange-ms`, `voucher-bl`, legacy voucher API, `refund-bl`, and `reservation-order`.

---


---

## Stack

- Runtime: Node.js + TypeScript 4.0.3
- Framework: Express 4.22.1
- HTTP client: `superagent` 6.1.0
- Config: `@skyairline/lib-microservice-core` with configuration key `wallet-api-ms`
- Auth helpers: JWT verification with `jsonwebtoken`; AuthCloud authorization proxy.
- Healthcheck: `@godaddy/terminus`
- Local port: `PORT` or `5000`; `npm run dev` uses port `2000`
- Database: none in this repo
- Messaging: none in this repo

---

## HTTP API

**Base paths**: `/wallet` and `/v2/wallet`

### Wallet status, setup and link

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/wallet/status/:public_key` | `X-API-Key` passthrough | Gets wallet availability/status from `sky-ms-wallet`. |
| `GET` | `/wallet/application-texts/:public_key` | none explicit | Gets wallet texts from `sky-ms-wallet`. |
| `POST` | `/wallet/auth` | `X-API-Key`, `Authorization`, `userAuthToken` passthrough | Validates public key and enriches request with origin/IP. |
| `POST` | `/wallet/link` | `X-API-Key`, `Authorization` passthrough | Creates a payment link. |
| `POST` | `/wallet/charge-link` | `X-API-Key` passthrough | Creates a charge link. |
| `POST` | `/wallet/link/get-payor` | `X-API-Key` passthrough | Gets payer data for a link. |
| `POST` | `/wallet/link/get-by-url` | `X-API-Key` passthrough + local expiration check | Resolves a payment link URL. |
| `GET` | `/wallet/order/:pnr` | none explicit | Calls `reservation-order` to find order data by PNR. |

### Checkout and payment creation

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/wallet/checkout/:token` | `x-api-key` query passthrough | Renders legacy wallet checkout HTML. |
| `GET` | `/wallet/v2/checkout/:token` | none explicit | Renders wallet checkout v2 HTML. |
| `POST` | `/wallet/payment` | `X-API-Key` passthrough | Creates a legacy payment and enriches body with origin/IP/device. |
| `POST` | `/v2/wallet/payment` | `X-API-Key`, `Authorization`, `businesstoken` passthrough | Creates v2 payment and enriches body with origin/IP/device. |
| `POST` | `/v2/wallet/payment/bnlp` | `x-api-key` + `businesstoken` JWT validation | Reserves booking payment with credit line / BNPL. |
| `GET` | `/wallet/payment/status/:id` | `X-API-Key` passthrough | Gets payment status by payment id. |
| `GET` | `/v2/wallet/payment/status/registry/:id` | `X-API-Key`, `Authorization` passthrough | Gets v2 payment status by registry id. |
| `GET` | `/wallet/payment/voucher/:payment_id` | none explicit | Downloads voucher PDF returned by `sky-ms-wallet`. |
| `POST` | `/wallet/payment-method/change` | none explicit | Changes selected payment method. |
| `POST` | `/wallet/payment-methods` | headers passthrough | Gets legacy available payment methods. |
| `POST` | `/v2/wallet/payment-methods` | headers passthrough | Gets v2 available payment methods. |

### Captures and payment gateways

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/wallet/payment/:payment_id/:payment_method_id/capture` | none explicit | Generic legacy capture. |
| `POST` | `/v2/wallet/payment/:payment_id/:payment_method_id/capture` | none explicit | Generic v2 capture. |
| `GET` | `/wallet/webpay/capture/:payment_id` | none explicit | Webpay callback; redirects to URL from wallet. |
| `GET` | `/v2/wallet/webpay/capture/:payment_id` | none explicit | Webpay v2 callback; redirects to URL from wallet. |
| `POST` | `/wallet/niubiz/capture/:payment_id` | none explicit | Niubiz legacy capture; returns redirect HTML. |
| `POST` | `/v2/wallet/niubiz/capture/:payment_id` | none explicit | Niubiz v2 capture. |
| `POST` | `/wallet/safetypay/payment/capture` | none explicit | SafetyPay legacy capture. |
| `POST` | `/v2/wallet/safetypay/payment/capture` | none explicit | SafetyPay v2 capture; returns CSV/text response. |
| `POST` | `/wallet/mercado-pago/payment/capture` | none explicit | Mercado Pago legacy capture; ignores `test.created`/`payment.created`. |
| `POST` | `/v2/wallet/mercado-pago/payment/capture` | none explicit | Mercado Pago v2 capture. |
| `POST` | `/wallet/fpay/payment/capture` | none explicit | FPay legacy capture. |
| `POST` | `/v2/wallet/fpay/payment/capture` | none explicit | FPay v2 capture. |
| `POST` | `/wallet/banco-estado/payment/status` | `authorization` passthrough | Banco Estado status. |
| `POST` | `/wallet/banco-estado/payment/notification` | `authorization` passthrough | Banco Estado notification. |
| `GET` | `/wallet/banco-estado/resume/:code` | none explicit | Banco Estado resume HTML. |
| `POST` | `/wallet/worldpay/notification` | XML | Sends refund events to `refund-bl`; otherwise forwards to `sky-ms-wallet`. |
| `POST` | `/wallet/safetypay-rest/notification` | none explicit | SafetyPay REST notification forwarded to v2 wallet endpoint. |
| `POST` | `/v2/wallet/safetypay-rest/notification` | none explicit | SafetyPay REST v2 notification. |
| `POST` | `/wallet/binance/notification` | Binance headers passthrough | Binance Pay notification; always answers gateway success after attempting wallet call. |
| `GET` | `/wallet/paypal-enroll/success` | none explicit | PayPal enrollment callback. |
| `POST` | `/wallet/paypal-tokenize/token` | none explicit | Creates PayPal tokenize token. |
| `POST` | `/wallet/paypal-tokenize/agreement` | none explicit | Creates PayPal tokenize agreement. |
| `GET` | `/wallet/machpay/:code` | none explicit | Renders Machpay QR view. |
| `GET` | `/wallet/machpay/payment/capture` | `authorization` passthrough | Machpay capture callback. |
| `POST` | `/wallet/mercado-publico/notification` | `authorization` passthrough | Mercado Publico notification. |
| `POST` | `/wallet/mercado-pago/payment/notification/:id_payment` | none explicit | Mercado Pago legacy notification. |
| `POST` | `/v2/wallet/mercado-pago/payment/notification/:id_payment` | none explicit | Mercado Pago v2 notification. |

### Voucher, giftcard, credit line and support services

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/wallet/vouchers/check` | APIM voucher key from config | Legacy voucher validation. |
| `POST` | `/wallet/vouchers/v2/check` | none explicit | Voucher v2 validation through `voucher-bl`. |
| `POST` | `/wallet/giftcard/check` | service API key/token from config | Checks giftcard through `wallet-giftcard-ms`. |
| `POST` | `/wallet/travel-voucher/check` | service API key/token from config | Checks travel voucher through `wallet-giftcard-ms`. |
| `POST` | `/v2/wallet/check/voucher-giftcard` | service API key/token from config | Tries travel-voucher first, then giftcard fallback. |
| `POST` | `/v2/wallet/redeem-giftcard` | `authorization` passthrough | Redeems giftcard through `sky-ms-wallet`. |
| `GET` | `/wallet/validate/ruc/:ruc_number` | CORS origin regex | Validates RUC through `wallet-ruc-ms`. |
| `GET` | `/wallet/payments/pnr/:pnr` | CORS origin regex | Gets payments for a PNR through `sky-ms-wallet`. |
| `GET` | `/v2/wallet/credit-line/:id` | `x-api-key` + `businesstoken` JWT + business access | Gets corporate credit line from `wallet-credit-line-bl`. |
| `GET` | `/v2/wallet/credit-line/:id/skyin` | AuthCloud scope `read:credit-line-id` | Gets credit line for SkyIn flow. |
| `POST` | `/wallet/auth/logs/info` | none explicit | Sends AuthCloud log payload to `wallet-logs-ms`. |
| `POST` | `/wallet/v1/exchange` | none explicit | Gets exchange data from `wallet-exchange-ms`. |
| `POST` | `/wallet/validate-installments` | none explicit | Legacy installment validation through `sky-ms-wallet`. |
| `POST` | `/v2/wallet/niubiz/token` | headers passthrough | Creates Niubiz token through `sky-ms-wallet`. |
| `POST` | `/v2/wallet/deuna/token` | `X-API-Key` passthrough | Creates Deuna token through `sky-ms-wallet`. |
| `GET` | `/v2/wallet/deuna/installments` | `X-API-Key` passthrough | Gets Deuna installments. |
| `GET` | `/v2/wallet/deuna/card/bin/:bin` | `X-API-Key` passthrough | Gets card detail by BIN. |

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `sky-ms-wallet` | `WALLET_MS_URL` | `http://sky-ms-wallet-auto-deploy.sky-ms-wallet.svc.cluster.local:3000` | Main wallet/auth/link/payment/status/capture surface. |
| `sky-ms-wallet` v2 | `WALLET_MS_URL_v2` | configured as commented QA override | Declared in bootstrap but not used by current controller code; current v2 calls still use `WALLET_MS_URL`. |
| `refund-bl` | `REFUND_BL_URL` | configured as commented QA override | Worldpay refund notification when XML contains refund states. |
| Legacy voucher API | `URL_VOUCHER` | `https://dev-api.skyairline.com` | `POST /vouchers/check` with APIM subscription key from config. |
| `voucher-bl` | `VOUCHER_BL_URL` | `https://voucher-bl-qa.skyairline.com` | `POST /voucher/v2/check`. |
| `wallet-exchange-ms` | `SKY_MS_EXCHANGE` | `http://wallet-exchange-ms-auto-deploy.wallet-exchange-ms.svc.cluster.local:4000` | `POST /v1/exchange`. |
| `wallet-ruc-ms` | `WALLET_RUC_MS_URL` | `http://wallet-ruc-ms-auto-deploy.wallet-ruc-ms.svc.cluster.local:5000` | `GET /ruc/:ruc_number`. |
| `wallet-giftcard-ms` | `WALLET_GIFTCARD_MS_URL` | `http://wallet-giftcard-ms-auto-deploy.wallet-giftcard-ms.svc.cluster.local:4000` | Giftcard/travel-voucher check. |
| `wallet-logs-ms` | `WALLET_LOGS_MS_URL` | `http://wallet-logs-ms-auto-deploy.wallet-logs-ms.svc.cluster.local:3000` | AuthCloud log ingestion. |
| `wallet-credit-line-bl` | `WALLET_CREDIT_LINE_BL_URL` | `http://wallet-credit-line-bl-auto-deploy.wallet-credit-line-bl.svc.cluster.local:3000` | Corporate credit line lookups. |
| `reservation-order` | `RESERVATION_ORDER_URL` | `http://reservation-order-auto-deploy.reservation-order.svc.cluster.local:3000` | `POST /v1/order/find-by-pnr`. |
| AuthCloud | `AUTH_API_URL` from `AuthCloudEnvironment` | derived from `ENVIRONMENT` | `POST /auth/authorize` for SkyIn credit line endpoint. |

Secret-bearing keys are intentionally not copied here: `AUTH_API_KEY`, `AUTH_API_TOKEN`, `VOUCHER_KEY`, `WALLET_GIFTCARD_API_KEY`, `WALLET_GIFTCARD_API_TOKEN`, `CREDIT_LINE_API_KEY`, `CREDIT_LINE_TOKEN`, and `JWT_CORPO_SECRET`.

---

## Environment variables

```text
ENVIRONMENT                    # selects AuthCloud environment and runtime mode
PORT                           # HTTP port; defaults to 5000 in app.ts
WALLET_MS_URL                  # main sky-ms-wallet URL
WALLET_MS_URL_v2               # declared but not used by current controller routes
REFUND_BL_URL                  # refund-bl URL for Worldpay refund notifications
URL_VOUCHER                    # legacy voucher API base URL
VOUCHER_KEY                    # APIM subscription key for legacy voucher API
VOUCHER_BL_URL                 # voucher-bl base URL
TZ                             # runtime timezone
SKY_MS_EXCHANGE                # wallet-exchange-ms URL
WALLET_RUC_MS_URL              # wallet-ruc-ms URL
WALLET_GIFTCARD_MS_URL         # wallet-giftcard-ms URL
WALLET_GIFTCARD_API_KEY        # service credential, do not log
WALLET_GIFTCARD_API_TOKEN      # service credential, do not log
WALLET_LOGS_MS_URL             # wallet-logs-ms URL
WALLET_CREDIT_LINE_BL_URL      # wallet-credit-line-bl URL
CREDIT_LINE_API_KEY            # service credential, do not log
CREDIT_LINE_TOKEN              # service credential, do not log
RESERVATION_ORDER_URL          # reservation-order URL
JWT_CORPO_SECRET               # JWT secret for corporate business token validation
SAFETYPAY_V2                   # configured in QA; no direct code use found in this repo
```

---

## Main flow

```mermaid
sequenceDiagram
    participant MFE as Payment MFE / Portal
    participant API as sky-wallet-api
    participant WAL as sky-ms-wallet
    participant EXT as Gateway or support service

    MFE->>API: POST /v2/wallet/payment-methods
    API->>WAL: POST /v2/wallet/payment-methods + origin/IP/device
    WAL-->>API: available methods and wallet metadata
    API-->>MFE: normalized wallet response
    MFE->>API: POST /v2/wallet/payment
    API->>WAL: POST /v2/wallet/payment + headers + origin/IP/device
    WAL-->>API: payment id, redirect or capture instructions
    MFE->>API: callback/capture endpoint
    API->>WAL: forwards gateway payload or capture request
    alt Worldpay refund event
        API->>EXT: POST refund-bl /refund-notification
    else Voucher / giftcard / credit line / order support
        API->>EXT: Calls matching support service
    end
    API-->>MFE: payment status, redirect, PDF, CSV, HTML or JSON
```

---

## Local setup

```bash
npm install
npm run dev       # ENVIRONMENT=DEV, PORT=2000
npm test
npm run build-ts
```

Variables are loaded from Config Server with service name `wallet-api-ms`; QA reference file is `configuration-qa-k8s/wallet-api-ms.yml`.

---

## Special notes

- The requested remote refresh could not be approved in this automation run, so the analysis used the local clean checkout `main...origin/main`. Re-run `git pull --ff-only origin main` with the dedicated GitLab SSH identity before release-sensitive decisions.
- `app.ts` starts Config Server loading, then Express, then reloads properties every 30 minutes. Runtime config changes can affect downstream URLs without code deployment.
- The repo is a facade/proxy; most business decisions live in `sky-ms-wallet` or the support services. Debugging must follow the downstream request URL, not stop at the Express route.
- `worldpayNotification` branches refund states (`REFUND_FAILED`, `SENT_FOR_REFUND`) to `refund-bl`; non-refund Worldpay events go to `sky-ms-wallet`.
- `getCreditLine` uses local JWT/business validation before calling `wallet-credit-line-bl`; `getCreditLineForSkyin` delegates authorization to AuthCloud with scope `read:credit-line-id`.
- The QA YAML contains secret values in plain text. They were read only to identify variable names and service destinations; values are intentionally not copied into this document.
- There are source tests for helpers, request wrapper and controller behavior, but `package.json` excludes `controllers/wallet-library-controller.ts` and `loaders/` from coverage collection.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | QA config stores API keys/tokens/JWT secret as plain values. | `configuration-qa-k8s/wallet-api-ms.yml` | Move secrets to Kubernetes Secret/secret manager and keep only references in config. |
| Medium | `WALLET_MS_URL_v2` is loaded but current v2 controller calls still use `WALLET_MS_URL`. | `loaders/bootstrap.ts`, `controllers/wallet-library-controller.ts` | Confirm whether v2 should have a separate downstream URL or remove the unused variable. |
| Medium | Global CORS loader allows `origin: "*"`, while only selected handlers use `CorsOrigin`. | `loaders/cors.ts`, `helpers/cors-origin.ts` | Align CORS policy at the app level or document why public wildcard is required. |
| Medium | Several catch blocks assume `error.response.body` exists, which can throw a second error on network failures. | `controllers/wallet-library-controller.ts` | Normalize error handling through a shared helper with safe optional access. |
| Medium | `isLinkValid()` sends a 403 response for expired links but does not stop the caller; `getLinkFromUrl` continues and calls Wallet after invoking it. | `helpers/verify-link-expiration.ts`, `controllers/wallet-library-controller.ts` | Return a boolean or throw/short-circuit before the downstream call. |
| Medium | `captureOrderFPay` and `captureOrderFPayV2` answer HTTP 200 success even when the downstream call fails. | `controllers/wallet-library-controller.ts` | Confirm gateway contract; otherwise propagate an explicit failure state. |
| Low | `SAFETYPAY_V2` is configured in QA but no direct code use was found in this repo. | `configuration-qa-k8s/wallet-api-ms.yml` | Remove stale config or document the external consumer. |
