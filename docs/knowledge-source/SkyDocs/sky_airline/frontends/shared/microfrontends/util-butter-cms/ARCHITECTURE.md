# util-butter-cms
> Version: 1.7.0 | Last updated: 15-06-2026

`util-butter-cms` es el bundle compartido que centraliza las lecturas de contenido editorial Sky desde los microfrontends. Expone helpers browser para pedir paginas o colecciones por idioma y home market, y desde la version 1.5.0 redirige esas lecturas al servicio cache `butter-cache-bl` en vez de llamar directo a ButterCMS desde cada consumidor.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: root-configs/import maps that expose `@sky/util-butter-cms` (`root-public-market`, `_release-rpp/retail`, MMB import map).
- **Used by**: `app-retail-header`, `app-retail-footer`, `app-retail-home`, `flight-box`, `purchase-confirmation-mfe`, `app-retail-payment-link`, `util-sale-core`, `is-flight-selector`, `passenger-detail`, `seats-mfe`, `ancillaries-mfe`, and `app-retail-payment-process` where they need copy, labels, feature flags or CMS-driven rules.
- **I call**: `butter-cache-bl` over HTTP (`GET /v1/page` and `GET /v1/collection`) with `name`, `homeMarket`, `levels` and `locale` query params.
- **External source behind cache**: ButterCMS, inferred from `butter-cache-bl.yml` and package history. This repo does not call ButterCMS SDK directly in the current source path.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Runtime | Node.js 18 build image, static bundle served by nginx |
| Bundle | Webpack 5 + `webpack-config-single-spa` |
| Public module | `@sky/util-butter-cms` |
| HTTP | Axios 1.x |
| CMS client dependency | `buttercms` package remains installed, but current source uses `butter-cache-bl` through HTTP |
| Local dev port | 8090 |

---

## Exported contract

| Export | Input | Behavior |
|--------|-------|----------|
| `getPage` | `{ name, levels = 2, overrideLocale = "" }` | Reads `/<locale>/<homeMarket>` from `window.location.pathname`, validates locale `es/en/pt`, then calls `GET <BUTTER_CACHE_URL_BASE>/page`. Defaults `homeMarket` to `chile` when the second path segment is absent. |
| `getPageGlobal` | `{ name, levels = 2, overrideLocale = "" }` | Reads locale from the first path segment, uses `homeMarket=global`, then calls `GET <BUTTER_CACHE_URL_BASE>/page`. |
| `getCollectionGlobal` | `{ name, levels = 2, overrideLocale = "" }` | Reads locale from the first path segment, uses `homeMarket=global`, then calls `GET <BUTTER_CACHE_URL_BASE>/collection`. |
| `getBaseUrl` | none | Returns `/<locale>/<homeMarket>` from the current URL with fallbacks `es/chile`. |

The HTTP query shape is:

```text
name=<page-or-collection-name>
homeMarket=<route-homeMarket-or-global>
levels=<depth>
locale=<route-locale-or-overrideLocale>
```

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `butter-cache-bl` | `BUTTER_CACHE_URL_BASE` | `https://butter-cache-bl-qa.skyairline.com/v1` | Every `getPage`, `getPageGlobal` and `getCollectionGlobal` call. |

Known environment endpoints:

```text
BUTTER_CACHE_URL_BASE  # QA/TSTS/Stage/Prod base URL for butter-cache-bl /v1
```

`configuration-qa-k8s/butter-cache-bl.yml` identifies the cache service and stores the Butter backend API key for the cache service itself. That secret is not consumed by this frontend bundle and is intentionally not copied here.

---

## Main structure

```text
src/
└── sky-util-butter-cms.js  # public API: page/collection fetch helpers and URL parser

webpack.config.js           # single-spa library build, dotenv per environment, port 8090
.env.*                      # BUTTER_CACHE_URL_BASE per environment
Dockerfile                  # build with Node 18, serve dist through nginx
nginx.conf                  # static server with permissive CORS header
```

There are no Vue components, stores, routes, controllers, RabbitMQ consumers, Mongo schemas or local tests in this repo.

---

## Main flow

```mermaid
sequenceDiagram
    participant MFE as Consuming MFE
    participant UTIL as util-butter-cms
    participant CACHE as butter-cache-bl
    participant CMS as ButterCMS

    MFE->>UTIL: getPage/getPageGlobal/getCollectionGlobal({ name, levels })
    UTIL->>UTIL: Parse locale and homeMarket from window.location.pathname
    UTIL->>CACHE: GET /v1/page or /v1/collection?name&homeMarket&levels&locale
    CACHE->>CMS: Resolve content using backend Butter credentials
    CMS-->>CACHE: CMS content
    CACHE-->>UTIL: cached page/collection payload
    UTIL-->>MFE: response.data
```

