# util-business-events
> Version: 0.8.0 | Last updated: 17-06-2026

`util-business-events` publishes the shared in-browser event bus used by corporate
and retail MFEs to coordinate login, logout, corporate redirection, flight search
reloads and small UI handoffs without coupling those MFEs directly to each other.
It does not call backend services by itself; it exposes a singleton `mitt` bus and
named event constants consumed by other browser bundles.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `root-public-market` and `mmb` import maps load `@skyairline/util-business-events` as a SystemJS/browser utility bundle.
- **Called by**: `app-business-login` emits login, JWT and logout events and uses local string events for password recovery and contact modal interactions.
- **Called by**: `flight-box` emits and consumes corporate redirection/search events and passes the `LOGOUT` event into `AxiosCustomInstance`.
- **Called by**: `is-flight-selector` listens for `SEARCH_FLIGHT_DATA` to rerun flight availability after corporate redirection data is loaded.
- **Called by**: `app-retail-payment-process` and `mmb-dashboard` pass the bus to `AxiosCustomInstance` so HTTP 401 responses can emit `LOGOUT`.
- **I call**: none. The utility has no HTTP client, RabbitMQ integration, persistence or external service side effect.
- **Downstream from me**: MFEs listening to `mitt` events in the same browser session.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Runtime | Browser/SystemJS utility bundle |
| MFE contract | `webpack-config-single-spa-ts` 4.0 |
| Event bus | `mitt` 3.0 |
| Language | TypeScript 4.3 |
| Build | Webpack 5.75 |
| CI image | `node:14.16.1-alpine` |
| Package name | `@skyairline/util-business-events` |
| Main bundle | `skyairline-util-business-events.js` |
| Local dev | `npm run start` on port `8087`; `root-public-market` local fallback uses port `8090` |

No dedicated `configuration-qa-k8s` YAML was found for this frontend utility. The
bundle is resolved by import maps/root-config environment variables.

---

## Exported contract

| Export | Event value | Confirmed current use |
|--------|-------------|-----------------------|
| `mitt` | singleton `eventBusMitt` | Shared event bus passed between MFEs and `AxiosCustomInstance`. |
| `LOGIN_RESPONSE` | `LOGIN_RESPONSE` | `app-business-login` emits the login token after successful corporate login. |
| `JWT_ERROR` | `JWT_ERROR` | `app-business-login` emits `true` when token parsing fails. |
| `LOGOUT` | `LOGOUT` | `app-business-login`, `flight-box`, `app-retail-payment-process` and `mmb-dashboard` use it as the common logout/401 event. |
| `SET_REDIRECTION_DATA` | `SET_REDIRECTION_DATA` | `flight-box` listens for external corporate redirection data and loads benefits/search context from it. |
| `SEARCH_FLIGHT_DATA` | `SEARCH_FLIGHT_DATA` | `flight-box` emits it after redirection load; `is-flight-selector` listens and reloads availability. |
| `READ_NOTIFICATIONS` | `READ_NOTIFICATIONS` | Exported, but no current local consumer was found in the scanned checkouts. |
| `GET_REDIRECTION_DATA` | `GET_REDIRECTION_DATA` | Exported, but no current local consumer was found in the scanned checkouts. |
| `CREDIT_LINE_RELOAD` | `CREDIT_LINE_RELOAD` | Exported, but no current local consumer was found in the scanned checkouts. |
| `PAYMENTLINK_REDIRECT` | `PAYMENTLINK_REDIRECT` | Exported, but no current local consumer was found in the scanned checkouts. |

Additional string-only events are used by consumers without exported constants:
`modalContactVisible`, `showPasswordRecovery`, and `GROUP_REDIRECTION_RESPONSE_ERROR`.

---

## Main event flows

### Corporate login and token handling

```mermaid
sequenceDiagram
    participant Login as app-business-login
    participant Store as util-business-store
    participant Bus as util-business-events/mitt
    participant Consumers as other corporate MFEs

    Login->>Login: login() and parseToken()
    alt token parse fails
        Login->>Bus: emit(JWT_ERROR, true)
    else token valid
        Login->>Store: set user/session data
        Login->>Bus: emit(LOGIN_RESPONSE, token)
        Bus-->>Consumers: token/session event available in browser
    end
```

### Logout on invalid corporate/session state

```mermaid
sequenceDiagram
    participant Consumer as MFE using AxiosCustomInstance
    participant Common as util-business-common
    participant Bus as util-business-events/mitt
    participant Login as app-business-login

    Consumer->>Common: new AxiosCustomInstance(..., { mitt, type: LOGOUT })
    Common->>Consumer: axios instance
    Consumer->>API: request
    API-->>Common: 401
    Common->>Bus: emit(LOGOUT)
    Login->>Bus: emit(LOGOUT) when payment-link route is invalid
```

The bus only transports the event; the final session cleanup/navigation depends
on each importing MFE.

### Corporate redirection into flight search

```mermaid
sequenceDiagram
    participant Origin as Corporate/payment-link caller
    participant Bus as util-business-events/mitt
    participant Box as flight-box
    participant Selector as is-flight-selector

    Origin->>Bus: emit(SET_REDIRECTION_DATA, redirectionData)
    Box->>Bus: on(SET_REDIRECTION_DATA)
    Box->>Box: stores redirection, benefit assignment and corporate body class
    Box->>Bus: emit(SEARCH_FLIGHT_DATA)
    Selector->>Bus: on(SEARCH_FLIGHT_DATA)
    Selector->>Selector: getFlightsData()
```

---

## Consumers and event usage

