# app-reservation-order
> Version: 2.10.0 | Last updated: 11-06-2026

Microfrontend Vue que muestra el resultado de una compra despues del pago. Con el `registryId` de la URL consulta el registro de venta, espera hasta que el booking termine, y decide si muestra reserva confirmada, instrucciones de pago pendiente o error.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Mounted by**: `root-public-market` as `@skyairline/purchase-confirmation-mfe` on route `/:language/:homeMarket/booking`.
- **I call**: `initial-sale-registry-management` through APIM `registry-manager/v1/registry/:id`; `brand-products-ms` through APIM `/v1/products/brand`; ButterCMS through `@sky/util-butter-cms`.
- **I use browser/shared state from**: `@skyairline/util-payment-management-store`, `@skyairline/util-business-store`, `@skyairline/util-registry-manager`, `@skyairline/utils-marking-google-analytics`, `@skyairline/util-survey`.
- **Downstream effect from me**: only browser-side navigation/analytics/survey. This MFE does not publish RabbitMQ messages, persist data, or mutate reservation-order services directly.

---

## Stack

- Runtime: Vue 3.2 + single-spa-vue 2.1
- State: Pinia
- HTTP client: `@vueuse/core` `useFetch`
- UI/shared libs: `@skyairline/designsystem`, Ant Design Vue icons, `dayjs`, `vue-i18n`
- Build: Vue CLI 5, SystemJS output (`libraryTarget: system`)
- Package name: `@skyairline/purchase-confirmation-mfe`
- GitLab repo path: `sky_airline/frontends/oda/microfrontends/app-reservation-order`

---

## Main Responsibilities

| Capability | Code path | What it does |
|------------|-----------|--------------|
| Bootstrap as single-spa MFE | `src/main.js` | Registers Vue, i18n and Pinia; injects `isRootCorpo` when the root-config passes `rootConfigName: corporate`. |
| Poll purchase registry | `src/store/bookingStore.js` | Calls `GET /v1/registry/:id` up to 25 times every 4s, then `handleRetryRegistry` can repeat the process up to 5 times every 30s before showing final error. |
| Show successful booking | `src/components/page/ReservationPage.vue` | Renders PNR, contact email, itinerary, passenger/services summary, interline alert, non-core services carousel and survey trigger. |
| Show pending payment | `src/components/page/PendingPage.vue` + `src/utils/pendingStepsFormatter.js` | Converts backend `steps` or payment metadata into user-facing cash / online banking instructions and optionally opens the provider redirection URL. |
| Show error fallback | `src/components/page/ErrorPage.vue` | Sends user back to the home URL or root-config route depending on public/corporate context. |
| Analytics after purchase | `src/utils/handlePurchase.js` | Sends purchase and identify events only when the analytics shared flag is still present and the registry already has reference codes. |

---

## Runtime Flow

```mermaid
sequenceDiagram
    participant Root as root-public-market
    participant MFE as app-reservation-order / purchase-confirmation-mfe
    participant Store as bookingStore
    participant REG as initial-sale-registry-management
    participant CMS as ButterCMS
    participant BRAND as brand-products-ms
    participant GA as utils-marking-google-analytics

    Root->>MFE: Mount route /:language/:homeMarket/booking/:registryId
    MFE->>Store: resetState + fetchTransition()
    Store->>CMS: getPageGlobal("transitions")
    loop poll until fulfillment/time-limit/payment state
        Store->>REG: GET /v1/registry/:registryId
        REG-->>Store: registry/payment payload
    end
    alt ACTIVE + PNR + fulfillmentStatus
        Store->>GA: createPurchaseEvent + sendIdentifyEvent
        MFE->>CMS: getPageGlobal("seccion-servicios-non-core")
        MFE->>BRAND: POST /v1/products/brand
        MFE-->>Root: Render confirmed reservation
    else updateTimeLimitStatus or paymentStatus
        MFE-->>Root: Render pending payment instructions or open provider URL
    else unrecoverable / no payment fallback
        MFE-->>Root: Render error or redirect to purchaseFailedUrl
    end
```

---

## HTTP Dependencies

