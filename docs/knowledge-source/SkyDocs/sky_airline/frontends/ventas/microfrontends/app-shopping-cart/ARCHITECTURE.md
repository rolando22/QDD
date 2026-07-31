# app-shopping-cart
> Version: 1.13.0 | Last updated: 14-06-2026

Carrito visual de compra para venta retail, MMB exchange y parte del checkout. Toma el estado compartido de la seleccion de vuelos, pasajeros, asientos, ancillaries, seguros, descuentos y footer de pago, y lo convierte en el resumen que el usuario ve antes de continuar o pagar.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Mounted by**: `initial-sale` as `@skyairline/app-shopping-cart` on default search, `seats`, `passenger-detail`, `additional-services` and `checkout` routes.
- **Mounted by**: `mmb` as `@skyairline/app-shopping-cart` on dashboard/exchange routes, including `props="showAlert"` for exchange flows.
- **Referenced but not active**: `payment-link` keeps the app commented in `src/microfrontend-layout.html`; `root-public-market` still has a hidden shopping cart placeholder in checkout.
- **I consume browser events**: `cartChange`, `reQuoteCartChange`, `SHOPPING_SEARCH`, `showFeedback` and `selectflight`.
- **I consume shared stores**: `@skyairline/util-shopping-cart`, `@skyairline/util-payment-management-store`, `@skyairline/util-business-store`, `@skyairline/util-sale-core` and, when present, `@skyairline/util-state-mmb`.
- **I call HTTP/Rabbit/Mongo**: none directly. This MFE renders state already prepared by other MFEs and shared utilities.

This repo is a display and payment-footer coordination MFE. Business data comes from shared browser state and CustomEvents, not from a backend API inside this app.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Framework | Vue `^3.2.13` with Composition API |
| MFE | `single-spa-vue` `^2.1.0` / `vue-cli-plugin-single-spa` `~3.3.0` |
| State | Local reactive state + external stores from import map |
| HTTP | No direct HTTP client |
| UI | `@skyairline/designsystem`, Ant Design Vue icons |
| Package name | `@skyairline/app-shopping-cart` |
| Current tag | `v1.13.0` |
| Local branch analyzed | `main` at `5a45a87` |

`repo-detect` classified it as `Frontend (vue-mfe)`: no HTTP framework, messaging or database detected.

---

## Runtime dependencies

| Dependency | Real role in this MFE |
|------------|-----------------------|
| `@skyairline/util-shopping-cart` | Initializes and exposes cart state, selected itinerary/passenger totals and collapse state helpers. |
| `@skyairline/util-payment-management-store` | Shared payment footer state; `app-retail-payment-process` writes terms/buttons/payment slug and this MFE renders/updates them. |
| `@skyairline/util-business-store` | Detects corporate/public-market context and user info for discount messages and `isCorpo`. |
| `@skyairline/util-sale-core` | Provides `getLocalAmount()` for secondary exchange/local currency amount. |
| `@skyairline/util-state-mmb` | Optional MMB airport source; loaded with `require()` and silently ignored when unavailable. |
| `@skyairline/designsystem` | Cart, section, services, totals, toast, modal, alert and button components. |

There is no dedicated `configuration-qa-k8s` YAML for this MFE. The QA runtime entry appears through root import maps, for example `mmb/importmap.json` maps `@skyairline/app-shopping-cart` to `https://app-shopping-cart-qa.skyairline.com/js/app.b6b636ae.js`.

---

## Main structure

```text
src/
├── main.js                         # single-spa bootstrap, Pinia and i18n setup
├── ShoppingCart.vue                # thin wrapper around page/ShoppingCart.vue
├── components/page/ShoppingCart.vue # central cart state, event listeners, totals and render flow
├── components/organisms/
│   ├── SectionCart.vue             # per-itinerary ticket/ancillary/subtotal section
│   ├── PaymentFooter.vue           # shared checkout footer: terms, totals, pay button and third-party containers
│   ├── SectionDiscountByPromocode.vue # Sabre/promocode/payment discount messages
│   ├── TaxesFeer.vue               # taxes and MMB tax details
│   └── ThirdPartyButtonContainers.vue # PayPal / Mercado Pago DOM containers
├── components/molecules/           # small wrappers over design-system details/subtotals/modals
├── constants/airports.js           # airport labels from MMB store, sessionStorage or static JSON
├── lang/                           # local dictionaries for es, en and br/pt
└── utils/                          # viewport helpers and wrappers for external stores
```

---

## CustomEvents

| Event | Direction | Producer / consumer | Payload shape | Effect |
|-------|-----------|---------------------|---------------|--------|
| `cartChange` | Consumed | Produced by shared cart utilities / upstream sale MFEs; direct producer not found in local checked-out source. | `{ itineraries.itineraryParts, total, subTotal, subTaxes, taxes, currency, brands, insurance, sabreSearchDiscount, processPaymentDiscounts, ancillariesDiscounts, ffnPlatinumBenefits, additionalCharges, isItineraryMMB }` | Opens cart state and rebuilds itinerary, taxes, insurance, discounts, total and MMB details. |
| `reQuoteCartChange` | Consumed | `app-retail-payment-process/src/utils/emitShoppingCartEvent.ts` | `{ itineraryParts, subTotal, totalTaxesBreakdown, subTaxes, total, DiscountNotice, currency }` | Replaces fare/tax totals after checkout requote without rebuilding every ancillary field. |
| `SHOPPING_SEARCH` | Consumed | `is-flight-selector/src/utils/eventsModules/searchDispatchEvents.ts` | `{ discount: { going, returning } }` | Switches discount UI for search results that include Sabre discount. |
| `selectflight` | Consumed | `is-flight-selector` and `app-retail-payment-link` | Flight selection payload varies by producer. | Shows feedback toast after a flight selection. |
| `showFeedback` | Consumed | Any MFE can dispatch it. | Boolean in `event.detail`. | Controls generic feedback toast. |

