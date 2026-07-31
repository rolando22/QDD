# app-retail-header
> Version: 1.8.0 | Last updated: 11-06-2026

Header retail compartido para las experiencias publicas y de venta de SKY. Muestra logo, menu CMS, canales de contacto, selector de homemarket/idioma y acceso de usuario; tambien decide si abre el login legacy, redirige al login nuevo o envia al usuario a perfil, wallet o Sky Plus.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `initial-sale` root-config as always-mounted `@sky/app-retail-header` under `/:language/:homeMarket/*`.
- **Called by**: `retail` root-config in `_release-rpp/retail` as always-mounted `@sky/app-retail-header`; this root passes `styleVersion: "violet"`.
- **I call**: `util-butter-cms` to load page `header` and global pages `configuration-global` and `minimal-header-controller`.
- **I call**: `util-login-store` to open the legacy login modal, read session/binding state and remove the SKY session on logout.
- **I call**: `util-login-api` to redirect bound users to Sky Plus with refresh token.
- **I interact with**: `util-sale-core` exit-pop browser contract; if an exit-pop session is active, logo click emits the `exitPop` event instead of navigating directly.

This is a shared MFE, not a backend. It has no own HTTP API, RabbitMQ, MongoDB or QA Kubernetes YAML.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Runtime | Node.js 14 (`.nvmrc`) |
| Framework | Vue `^3.0.0` + Composition API |
| MFE | `single-spa-vue` `^2.1.0`, Webpack output `libraryTarget: "system"` |
| State | Pinia `^2.1.7` |
| UI | `@skyairline/designsystem`, Ant Design Vue `^2.2.8`, `@ant-design/icons-vue` |
| CMS/config | `@sky/util-butter-cms` |
| Auth/session | `@skyairline/util-login-store`, `@skyairline/util-login-api`, browser cookies |
| Package name | `@sky/app-retail-header` |
| CI image | `node:14.16.1-alpine` |

`package.json` declares import-map families for initial-sale, retail, WCI, flight-status, payment-link, MMB and CDA, so the same header bundle is intended to run across multiple root-configs.

---

## External dependencies

| Service / package | Contract | When called |
|-------------------|----------|-------------|
| `@sky/util-butter-cms` | `getPage({ name: "header", levels: 5 })` | On mount, loads logo, menu hierarchy, channels, homemarkets, languages and session labels. |
| `@sky/util-butter-cms` | `getPageGlobal({ name: "configuration-global" })` | On desktop/mobile mount, reads feature flags such as `enableNewLoginFlow`. |
| `@sky/util-butter-cms` | `getPageGlobal({ name: "minimal-header-controller", overrideLocale: "es" })` | On mount, decides if the current root-config should hide menus/actions and use minimal header mode. |
| `@skyairline/util-login-store` | `useShowLoginForm.set(true)`, `removeSkySession()`, `hasBindingKey()`, `getRefreshToken()` | Opens login modal for legacy flow, removes session on logout and checks if Sky Plus can be reached with a bound account. |
| `@skyairline/util-login-api` | `redirecToSkyPlus(refreshToken)` | Sends bound logged-in users to Sky Plus. |
| `@skyairline/util-sale-core` | `exitPop`, `EXIT_POP_STATUS.CREATED` | Preserves exit-pop behavior on logo click when the sales flow created an exit-pop session. |

---

## Feature Flags

| Flag | Source | Effect when ON |
|------|--------|----------------|
| `enableNewLoginFlow` | ButterCMS global page `configuration-global` | Login click redirects to `/<language>/<homemarket>/login` instead of opening the legacy login modal from `util-login-store`. |

The flag reader is generic: every entry in `configuration.feature_flags` is converted into a key/value object.

---

## Environment variables

```text
VUE_APP_LOYALTY_URL     # QA/TSTS/STAGE: https://sky-stage.qurable.co/token; PROD: https://skyplus.skyairline.com/token.
STANDALONE_SINGLE_SPA  # Present in .env.standalone for local standalone mode.
```

No dedicated `configuration-qa-k8s` YAML was found for this MFE. Runtime URLs are mainly supplied by the root import maps, for example `_release-rpp/retail` maps `@sky/app-retail-header` through `SKY_APP_HEADER`.

---

## Main structure

```text
src/
├── main.js                         # single-spa-vue lifecycle; forwards isPageCda/styleVersion props.
├── Header.vue                      # validates route, initializes CMS/store and mounts desktop/mobile variants.
├── stores/index.js                 # Pinia store for CMS payload, homemarket/language and minimal-header mode.
├── components/
│   ├── DesktopHeader.vue           # desktop navigation, login action, homemarket selector and exit-pop aware logo.
│   ├── MobileHeader.vue            # mobile top bar, drawer menu, login action and homemarket drawer.
│   ├── MobileMenu.vue              # nested CMS menu rendering for mobile drawer.
│   └── LoginMenu.vue               # logged-in menu: profile, wallet, Sky Plus, logout.
└── utils/
    ├── feature-flags.js            # ButterCMS global feature flag loader.
    ├── loyalty-redirection.js      # Sky Plus redirect or fallback to landing page.
    └── util-optional-sidebar.js    # minimal-header controller from ButterCMS/root-config name.
```

