# util-login-storage
> Version: 1.3.0 | Last updated: 17-06-2026

`util-login-storage` publishes the shared browser session contract used by SKY retail,
payment and login microfrontends. It stores authentication tokens, profile data and
login drawer visibility in cookies/localStorage, refreshes SKY Plus tokens near
expiry, and exposes a small Pinia-backed API as `@skyairline/util-login-store`.

The backlog name was `util-login-store`; GitLab resolves the source repo as
`sky_airline/frontends/mdp/microfrontends1/util-login-storage`.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `app-sky-login` to open/close the login drawer and write login tokens/profile after successful authentication.
- **Called by**: `app-retail-header` to open the legacy login modal, remove session cookies on logout, check SKY Plus binding and read the refresh token for loyalty redirection.
- **Called by**: `app-retail-payment-process` to read `skyToken`, show login from the loyalty section and personalize the SKY Plus payment card.
- **Called by**: `app-retail-payment-link`, `is-flight-selector`, retail/root-public-market shells and MMB import maps as a shared external bundle.
- **I call**: `@skyairline/util-login-api` (`callRefreshToken`) when the current `skyToken` is close to expiry.
- **Shared state**: browser cookies on domain `skyairline.com` or `localhost`, localStorage, and a persisted Pinia store named `login`.

---


---

## Stack

| Component | Technology |
|-----------|------------|
| Runtime/build | Node.js 14.16.1 in CI, webpack 5, webpack-config-single-spa-ts |
| Framework | Vue 3.3, Pinia 2.1 |
| Storage | `@vueuse/integrations/useCookies`, browser `localStorage` |
| Package name | `@skyairline/util-login-store` |
| External import | `@skyairline/util-login-api` |
| Main bundle | `skyairline-util-login-store.js` |
| Local dev | `npm run start` / `npm run start:standalone` |

---

## Public contract

| Export | Contract | Main consumers |
|--------|----------|----------------|
| `store.setToken()` / `store.getToken()` | Stores and reads the temporary login token cookie. | `app-sky-login` writes it before converting to SKY token. |
| `store.setSkyToken()` / `store.getSkyToken()` | Stores and reads the SKY token cookie used by payment and header flows. | `app-sky-login`, `app-retail-payment-process`, `is-flight-selector`. |
| `store.setRefreshToken()` / `store.getRefreshToken()` | Stores and reads the refresh token used for SKY Plus and automatic refresh. | `app-sky-login`, `app-retail-header`. |
| `store.setSkyUser()` / `store.getSkyUser()` | Stores raw SKY user data as JSON in the `skyUser` cookie. | `app-sky-login`, header/login menu flows. |
| `store.setUserProfile()` / `store.getProfile()` | Stores and reads the full profile in `userProfile`. | `app-sky-login`, payment loyalty card, header menu. |
| `store.hasBindingKey()` | Decodes the JWT payload and returns `bindingKey` when present. | `app-retail-header` decides whether to show direct SKY Plus access. |
| `store.removeSkySession()` | Removes all current cookies for the configured domain, clears localStorage and reloads the page. | Header logout, payment-link login drawer. |
| `useShowLoginForm.get/set()` | Shared Pinia flag controlling the login drawer visibility. | `app-sky-login`, header login buttons, payment loyalty login CTA. |
| `loginFormSuscribe` | Direct subscription to the Pinia login store. | `app-sky-login` reacts to open/close changes. |

---

## External dependencies

| Service/package | Contract | When called |
|-----------------|----------|-------------|
| `@skyairline/util-login-api` | `callRefreshToken(refreshToken)` | During `single-spa:routing-event` when `skyToken.exp` is still valid but less than 10 minutes from expiry. |

There is no dedicated `configuration-qa-k8s` YAML for this utility. Runtime URLs are provided by root import maps:

- `root-public-market`: `SKY_APP_UTIL_LOGIN_STORE`, fallback `http://localhost:8092/js/app.js`.
- retail root config: `SKY_APP_UTIL_LOGIN_STORE`, fallback `http://localhost:8084/js/app.js`.
- MMB import map: `https://util-login-storage-qa.skyairline.com/skyairline-util-login-store.js`.

---

## Main structure

```text
src/
├── skyairline-util-login-store.ts  # public export surface and initLoginStore bootstrap
├── store.ts                        # cookie/localStorage token and profile contract
├── state.ts                        # Pinia app mounted at #store and login drawer facade
├── loginForm.ts                    # persisted Pinia store with showForm state
└── types/loginFormStore.ts         # small type helper, not used as a rich public DTO
```