The MFE does not emit business events except through `PaymentFooter`, which calls `$paymentFooter.setPaymentFooterState()` and `$paymentFooter.triggerPayment()` in `@skyairline/util-payment-management-store`.

---

## Main flow

```text
1. Root config mounts `@skyairline/app-shopping-cart` in a two-column layout or hidden MMB container.
2. `main.js` loads local dictionary by URL language segment and mounts `ShoppingCart.vue` through single-spa-vue.
3. `ShoppingCart.vue` calls `onInitShoppingCartUtil()` before mount and waits for browser events/shared-store updates.
4. On `cartChange`, it copies itinerary parts, fares, seats, ancillaries, insurance, taxes, brands, discounts and currency into local reactive state.
5. The cart groups each itinerary into tickets, base ancillaries, seats, paid ancillaries, taxes and subtotals. FFN Platinum benefits are displayed only when the real discount covers at least 90% of the item price.
6. `getLocalAmount()` adds secondary local/exchange amount when available.
7. During checkout, `app-retail-payment-process` writes payment footer state into `util-payment-management-store`; `PaymentFooter.vue` renders terms, PayPal/Mercado Pago containers or the primary pay button.
8. When the user clicks pay, this MFE validates blocking reasons (`no-method`, `incomplete-form`, `terms`) and otherwise calls `$paymentFooter.triggerPayment()`. `app-retail-payment-process` subscribes to that trigger and executes `makePayment()` or `makeBooking18()`.
```

---

## Payment footer contract

| Store field | Written mainly by | Used here for |
|-------------|-------------------|---------------|
| `terms`, `termsAccepted`, `termsDisabled` | `app-retail-payment-process` | Render terms and update accepted state from the cart footer. |
| `showTerms`, `showButtons`, `showAlert` | `app-retail-payment-process` | Decide whether to show footer sections and secure connection alert. |
| `paymentProcessReady` | `app-retail-payment-process` on mount/unmount | Prevent footer from showing before checkout is ready. |
| `paymentSlug` | `app-retail-payment-process` | Switch between regular button, PayPal, PayPal credit and Mercado Pago containers. |
| `paymentBlockedBy` | `app-retail-payment-process` | Display validation modal or terms shake before triggering payment. |
| `triggerPayment` | `app-shopping-cart` | Signals checkout to run payment/booking. |

---

## Environment variables

```text
VUE_APP_IS_LOCAL         # toggles stable hashed SystemJS output vs local output
STANDALONE_SINGLE_SPA   # standalone mode marker; currently only referenced by commented code
```

The `.env.qa`, `.env.stage`, `.env.tsts` and `.env.production` files only set `VUE_APP_IS_LOCAL=false`; `.env.local` sets it to `true`.

---

## Local setup

```bash
npm install
npm run serve
npm run build-qa
npm run lint
```

Runtime depends on import-map externals (`single-spa`, `vue`, design system, cart/payment/business utilities). For meaningful local behavior, those utilities must be provided by the hosting root config or local import map.

---

## Special notes

- README title still says `app-retail-home`; package and remote confirm this repo is `@skyairline/app-shopping-cart`.
- `payment-link` keeps the shopping cart mount commented, so current Payment Link layout does not actively render this MFE despite CSS/mock references.
- `root-public-market` checkout has a `.shopping-cart` placeholder hidden with `display: none`; the cart is not active there yet.
- MMB detection relies on absence of body attribute `#root-config-name` and existing itineraries, while `initial-sale` sets that nonstandard attribute in `index.ejs`.
- Airport labels try `@skyairline/util-state-mmb`, then `sessionStorage.airports`, then static `airports.json`.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | `cartChange` handler assumes `newData.taxes` exists before calling `.flat()`. A partial event can break the cart render. | `src/components/page/ShoppingCart.vue:953` | Guard with `Array.isArray(newData.taxes)` before flattening. |
| Medium | `JSON.parse(window.localStorage.getItem(...))` is executed without guards for malformed values. | `src/components/page/ShoppingCart.vue:888` | Wrap storage parsing in a safe helper and default to `{}`. |
| Medium | Multiple `window.addEventListener()` callbacks are anonymous and not removed on unmount. | `src/components/page/ShoppingCart.vue:889-1092`, `1131` | Store handler references and remove them in `onBeforeUnmount`. |
| Medium | `getFareBasis()` assumes the brand exists before reading `currentBrand.brandName`. | `src/components/page/ShoppingCart.vue:512-517` | Return a fallback label when `brandId` is not found. |
| Low | `sessionStorage.airports` is parsed without catch. | `src/constants/airports.js:18` | Use safe JSON parsing before falling back to static airports. |
| Low | Several local watchers watch refs or props incorrectly and assign the same value back to itself. | `src/components/page/ShoppingCart.vue:1315-1385`, molecule wrappers | Remove redundant watchers or watch the actual prop getter. |
