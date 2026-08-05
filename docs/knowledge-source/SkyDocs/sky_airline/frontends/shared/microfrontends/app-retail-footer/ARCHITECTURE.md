# app-retail-footer
> Version: 1.4.0 | Last updated: 12-06-2026

Footer retail compartido para las experiencias publicas y de venta de SKY. Renderiza navegacion, logos, redes sociales, links legales, textos corporativos y monto referencial en soles a partir de contenido CMS, con una variante compacta para Initial Sale y exchange de MMB.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `initial-sale` root-config as always-mounted `@sky/app-retail-footer` under `/:language/:homeMarket/*`; it passes `isInitialSale`, so the footer uses its compact version inside the sales flow.
- **Called by**: `retail` root-config in `_release-rpp/retail` as always-mounted `@sky/app-retail-footer`; the root wraps it in `.footer-wrapper` with static min-height to reduce CLS before the MFE finishes loading.
- **I call**: `util-butter-cms` to load page `footer` with `levels: 5`.
- **I call**: `util-sale-core` to format the referential Peruvian currency amount through `getLocalAmount(1)`.

This is a shared Vue MFE. It has no own HTTP API, RabbitMQ, MongoDB or dedicated QA Kubernetes YAML.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Runtime | Node.js 14 (`.nvmrc`) |
| Framework | Vue `^3.0.0` + Composition API |
| MFE | `single-spa-vue` `^2.1.0`, Webpack output `libraryTarget: "system"` |
| State | Pinia `^2.1.4` |
| UI | Ant Design Vue `^2.2.8`; CSS local in `Footer.vue` |
| CMS/config | `@sky/util-butter-cms` |
| Sales utility | `@skyairline/util-sale-core` |
| Package name | `@sky/app-retail-footer` |

`package.json` declares import-map families for initial-sale, retail, business root, WCI, flight-status, payment-link, MMB, CDA and public-market initial-sale, so the same footer bundle is intended to run across several root-configs.

---

## External dependencies

| Service / package | Contract | When called |
|-------------------|----------|-------------|
| `@sky/util-butter-cms` | `getPage({ name: "footer", levels: 5 })` | Before mount, loads logo, navigation columns, payment/media middle section, social networks, footer links, company details and referential currency text. |
| `@skyairline/util-sale-core` | `getLocalAmount(1)` | During render, returns formatted local amount only when the URL/home market should show Peruvian currency. The exchange-rate source is owned by `util-sale-core`. |

Runtime URLs are supplied by host import maps. In local retail root-config, `_release-rpp/retail/src/index.ejs` maps `@sky/app-retail-footer` through `SKY_APP_FOOTER`, falling back to `http://localhost:8084/js/app.js`.

---

## Environment variables

```text
STANDALONE_SINGLE_SPA  # Present in .env.standalone for local standalone mode.
```

No dedicated `configuration-qa-k8s` YAML was found for this MFE. Deployment/runtime URLs are controlled by the root-config import maps, not by a service YAML for this repo.

---

## Main structure

```text
src/
├── main.js             # single-spa-vue lifecycle; installs Pinia and forwards isInitialSale prop.
├── Footer.vue          # Renders full footer or compact footer; listens to popstate and calls util-sale-core.
└── store/
    └── index.js        # Pinia store; loads ButterCMS page footer and derives display models.
```

---

## CustomEvents

No `CustomEvent` publication or consumption was found. The only browser event handled by the MFE is `popstate`, used to refresh `location.host` and `location.pathname` in the Pinia store.

---

## Main flow

1. A root-config mounts `@sky/app-retail-footer` globally. `initial-sale` passes `isInitialSale`; retail public market mounts it without props.
2. `main.js` creates the Vue 3 single-spa app, installs Pinia and forwards `isInitialSale` into `Footer.vue`.
3. `Footer.vue` sets `isInitialSale` in the store when the prop is true, then calls `store.initStore()`.
4. The store calls `@sky/util-butter-cms.getPage({ name: "footer", levels: 5 })`.
5. The CMS response is split into navigation columns, middle payment/media blocks, social networks, legal/footer links, company details and referential currency text.
6. The template renders the full footer unless `getIsFlatVersion` is true.
7. `getIsFlatVersion` is true for Initial Sale, or for MMB exchange when the store location indicates host `mmb`/`localhost` and pathname contains `exchange`.
8. The template calls `getLocalAmount(1)` from `util-sale-core`; when the current URL qualifies for Peruvian currency, it shows the referential text and formatted `S/` amount.

```mermaid
sequenceDiagram
    participant Root as initial-sale / retail root-config
    participant Footer as app-retail-footer
    participant Store as Pinia store
    participant CMS as util-butter-cms
    participant SaleCore as util-sale-core

    Root->>Footer: Mount @sky/app-retail-footer
    Root->>Footer: Prop isInitialSale when sales flow
    Footer->>Store: setIsInitialSale(), initStore()
    Store->>CMS: getPage({ name: "footer", levels: 5 })
    CMS-->>Store: logo, navigation, links, social, company text
    Footer->>SaleCore: getLocalAmount(1)
    SaleCore-->>Footer: formatted PEN amount or undefined
    Footer-->>Root: Render full or compact footer
```

---

## Local setup

```bash
npm install
npm run serve              # Vue CLI dev server
npm run serve:standalone   # standalone single-spa mode
npm run build
npm run lint
```

---

## Special notes

- **CLS handling is split between MFE and root-configs**: version `1.4.0` added explicit image dimensions in this MFE, while `_release-rpp/retail` wraps the footer with static min-height to reserve space before async mount.
- **Compact footer has two triggers**: `isInitialSale` from root-config props and MMB exchange route detection from browser location.
- **CMS shape is strict**: `initStore()` destructures nested `footer_middle.footer_middle` and `footer_social_networks.footer_social_networks`, so a CMS shape change can blank the footer after the catch logs the error.
- **Referential currency is display-only here**: the MFE requests `getLocalAmount(1)` only to show the conversion label/value; the exchange-rate fetch/cache behavior belongs to `util-sale-core`.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | MMB exchange flat mode is not initialized on first render. `location.host/pathname` start empty and `setLocation()` is only attached to `popstate`, so direct entry to an exchange URL can render the full footer until browser history changes. | `src/store/index.js:15`, `src/store/index.js:64`, `src/Footer.vue:25` | Call `store.setLocation()` during mount/before mount before evaluating `getIsFlatVersion`. |
| Medium | CMS response destructuring is all-or-nothing. If one nested field such as `footer_middle.footer_middle` is missing, the catch logs the error and no partial footer data is applied. | `src/store/index.js:78` | Use optional chaining/default arrays per CMS block and preserve any valid sections. |
| Low | Runtime warnings are emitted in production when CMS loading fails. | `src/store/index.js:103` | Route errors through the shared observability/logging pattern or suppress noisy console output in production builds. |
| Low | `CHANGELOG.md` records version `1.4.0` with date `2026-08-06`, which is after this run date even though the current commit is from `2026-06-08`. | `CHANGELOG.md:21` | Confirm whether the release date should be `2026-06-08` or whether the tag date is intentionally future-dated. |