| Destination | Source config | Endpoint | Used for |
|-------------|---------------|----------|----------|
| `initial-sale-registry-management` via APIM `registry-manager` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_API_SKYAIRLINE_REGISTRY` | `GET /v1/registry/:id` | Retrieve the sale registry and wait for booking/payment terminal state. |
| `brand-products-ms` via APIM | `VUE_APP_API_MANAGEMENT_BASE_URI` | `POST /v1/products/brand` | Resolve brand/product data for the flight summary. |
| ButterCMS global pages | external `@sky/util-butter-cms` | `getPageGlobal("transitions")`, `getPageGlobal("seccion-servicios-non-core")` | Load loader/transition copy and non-core services carousel content. |

`configuration-qa-k8s` has no dedicated YAML for this frontend. Environment-specific frontend values are in `.env.local`, `.env.qa`, `.env.tsts`, `.env.stage` and `.env.production`. The document intentionally does not copy subscription keys from those files.

---

## Views And State Decisions

| View | Condition | Behavior |
|------|-----------|----------|
| `loading` | initial state and retry cycles | Shows `TransitionBase` using copy from ButterCMS `transitions`. Corporate styling is inferred from `util-business-store` or `initialSaleEventContext` in localStorage. |
| `reservation` | `registry.status === "ACTIVE"`, PNR exists, and `registryStatus.lastStatusName === "fulfillmentStatus"` | Shows confirmed reservation, creates analytics purchase event, and fires survey when PNR + first flight departure are available. |
| `pending` | `lastStatusName` is `updateTimeLimitStatus` or `paymentStatus` | Shows formatted payment steps. If no steps exist but a redirection URL exists in metadata/payment store, it redirects or opens the provider flow. |
| `error` | registry cannot be fetched, final retry fails, or no valid fallback exists | Shows generic error and navigates to `VUE_APP_HOME_URL` or `/` in corporate root context. |

---

## Shared Browser Contracts

| Contract | Provider | Usage |
|----------|----------|-------|
| `@skyairline/util-payment-management-store` | shared utility MFE | Reads payment type, update-payment metadata, `redirection_url`, `steps`, `url`, and `purchaseFailedUrl`; clears payment type after failure redirect. |
| `@skyairline/util-business-store` | corporate utility store | Detects corporate/stateportal user to render the loader with corpo mode. |
| `@skyairline/util-registry-manager` | registry utility | Removes stored registry id after the booking flow is initialized. |
| `@skyairline/utils-marking-google-analytics` | analytics utility | Uses `IS_PURCHASE_EXECUTED_FLAG` from localStorage to avoid duplicate purchase events. |
| `@skyairline/util-survey` | survey utility | Creates `INITIAL_SALE_SUCCESS` survey with PNR, departure date and channel when reservation data is complete. |

No `CustomEvent` publication/listening was found in this repo.

---

## Import Map / Root Config

`root-public-market/src/index.ejs` maps:

| Import name | Root-config env key | Local fallback |
|-------------|---------------------|----------------|
| `@skyairline/purchase-confirmation-mfe` | `SKY_APP_PURCHASE_CONFIRMATION` | `http://localhost:8104/js/app.js` |

`root-public-market/src/microfrontend-layout.html` mounts the MFE inside route `booking` and passes `rootConfigName`. The source repo name (`app-reservation-order`) and package/import name (`purchase-confirmation-mfe`) differ; both names should remain in alias memory.

---

## Data Shape Expected From Registry

The UI expects the registry payload, or nested `content.registry` / `content.payment`, to include:

- `status`
- `registryStatus.lastStatusName` and `registryStatus.lastStatusValue`
- `referenceCodes[]`, especially a `PNR`
- `itineraryParts[]`, `passengers[]`, `contact.emails[]`
- `additionalServices.ancillaryOperations` and `additionalServices.seatOperations`
- `paymentDetails.paymentsDetails[0].reference`
- optional `steps` under registry, metadata, payment or content for pending payment rendering
- optional `redirection_url` / `redirectionUrl` / `url` for asynchronous payment provider continuation

---

## Special Notes / Risks

- `README.md` still says `app-retail-home`, so it is not a reliable source for the current repo purpose.
- `.env.*` files contain APIM subscription keys and URLs that are bundled into the frontend build. They are treated as public frontend credentials here, but should not be copied into docs or tickets.
- `src/constants/additionalServices.js` returns early when `data` exists (`if (data) return;`), so pet / unaccompanied-minor warning flags appear unreachable with normal data.
- `ReservationPage.vue` still has `console.log(registry.value)`, which can leak booking details in browser console.
- `TransactionLoader.vue` directly parses `initialSaleEventContext` from localStorage without a try/catch; malformed JSON can break loader setup.
- `registry.js` sends hardcoded `pointOfSale: "CL"` and `homeMarket: "CL"` headers even when the route homemarket can be PE/AR/BR. If APIM/backend relies on these headers, cross-market behavior should be checked.

---

## Local Setup

```bash
npm install
npm run serve:local
npm run build-qa
npm run lint
```

The app is intended to run inside a single-spa root-config. For standalone local mode, use `npm run serve:standalone`.