---

## Real consumers seen in code

| Consumer | Call | Content purpose |
|----------|------|-----------------|
| `app-retail-header` | `getPage("header", levels=5)` | Header logo, menu hierarchy, channels, homemarkets, languages and session labels. |
| `app-retail-header` | `getPageGlobal("configuration-global")` | Feature flags such as `enableNewLoginFlow`. |
| `app-retail-header` | `getPageGlobal("minimal-header-controller", overrideLocale="es")` | Root-config names that should render minimal header. |
| `app-retail-footer` | `getPage("footer", levels=5)` | Footer navigation, payment/media content, social networks, company details and referential currency text. |
| `app-retail-home` | `getPage("home")` | CMS-driven home sections, banners, quick access, SEO and geolocation modal copy. |
| `flight-box` | `getPageGlobal("multilanguage-label")` | Runtime labels for flight-box and local dictionary storage. |
| `flight-box` | `getPageGlobal("availability-range-calendar", overrideLocale="es")` | Route/date rules for unavailable calendar days. |
| `flight-box` | `getPageGlobal("page-error-hive")`, `getPageGlobal("configuration-global")` | Error-page flag and feature flags. |
| `purchase-confirmation-mfe` | `getPageGlobal("transitions")`, `getPageGlobal("seccion-servicios-non-core")` | Loader/transition copy and non-core services carousel content. |
| `app-retail-payment-link` | `getPageGlobal("payment-link-idiomas")` | Payment-link runtime labels. |
| `util-sale-core` | `getPageGlobal(APP_BUTTER_PAGE)` | Exit pop-up content and route/promo rules. |

Additional import-map or source references exist in `is-flight-selector`, `passenger-detail`, `seats-availability`, `ancillaries-availability` and `app-retail-payment-process`.

---

## Deployment and import maps

- Package name is `@sky/util-butter-cms`; the webpack app/parcel name matches that value.
- `root-public-market` and `_release-rpp/retail` expose it through `SKY_APP_UTIL_BUTTER`, with local fallback `http://localhost:8087/js/app.js`.
- MMB import map exposes both `@skyairline/util-butter-cms` and `@sky/util-butter-cms` to `https://util-butter-cms-qa.skyairline.com/sky-util-butter-cms.js`.
- CI uses the shared frontend import-map template from `sky_airline/sky-infra/frontends/ci-template-importmap`.
- Docker builds `npm run build-${ENV}` and serves `/dist` with nginx on port 80.

---

## Local setup

```bash
npm install
npm run start              # webpack dev server, QA env, port 8090
npm run start:standalone   # standalone local mode
npm test                   # currently passes with no tests when none exist
npm run build-qa
```

Use Node 18 according to `.nvmrc` and `.gitlab-ci.yml`.

---

## Special notes

- The README is still the default GitLab scaffold; the useful contract is in `src/sky-util-butter-cms.js`, `.env.*`, the changelog and consumers.
- `SUBSCRIPTION_KEY` is still declared in source, but current Axios calls do not send it. This matches the changelog: v1.6.0 removed the API Manager path and v1.5.0 introduced `butter-cache-bl`.
- The bundle is browser-context dependent: every content read uses `window.location.pathname`; it is not safe to call these helpers from SSR or non-browser tests without stubbing `window`.
- Locale support is hardcoded to `es`, `en` and `pt`. Some consumers map `br` to `pt` before calling this utility; this utility itself rejects `br` in the first URL segment unless `overrideLocale` is used after passing validation.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | `SUBSCRIPTION_KEY` is declared but unused after moving to `butter-cache-bl`, which can mislead future APIM/debug work. | `src/sky-util-butter-cms.js:3` | Remove the dead constant or document why the cache service no longer needs a frontend header. |
| Medium | Locale validation checks the URL locale before applying `overrideLocale`; a caller cannot recover from an unsupported first segment even if it passes a valid override. | `src/sky-util-butter-cms.js:11-35` | Validate `overrideLocale || locale` instead of only the route segment. |
| Medium | All HTTP failures are logged with `console.error` in production and reject only `response.data` or `message`, losing status/config context for observability. | `src/sky-util-butter-cms.js:43-58` | Return a normalized error with status/request metadata and gate logs behind a debug flag. |
| Low | There are no tests for URL parsing, locale validation, query params or error normalization. | repo root | Add Jest coverage around the four exported helpers with mocked `window.location` and Axios. |