---

## Main flow

```mermaid
sequenceDiagram
    participant Login as app-sky-login
    participant Store as util-login-storage
    participant API as util-login-api
    participant Header as app-retail-header
    participant Payment as app-retail-payment-process

    Header->>Store: useShowLoginForm.set(true)
    Store-->>Login: loginFormSuscribe updates showForm
    Login->>Store: setToken(response.token)
    Login->>Store: setRefreshToken(response.refreshToken)
    Login->>Store: setSkyToken(skyToken)
    Login->>Store: setUserProfile(profile)
    Payment->>Store: getSkyToken() / getProfile()
    Header->>Store: hasBindingKey() / getRefreshToken()
    Store->>API: callRefreshToken(refreshToken)
    API-->>Store: { content.token }
    Store->>Store: setSkyToken(content.token)
```

1. The root import map loads `@skyairline/util-login-store` as an external bundle.
2. On module load, `initLoginStore()` runs and validates corporate login data from `businessStore`.
3. If a token exists but no profile or `digitalChannelUser` exists, the utility removes the session and reloads the page.
4. On every `single-spa:routing-event`, the utility decodes `skyToken.exp`; if it expires in less than 10 minutes it calls `util-login-api.callRefreshToken`.
5. Consumers use `useShowLoginForm` to open the login drawer and `store` methods to read/write session cookies.

---

## Browser storage contract

| Key | Storage | Meaning |
|-----|---------|---------|
| `token` | Cookie | Temporary login token before conversion to SKY token. |
| `skyToken` | Cookie | SKY token used by authenticated retail/payment flows. |
| `refreshToken` | Cookie | Refresh token used for token renewal and SKY Plus redirection. |
| `skyUser` | Cookie | Serialized raw user payload. |
| `userProfile` | Cookie | Serialized profile consumed by header and payment UI. |
| `digitalChannelUser` | Cookie | Marks digital-channel user flow. |
| `hasTravelBankAccount` | Cookie | Flag exposed to consumers. |
| `hasSkyPlusAccount` | Cookie | Flag exposed to consumers. |
| `businessStore` | localStorage | Corporate store decoded by `validateCorpoLogin()` to avoid mixed B2C/B2B sessions. |
| `login.showForm` | Pinia persisted state | Controls login drawer visibility. |

Cookies are written with domain `skyairline.com` when the hostname contains `skyairline`; otherwise they are scoped to `localhost`.

---

## Local setup

```bash
npm install
npm run start
npm run build:types
npm test
```

No source tests were found in the checkout. `npm test` uses Jest with `--passWithNoTests`.

---

## Special notes

- The repo README is still GitLab scaffold text; the useful source of truth is `src/store.ts`, `src/state.ts`, `webpack.config.js`, import maps and current consumers.
- The public package name is `@skyairline/util-login-store`, but the source repo and QA host are `util-login-storage`.
- `validateEnvironment()` and `setEnvironment()` exist but `setEnvironment()` is not exported in the public `store` object and `validateEnvironment()` is not called during bootstrap.
- The webpack config marks `@skyairline/util-login-api` as an external, so shells must provide it in the same import-map context.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Medium | JWT payload decoding uses `atob()` + `JSON.parse()` without try/catch in `hasBindingKey()` and `validateOrRefreshToken()`. A malformed cookie can break consumers instead of failing closed. | `src/store.ts` | Wrap decode/parse, remove invalid tokens and return `false` without throwing. |
| Medium | `removeSkySession()` clears `window.localStorage` twice and clears all localStorage keys, not only login-owned keys. | `src/store.ts` | Remove the duplicate call and scope cleanup to known auth keys or document the intentional full reset. |
| Medium | `initLoginStore()` adds a `single-spa:routing-event` listener during module initialization and never removes it. Multiple bundle loads can duplicate refresh checks. | `src/store.ts` | Guard listener registration with a module-level flag or expose lifecycle cleanup. |
| Low | The bundle logs `Running in <env> environment` on import. | `src/skyairline-util-login-store.ts` | Remove production console output or gate it by non-production env. |
| Low | `validateCorpoLogin()` uses double `JSON.parse(JSON.parse(decoded))` and records a TODO in code. | `src/store.ts` | Normalize the `businessStore` shape and add tests around corrupted/localStorage data. |
| Low | No source tests exist even though this utility owns critical session and token-refresh behavior. | repo root | Add tests for cookie domain selection, invalid JWTs, token refresh, logout and corporate-session cleanup. |