---

## CustomEvents

| Event | Direction | When | Payload |
|-------|-----------|------|---------|
| `headerInitialSale` | Consumed | Any external script/MFE can force minimal header mode after mount. No publisher was found in local source during this run. | Event object only; the handler ignores `detail` and only checks that an event exists. |
| `exitPop` | Published | User clicks the logo while `sessionStorage[exitPop] === EXIT_POP_STATUS.CREATED`. | `store.getSkyUrl` as `detail`; handled by the exit-pop owner from `util-sale-core` flow. |

---

## Main flow

1. The root-config mounts `@sky/app-retail-header` globally under a language/homemarket route.
2. `main.js` creates the Vue 3 single-spa app, installs Ant Design Vue, i18n and Pinia, and forwards `isPageCda` plus `styleVersion`.
3. `Header.vue` validates the URL shape. Invalid language or homemarket redirects to `/es/otros/page-error`.
4. The store loads ButterCMS page `header`; until this succeeds, desktop/mobile header markup is not rendered.
5. The store derives homemarket, language, logo URL, menu hierarchy, channel links and session copy from CMS and the current path.
6. `util-optional-sidebar.js` reads ButterCMS `minimal-header-controller`; if the current root-config name is listed, the header hides menu/actions.
7. Desktop and mobile components fetch `configuration-global`; if `enableNewLoginFlow` is on, anonymous login click navigates to the new `/login` route, otherwise it opens the legacy login modal.
8. Logged-in users are detected from cookies (`token`, `skyToken`, `skyUser`, `userProfile`) and see profile/wallet/Sky Plus/logout actions.
9. Homemarket/language changes rebuild the current URL with the new `/:language/:homemarket/` prefix while preserving the remaining route, hash and query.

```mermaid
sequenceDiagram
    participant Root as initial-sale / retail root-config
    participant Header as app-retail-header
    participant CMS as util-butter-cms
    participant Login as util-login-store/api
    participant Browser as Browser URL/events

    Root->>Header: Mount @sky/app-retail-header
    Header->>Header: Validate /:language/:homemarket
    Header->>CMS: getPage(header, levels=5)
    CMS-->>Header: Logo, menu, channels, homemarkets, languages
    Header->>CMS: getPageGlobal(configuration-global)
    CMS-->>Header: feature_flags.enableNewLoginFlow
    Header->>CMS: getPageGlobal(minimal-header-controller)
    CMS-->>Header: root-config names for minimal mode
    Header-->>Browser: Render desktop/mobile header
    Browser->>Header: Click login / homemarket / logo
    Header->>Login: Open legacy modal, remove session or redirect to Sky Plus
    Header-->>Browser: Navigate or dispatch exitPop
```

---

## Local setup

```bash
npm install
npm run serve              # Vue CLI dev server
npm run serve:standalone   # Single-spa standalone mode
npm run build-qa
npm run lint
```

The local root-config fallback in `_release-rpp/retail` points `@sky/app-retail-header` to `http://localhost:8084/js/app.js` when `SKY_APP_HEADER` is not set.

---

## Special notes

- `initial-sale` suppresses this header when the channel is `APP` or when corporate redirection should load `app-business-header`; the same root always declares it in `web-apps-layout.html`, but `registerAppEngine.js` can return `null`.
- `_release-rpp/retail` mounts the same MFE for public retail pages and passes `styleVersion: "violet"`, which changes colors and layout density.
- For CDA pages, `isPageCda` changes language resolution: homemarkets map to a single language through the hardcoded `homeMarketCdaLanguageConfig`.
- The latest changelog keeps `VAL-114` and `VC-1360` under `Unreleased` while package version is already `1.8.0`; current source includes both the login feature flag and violet style paths.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | `handleHmSelected` reads `pathname.split("/")[1]` into a variable named `hmUrl` and compares it with language codes. It works as language lookup, but the name is misleading and easy to break in future changes. | `src/components/DesktopHeader.vue:116-119` | Rename to `currentLangUrl` or centralize route segment parsing. |
| Medium | `getHomemarketSelectedForHeader` spreads `hm` and then reads `hm.value` without a guard. If CMS does not include the route homemarket, the header can fail after CMS load. | `src/stores/index.js` getter `getHomemarketSelectedForHeader` | Add a fallback homemarket or explicit redirect before the getter is consumed. |
| Low | Production code still logs CMS load and mobile menu open keys to the console. | `src/stores/index.js:215`, `src/components/MobileMenu.vue:12-16` | Remove or guard logs behind a debug flag. |
| Low | `util-optional-sidebar.js` depends on a nonstandard body attribute named `#root-config-name`; `initial-sale` has it, but `_release-rpp/retail` does not. | `src/utils/util-optional-sidebar.js:29-30` | Document the contract in root-configs or accept a single-spa prop instead of reading DOM attributes. |
