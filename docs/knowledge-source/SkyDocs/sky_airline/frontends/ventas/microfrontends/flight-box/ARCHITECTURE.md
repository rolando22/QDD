# flight-box
> Version: 2.20.0 | Last updated: 20-10-2026

Permite buscar vuelos y abrir productos asociados desde home retail, venta inicial y portales corporativos. Conserva el contexto de ruta, fechas, pasajeros y beneficios, y comunica la búsqueda y el fondo visual a los componentes que continúan el viaje.

---

## Document traceability

- **Generated with**: `sky-document-repository-architecture`
- **Skill version**: `2.2.0`
- **LLM**: `unknown-session-model`
- **Verificación de fuentes**: 20-10-2026; refs remotos leídos sin modificar código de aplicación.

| Fuente | Ref | SHA consultado |
|---|---|---|
| `flight-box` | `main` | [`4fd6ec85701184c6aedbd3e34c0dcff3522d01eb`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/flight-box/-/tree/4fd6ec85701184c6aedbd3e34c0dcff3522d01eb) |
| `app-retail-home` | `main` | [`51ef39256113e933844c8eb64f119a9d6ef9bc41`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/app-retail-home/-/tree/51ef39256113e933844c8eb64f119a9d6ef9bc41) |
| `initial-sale` | `main` | [`f8932fa99035d4f407ea63fcd3eda0c095c71af9`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/initial-sale/-/tree/f8932fa99035d4f407ea63fcd3eda0c095c71af9) |
| `is-flight-selector` | `main` | [`bb405a49f7a4e49b21f14c4f71d46c14d544159e`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/is-flight-selector/-/tree/bb405a49f7a4e49b21f14c4f71d46c14d544159e) |
| `configuration-qa-k8s` | `master` | [`f20c2b1d1b42c2e02fe1be6a767864cc79766da7`](https://gitlab.com/sky_airline/integraciones/configuracion/configuration-qa-k8s/-/tree/f20c2b1d1b42c2e02fe1be6a767864cc79766da7) |

---

## Evidence basis

- **Direct source**: `src/components/organisms/controllers/SearchBoxController.vue`, `src/utils/searchBoxAdmin.js` — selección V2/legacy, visibilidad y URLs configuradas desde CMS.
- **Direct source**: `src/stores/searchStore.js:executeSearch` — reconstrucción de query params, descarte de pasajeros/promocode anteriores y emisión/navegación.
- **Direct source**: `src/components/organisms/SearchBoxBaseV2.vue`, `src/utils/eventsModules/searchBoxBackgroundEvents.js` — evento de fondo y selección repetida de tabs externas.
- **Cross-repo evidence**: `app-retail-home/src/components/RHBannerHeader.vue:handleDynamicBackgroundChanged`, layout de `initial-sale` y listeners de `is-flight-selector` — receptor del evento, montaje y búsqueda/selección.
- **QA runtime/config**: no existe YAML dedicado en el árbol QA consultado. `VUE_APP_*`, props y CMS son superficies de configuración; no se asume su valor desplegado.

---

## Position in the system

- **Called by**: `initial-sale` monta `@skyairline/flight-box` en `/` para el selector de vuelos.
- **Retail**: `app-retail-home` consume el evento de fondo V2; el import map efectivo del root retail no fue revalidado.
- **I call**: `aero-path-ways-ms` via APIM path `/<VUE_APP_API_AEROPATH>/v1/aeropathways` and `/<VUE_APP_API_AEROPATH>/v1/getRoutesList`.
- **I call**: `corporate-benefits-bl` via `GET /benefit-assignations/business/:businessId` when corporate benefits are needed.
- **I call**: `business-redirection` via `GET`, `POST` and `PATCH` to create/load corporate redirection context.
- **I call**: `business-login` via `POST /auth/redirect` before opening group quote from corporate context.
- **I call**: `ButterCMS` page/global content through `@sky/util-butter-cms` for multilanguage labels and page-error/config flags.
- **I call**: `Unleash proxy` to enable group-quote tabs by homemarket and corporate/retail context.
- **Downstream from me**: `app-retail-home` receives browser event `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` from the V2 box to choose the retail banner background for `flights` or `packages`.
- **Downstream from me**: `is-flight-selector` / downstream initial-sale MFEs react to browser event `SEARCH_FLIGHT` with origin, destination, dates and passengers.
- **Eventos de entrada**: conserva listeners de búsqueda/selección; el emisor específico de payment-link no se revalidó en esta actualización.

---

## Stack

| Component | Technology |
|-----------|------------|
| Framework | Vue 3.5 + Composition API |
| MFE | single-spa-vue 2.1 |
| State | Pinia 2.1 |
| HTTP | Axios 1.15 and `AxiosCustomInstance` from `@skyairline/util-business-common` |
| Feature flags | `@unleash/proxy-client-vue` and `featureFlagsService` from `@skyairline/util-sale-core` |
| Shared stores/events | `@skyairline/util-business-store`, `@skyairline/util-business-events`, `@skyairline/util-sale-core` |
| CMS | `@sky/util-butter-cms` |
| Package name | `@skyairline/flight-box` |
| Local dev | `npm run serve` on Vue CLI; fallback import-map URL in retail is `http://localhost:8084/js/app.js` |

---

## External dependencies (HTTP)

| Service | Config key URL | URL in env | When called |
|---------|----------------|------------|-------------|
| `aero-path-ways-ms` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_API_AEROPATH` | Base/ruta de `VUE_APP_*`, dependiente del build | `retrieveAirports()` calls `GET v1/aeropathways` to load airport catalog by channel. |
| `aero-path-ways-ms` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_API_AEROPATH` | same APIM base | `retrieveRouteList()` calls `GET v1/getRoutesList` to validate available origin/destination pairs. |
| `corporate-benefits-bl` | `VUE_APP_CORPORATE_BENEFITS_BL_BASE_URI` | `/corp-benefits-bl/v1` | Corporate flow loads benefit assignations for the selected business. |
| `business-redirection` | `VUE_APP_BUSINESS_REDIRECTION_BASE_URI` | `/business-redirection/redirection` | Corporate search creates, loads or patches redirection id and benefit assignment. |
| `business-login` | `VUE_APP_BUSINESS_LOGIN_BASE_URI` | `/business/login` | Group quote from corporate calls `POST /auth/redirect` before opening group quote. |
| `ButterCMS` | `VUE_APP_BUTTER_PROJECT_ID` | `flight_box` | Loads page/global labels and `page-error-hive` / `configuration-global` CMS flags. |
| `Unleash proxy` | `VUE_APP_UNLEASH_PROXY_URL` | environment-specific proxy URL | Initializes client-side flags and group-form tab toggles. |
| `Despegar packages` | ButterCMS `header.search_box_admin.paquetes_de_viajes_url` en V2; valores alternativos definidos en `searchBoxAdmin.js` y `buildURL.js` | URL configurable por CMS/mercado | Abre búsqueda de vuelo+hotel. |
| `Booking.com` | CMS `header.search_box_admin.hoteles_url` en V2; alternativa en `buildURL.js` | URL configurable | Hotels tab opens external partner URL. |
| `Rentalcars` | CMS `header.search_box_admin.autos_url` en V2; alternativa en `buildURL.js` | URL configurable | Cars tab opens external partner URL. |

No dedicated `configuration-qa-k8s` YAML was found for `flight-box`; this frontend is configured through `.env.*` files and root-config import-map variables.

---

## Feature Flags

| Flag | System | Effect when ON |
|------|--------|----------------|
| `search_box_v2` | `featureFlagsService` from `util-sale-core` | Selecciona `SearchBoxBaseV2`; el contexto corporativo fuerza legacy. En V2 también consulta el administrador de tabs en CMS. |
| `VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_CORPO_CL` | Unleash proxy | Shows group quote tab for corporate Chile when user role is allowed. |
| `VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_CORPO_PE` | Unleash proxy | Shows group quote tab for corporate Peru when user role is allowed. |
| `VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_RETAIL_CL` | Unleash proxy | Shows group quote tab for retail Chile. |
| `VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_RETAIL_PE` | Unleash proxy | Shows group quote tab for retail Peru. |
| CMS page `page-error-hive` field `flag` | ButterCMS | If active, search redirects to `/<lang>/<homeMarket>/page-error` instead of continuing. |
| CMS page `configuration-global.feature_flags` | ButterCMS | Legacy CMS flags available through `allowsFlags()`. |

### Administrador de tabs en ButterCMS

`src/utils/searchBoxAdmin.js:getSearchBoxAdmin` consulta la página `header`, campo `search_box_admin`. Los campos `active_paquetes_de_viajes`, `active_hoteles`, `active_autos` y `active_cotiza_grupos` controlan visibilidad; `paquetes_de_viajes_url`, `hoteles_url`, `autos_url` y `cotiza_grupos_url` aportan destinos. La visibilidad V2 también comprueba URL cuando corresponde; los defaults están en `SearchBoxController.vue` y `searchBoxAdmin.js`.

`getHeader` reutiliza una promesa a nivel del módulo: una edición del CMS no implica refresco inmediato de una pestaña/módulo ya cargado. Los flags y el contenido remoto son configurables; su activación efectiva no se deduce del código.

---

## Environment variables

```text
VUE_APP_IS_LOCAL                         # local/remote mode switch
VUE_APP_API_SKYAIRLINE_BASE_URI          # APIM base host
VUE_APP_API_AEROPATH                     # aeropath path segment
VUE_APP_AEROPATH_SUSCRIPTION_KEY         # APIM subscription key for aeropath
VUE_APP_AEROPATH_ROUTES_AUTH             # aeropath routes auth header value
VUE_APP_AEROPATH_ROUTES_XAPIKEY          # aeropath routes x-api-key
VUE_APP_AEROPATH_AIRPORTS_AUTH           # aeropath airports auth header value
VUE_APP_AEROPATH_AIRPORTS_XAPIKEY        # aeropath airports x-api-key
VUE_APP_CORPORATE_BENEFITS_BL_BASE_URI   # corporate benefits base path
VUE_APP_CORPORATE_BENEFITS_BL_SUSCRIPTION_KEY
VUE_APP_BUSINESS_REDIRECTION_BASE_URI    # business redirection base path
VUE_APP_BUSINESS_REDIRECTION_SUSCRIPTION_KEY
VUE_APP_BUSINESS_LOGIN_BASE_URI          # business login base path
VUE_APP_ROOT_BUSINESS_BASE_URI           # fallback URL for corporate portal
VUE_APP_GROUPS_BASE_URI                  # group quote URL
VUE_APP_BUTTER_PROJECT_ID                # ButterCMS labels project, `flight_box`
VUE_APP_DATALAYER_ENV                    # analytics environment
VUE_APP_UNLEASH_PROXY_URL
VUE_APP_UNLEASH_PROXY_CLIENT_KEY
VUE_APP_UNLEASH_APP_NAME
VUE_APP_UNLEASH_REFRESH_INTERVAL
VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_CORPO_CL
VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_CORPO_PE
VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_RETAIL_CL
VUE_APP_UNLEASH_SHOW_GROUP_FORM_TAB_RETAIL_PE
```

Secret-like values exist in `.env.*`; this document records only variable names.

---

## Main structure

```text
src/
|-- main.js                              # single-spa bootstrap, Pinia, i18n, Unleash plugin and injected props
|-- FlightBox.vue                        # waits for feature flags/dictionary before rendering search UI
|-- page/SearchFlightBox.vue             # orchestrates loading airports, routes, benefits, redirection and event listeners
|-- components/organisms/controllers/
|   `-- SearchBoxController.vue          # chooses V2/legacy search box and computes tabs by retail/corpo context
|-- components/organisms/
|   |-- SearchBoxBase.vue                # legacy design-system search box wrapper
|   |-- SearchBoxBaseV2.vue              # V2 design-system search box wrapper
|   `-- tabs/
|       |-- SearchFlight.vue             # legacy flight tab
|       |-- SearchFlightV2.vue           # V2 flight tab and main search submit flow
|       `-- SearchPackages.vue           # flight+hotel package URL builder
|-- services/
|   |-- airports_routes.js               # aeropathways and route-list HTTP calls, session cache
|   |-- corporate_benefits_bl.js         # benefit assignations by business
|   |-- business_redirection.js          # create/load/patch corporate redirection
|   `-- business_login.js                # group quote redirect preflight
|-- stores/
|   |-- searchStore.js                   # query params, pax/date state, SEARCH_FLIGHT dispatch
|   |-- settingsBoxStore.js              # layout state, airports/routes and active tab
|   |-- featureFlagStore.js              # waits for Unleash readiness with timeout
|   |-- groupQuote.js                    # group quote tabs and redirection
|   `-- corporate/                       # benefits and redirection corporate state
|-- lang/index.js                        # ButterCMS multilanguage labels
`-- utils/eventsModules/                 # browser CustomEvent dispatch/listen helpers
```

`src/utils/searchBoxAdmin.js` resuelve el administrador CMS; `src/utils/eventsModules/searchBoxBackgroundEvents.js` publica el cambio de fondo V2.

---

## CustomEvents

| Event | Direction | When used | Payload |
|-------|-----------|-----------|---------|
| `SEARCH_FLIGHT` | emits and listens | Emitted by `searchStore.executeSearch()` when no external `initialSaleUrl` is configured. Also listened by `SearchFlightBox` to reload card/date state after a search. | Query params plus `isCarousel` and `isReturn`. Includes origin, destination, dates, flight type, pax and promo code when present. |
| `selectflight` | listens | Used after a downstream flight is selected; if round trip and not return segment, the card switches to return-flight mode. | Expected `detail.segmentInfo.info.isReturn`. |
| `deselectflight` | listens | Restores outbound card state when selection is cleared. | Not interpreted beyond event occurrence. |
| `checkHasFlights` | listens | Updates `hasFlights` UI state from downstream search result. | Boolean-like detail value. |
| `newFlightSearch` | listens | Reopens card/stretch search box from external UI. | Not interpreted. |
| `displayAlternativeItineraries` | listens | Enables alternative-date mode when no results are found. | `{ departureDateSearched, returnDateSearched, hasResults, isReset, isSearchCompletedNoResults }`. |
| `updateAlternativeItineraries` | listens | Switches title/card to return leg in alternative itinerary flow. | `{ isRoundTrip }`. |
| `bannerHasLoaded` | listens | Retail waits for `#rh-banner-header` before teleporting the search box. | Not interpreted. |
| `SET_REDIRECTION_DATA` | listens through `mitt` | Parent corporate/root flow can inject redirection data directly. | Redirection payload with optional `benefit_assignation`. |
| `SEARCH_FLIGHT_DATA` | emits through `mitt` | After loading corporate redirection, notifies business event bus that search data is ready. | No explicit payload. |
| `GROUP_REDIRECTION_RESPONSE_ERROR` | emits through `mitt` | Group quote redirect preflight fails. | No explicit payload. |
| `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` | emits | V2 box mounts or switches between `flights` and `flightspackages`; `app-retail-home` is the confirmed listener. | `{ boxVersion: 'v2', product: 'flights' \| 'packages', activeTabHash, source: 'flight-box', timestamp }`. |

---

## Main flow

1. Root config mounts `@skyairline/flight-box` and may pass `flightBoxProps` such as `initialSaleUrl`, `isRetail`, title visibility or sticky options.
2. `main.js` injects Pinia, i18n, Unleash and `flightBoxProps`; `FlightBox.vue` waits for Unleash readiness and ButterCMS dictionary load.
3. `SearchFlightBox.vue` loads corporate redirection if the URL has `redirection`, otherwise benefits when `isCorpo` is true.
4. The MFE waits one second, then loads airports and route list from aeropath. El TTL se define por la constante `FIVE_MINUTES` de `airports_routes.js`, no por config server; aeropuertos también verifica el canal y rutas usa su propia entrada de caché.
5. `SearchBoxController.vue` reads `search_box_v2` and chooses V2 or legacy UI. El contexto corporativo fuerza legacy; en V2 las tabs y sus URLs dependen de `header.search_box_admin` en ButterCMS.
6. The V2 box emits `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` on mount and on an eligible tab change; `app-retail-home` uses its `flights`/`packages` payload to change the banner background.
7. User selects origin, destination, dates, passengers and optional promo code. The component validates route/date/pax and checks ButterCMS page-error flag.
8. In corporate mode, it creates or updates `business-redirection`, stores `redirection` in search state and updates shared business store with selected benefit assignment.
9. It writes `initialSaleEventContext` to `localStorage`, updates URL query params, registers analytics, and either:
   - dispatches `SEARCH_FLIGHT` in the current root, or
   - navigates to `flightBoxProps.initialSaleUrl` preserving `<lang>/<homeMarket>` and query string.
10. `executeSearch()` preserves non-search URL parameters but drops any stale `promoCode`; downstream initial-sale MFEs consume the resulting query params/event data and emit `selectflight`, `deselectflight` or alternative-itinerary events back to update the card state.

```mermaid
sequenceDiagram
    participant ROOT as initial-sale/retail root-config
    participant FB as flight-box
    participant CMS as ButterCMS
    participant AERO as aero-path-ways-ms
    participant CORP as business services
    participant NEXT as downstream initial-sale MFEs

    ROOT->>FB: mount @skyairline/flight-box with props
    FB->>CMS: load labels + page-error/config flags
    FB->>AERO: GET v1/aeropathways
    FB->>AERO: GET v1/getRoutesList
    alt corporate/redirection
        FB->>CORP: GET/POST/PATCH business-redirection
        FB->>CORP: GET corporate benefits
    end
    FB->>FB: validate origin, destination, dates, pax, promo
    FB-->>NEXT: CustomEvent SEARCH_FLIGHT or navigate with query params
    NEXT-->>FB: selectflight / deselectflight / alternatives events
```

---

## Local setup

```bash
npm install
npm run serve          # QA mode
npm run serve:stage
npm run serve:standalone
npm run build-qa
npm run lint
```

There is no repo-specific QA YAML. Runtime values come from `.env.*` and from the root-config import-map variable `SKY_APP_FLIGHT_BOX`.

---

## Special notes

- `flight-box` and `app-public-market-flight-box` are separate GitLab projects. This document maps the exact repository `sky_airline/frontends/ventas/microfrontends/flight-box`; `app-public-market-flight-box` remains a detected candidate/alias for the B2B public-market variant, not a replacement.
- `retrieveAirports()` changes channel based on `util-business-store.$userInfo.portal`: `stateportal` becomes `PORTALESTADO`, otherwise `WEB`.
- The search box can teleport into `#rh-banner-header` for retail, which couples render timing to a DOM element emitted by the retail banner/header.
- The MFE keeps compatibility with legacy browser events from payment-link and initial-sale, which is why event names are mixed case (`SEARCH_FLIGHT`, `selectflight`, `deselectflight`).

### Procedencia de tiempos

- Refresco de Unleash: intervalo **N** desde `VUE_APP_UNLEASH_REFRESH_INTERVAL`, consumido en `src/main.js`; puede variar por build/ambiente.
- Espera de inicialización de flags: límite definido en código por `featureFlagStore.js:init`; libera la espera tanto por readiness/error como por timeout.
- Caché de aeropuertos/rutas: TTL definido por `FIVE_MINUTES` en `airports_routes.js`; no es un cron ni un tiempo leído desde configuración externa.
- La carga inicial y la emisión posterior a actualizar query params tienen pausas de implementación en `SearchFlightBox.vue` y `searchStore.js`; no son SLA ni frecuencias de actualización del backend.

### Evidencia pendiente

Las rutas HTTP de servicios corporativos/aeropath se confirmaron como llamadas de este cliente; sus receptores y el mapeo APIM efectivo no se revalidaron. El contrato `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` sí se verificó en ambos lados: emisor V2 y `app-retail-home/src/components/RHBannerHeader.vue:handleDynamicBackgroundChanged` (acepta `boxVersion: v2` y productos `flights`/`packages`). Las URLs y flags de los ambientes requieren verificación independiente del build desplegado.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | `removeHandlerListener()` cannot remove handlers registered by `addHandlerListener()` because the add function wraps the callback in a new async function. Long-lived mounts can leak listeners for `newFlightSearch` and alternatives events. | `src/utils/eventsModules/searchListenerEvents.js`, `src/page/SearchFlightBox.vue` | Return the wrapped handler from `addHandlerListener()` or use `useEventListener` consistently. |
| Medium | Route filtering can throw when an origin has no entry: `const [{ destinations }] = routes.filter(...)`. | `src/services/airports_routes.js` | Use `find()` with a guard and return an empty list when the route is absent. |
| Low | `JSON.parse()` reads `sessionStorage.hasFlights` and `localStorage.alternativesHandle` without guards. Empty or malformed storage can break mount. | `src/page/SearchFlightBox.vue` | Wrap parsing with safe helper and defaults. |