| Consumer | Event usage | Business effect |
|----------|-------------|-----------------|
| `app-business-login/src/views/Login.vue` | Emits `JWT_ERROR` and `LOGIN_RESPONSE`. | Publishes corporate login outcome to other browser bundles. |
| `app-business-login/src/router/index.js` | Emits `LOGOUT` when a payment-link URL is not accepted after login. | Forces session invalidation/navigation instead of continuing a wrong payment link. |
| `app-business-login/src/components/RegisterSection.vue` | Emits `modalContactVisible`. | Opens the contact/info modal from the registration section. |
| `app-business-login/src/components/register-business/RegisterBusinessDrawer.vue` | Emits `showPasswordRecovery`. | Reopens password recovery when business registration closes with selected SKY errors. |
| `app-business-login/src/components/LoginForm.vue` | Listens/offloads `showPasswordRecovery`. | Shows password recovery drawer without direct component coupling. |
| `flight-box/src/page/SearchFlightBox.vue` | Listens `SET_REDIRECTION_DATA`, emits `SEARCH_FLIGHT_DATA`. | Loads corporate redirection context and tells availability to search again. |
| `flight-box/src/stores/groupQuote.js` | Emits `GROUP_REDIRECTION_RESPONSE_ERROR`. | Signals group quote redirection failures. Current local scanned code did not show a listener. |
| `flight-box` HTTP services | Pass `LOGOUT` into `AxiosCustomInstance`. | 401 from business/corporate APIs can trigger a shared logout event. |
| `is-flight-selector/src/components/organisms/CardsFlightSelector.vue` | Listens `SEARCH_FLIGHT_DATA`. | Refreshes flight availability after corporate redirection/search context changes. |
| `app-retail-payment-process` HTTP clients | Pass `LOGOUT` into `AxiosCustomInstance`. | 401 from business users/bookings/credit line APIs can trigger shared logout. |
| `mmb-dashboard` business-redirection client | Passes `LOGOUT` into `AxiosCustomInstance`. | 401 from business redirection API can trigger shared logout. |

---

## Environment variables

`util-business-events` itself does not read runtime `process.env` values in `src`.
It is exposed by root/import-map configuration:

```text
SKY_APP_UTIL_BUSINESS_EVENTS  # root-public-market import-map URL for @skyairline/util-business-events
```

Known resolved QA import-map URLs:

```text
https://util-business-events-qa.skyairline.com/skyairline-util-business-events.js
```

---

## Main structure

```text
src/
├── skyairline-util-business-events.ts  # public exports: mitt singleton and event constants
├── mitt.ts                             # creates the shared mitt instance
└── declarations.d.ts                   # asset module declarations for webpack/typescript
```

---

## CustomEvents / in-browser events

| Event | Producer | Consumer | Payload |
|-------|----------|----------|---------|
| `LOGIN_RESPONSE` | `app-business-login` | Not confirmed in currently scanned local checkouts | login token string |
| `JWT_ERROR` | `app-business-login` | Not confirmed in currently scanned local checkouts | `true` |
| `LOGOUT` | `app-business-login`; `AxiosCustomInstance` consumers on 401 | Depends on importing MFEs; local consumers pass the bus into common wrapper | no fixed payload |
| `SET_REDIRECTION_DATA` | Corporate/payment-link caller, not fully confirmed from local source | `flight-box` | redirection data object or falsy value |
| `SEARCH_FLIGHT_DATA` | `flight-box` | `is-flight-selector` | no fixed payload |
| `modalContactVisible` | `app-business-login/RegisterSection` | initialized in `mitt.ts`, but no meaningful side effect there | boolean |
| `showPasswordRecovery` | `app-business-login/RegisterBusinessDrawer` | `app-business-login/LoginForm` | no payload |
| `GROUP_REDIRECTION_RESPONSE_ERROR` | `flight-box/groupQuote` | No local listener found in scanned checkouts | no payload |

---

## Notes and detected problems

| Severity | Finding | Evidence | Impact |
|----------|---------|----------|--------|
| Medium | Several exported constants have no confirmed current local consumers. | `READ_NOTIFICATIONS`, `GET_REDIRECTION_DATA`, `CREDIT_LINE_RELOAD`, `PAYMENTLINK_REDIRECT` are exported but not found in scanned local source. | The public contract may contain stale events; removing them still requires cross-environment verification. |
| Medium | Some active events are string literals instead of exported constants. | `modalContactVisible`, `showPasswordRecovery`, `GROUP_REDIRECTION_RESPONSE_ERROR`. | Typos are not caught by TypeScript and are hard to trace across MFEs. |
| Medium | `mitt.off("showPasswordRecovery")` is called without the original handler reference. | `app-business-login/src/components/LoginForm.vue`. | With `mitt`, removing without the exact handler may not clean up the listener as intended. |
| Low | `mitt.ts` registers `modalContactVisible` with a handler that only returns the boolean. | `eventBusMitt.on("modalContactVisible", (isVisible) => { return isVisible; })`. | It looks like a placeholder and does not document or enforce a real side effect. |
| Low | No source tests were found for the event contract. | `rg` found no `describe/it/test` files in this repo. | Changes to event names or exports can break consumers without local safety net. |
| Low | README is the default GitLab scaffold. | `README.md` does not describe the event contract. | New maintainers must infer behavior from source and consumers. |

---

## Open questions

- Which MFE currently listens to `LOGIN_RESPONSE`, `JWT_ERROR` and `LOGOUT` in deployed environments if the local checked-out consumers do not show all listeners?
- Is `GROUP_REDIRECTION_RESPONSE_ERROR` intentionally fire-and-forget, or is a listener missing from the local checkouts?
- Should string-only events become exported constants to make the contract searchable and type-checkable?
