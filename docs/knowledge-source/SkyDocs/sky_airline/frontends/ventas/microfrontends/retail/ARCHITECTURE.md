# retail
> Versión: 1.13.0 | Última actualización: 07-07-2026

**Shell / root-config** del portal público de Sky (retail). Es el contenedor
single-spa que orquesta toda la web de skyairline.com: monta el header, footer,
chatbot y ~40 microfrontends según la ruta, resuelve el import-map, aplica
redirecciones por idioma/homemarket y decide en runtime qué versión de un MFE
cargar según feature flags de ButterCMS (ej: nuevo flujo de login/registro).
No contiene lógica de negocio propia: su trabajo es **enrutar y componer MFEs**.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz**: el navegador carga este shell; todo lo demás son MFEs que él monta vía `System.import`
- **Orquesta** (~40 MFEs): header, footer, home, flight-box, chatbot-sdk, perfil, wallet, accounts/login, y ~30 landings de contenido
- **Depende de**: `@sky/util-butter-cms` (feature flags/configuración global), ipstack (geolocalización), service worker de Insider (`insider-sw.js`)
- **Downstream**: cada MFE montado tiene su propio `ARCHITECTURE.md` (ej: `flight-box`, `app-retail-home`, `app-retail-header`, `app-accounts`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Layout | `microfrontend-layout.html` (rutas declarativas) |
| Carga de MFEs | SystemJS (`System.import(name)`) + import-map |
| Build | webpack (`webpack-config-single-spa`) |
| Server SSR/hosting | `server.mjs` (Node, sirve el shell + import-map por entorno) |
| Config remota | ButterCMS (`configuration-global`) |
| Package name | `@sky/retail` |

---

## Estructura principal

```
src/
├── sky-root-config.js          # registra aplicaciones single-spa + lifecycle + customProps
├── microfrontend-layout.html   # rutas declarativas → qué MFE se monta en cada path
├── config.js                   # fetchConfiguration() desde ButterCMS (feature flags)
├── index.ejs                   # plantilla HTML del shell
└── utils/
    ├── ip-stack-api.js             # geolocalización (getIpStackInfo)
    ├── get-chatbot-props.js        # props para @skyairline/util-chatbot-sdk
    ├── base-url-redirection-engine.js  # redirección por idioma/homemarket
    ├── seoLinks.js                 # canonical + alternate links (SEO)
    ├── misc.js
    └── register-service-worker.js  # SW (Insider)
server.mjs / worker-dev-server.mjs  # hosting del shell
```

---

## Ruteo de MFEs (microfrontend-layout.html)

Estructura de rutas: `/:language/:homeMarket/...`

**Siempre montados** (fuera de `<route>`):
- `@sky/app-retail-header` + `@skyairline/util-chatbot-sdk` (header sticky)
- `@skyairline/flight-box` (buscador de vuelos)
- `@sky/app-retail-footer` (footer)
- `@skyairline/app-sky-login` (login overlay)

**Por ruta:**

| Ruta | MFE |
|------|-----|
| `(default)` | `@sky/app-retail-home` |
| `profile/sky-my-profile` | `@skyairline/app-retail-account-profile` (+ `app-retail-sidebar`) |
| `profile/wallet` | `@skyairline/app-retail-wallet` |
| `register` / `login` | `@skyairline/app-accounts` (con fallback a `app-sky-registeraccount`) |
| `/tarifas-y-servicios` | `app-landing-bundles` |
| `/equipaje` | `app-landing-ancillaries` |
| `/devoluciones` | `app-landing-refunds` |
| `/skyplus` · `/billetera` · `/app` · `/travel-sky` | landings correspondientes |
| `/usar-voucher` · `/standby` · `/vuela-flexible` | `app-landing-voucher` · `app-landing-standby-mmb` · `app-sky-flexibles-flights` |
| `/experiencia-a-bordo` · `/experiencia-digital` · `/quienes-somos` · `/canales-de-atencion` | landings de contenido |
| `page-error` | `app-page-error` |
| *(~30 landings de contenido en total)* | `@skyairline/app-landing-*` / `app-*` |

> Lista completa de nombres: ver `src/microfrontend-layout.html` (40 `<application>` únicos).

---

## Lógica de registro (sky-root-config.js)

- `constructRoutes` + `constructApplications` + `constructLayoutEngine` a partir del layout HTML.
- **Carga condicional por feature flag** (ButterCMS `configuration-global`):
  - `@skyairline/app-accounts`: en `/register`, si `enableNewRegistryFlow` está OFF → carga `@skyairline/app-sky-registeraccount` (flujo legacy). En `/login`, si `enableNewLoginFlow` OFF → app vacía (no monta).
  - `@skyairline/app-sky-login`: se monta solo si `enableNewLoginFlow` está ON.
- **customProps** inyectados a los MFEs: `styleVersion: "violet"`, `isRetail: true`, `flightBoxProps` (con `APP_INITIAL_SALE_URL`), `getIpStackInfo`, `getChatbotProps`, `COUNTRY_HM_URL`, `initialView`.

---

## Feature Flags

| Flag | Fuente | Efecto cuando está ON |
|------|--------|------------------------|
| `enableNewLoginFlow` | ButterCMS `configuration-global` | Monta `app-sky-login` (nuevo flujo) en vez del legacy |
| `enableNewRegistryFlow` | ButterCMS `configuration-global` | Usa `app-accounts` en `/register` en vez de `app-sky-registeraccount` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant B as Navegador
    participant SH as retail (shell single-spa)
    participant BUT as ButterCMS
    participant IM as Import-map (SystemJS)
    participant MFE as MFEs (header, home, flight-box, ...)

    B->>SH: carga skyairline.com/:lang/:hm
    SH->>BUT: fetchConfiguration (feature flags)
    SH->>SH: baseUrlRedirect (idioma/homemarket) + SEO links
    SH->>IM: System.import de cada application según ruta
    IM-->>MFE: módulos single-spa
    SH->>MFE: monta header + footer + chatbot + MFE de la ruta (customProps)
    Note over SH,MFE: en /login /register decide versión por flag
```

---

## Variables de entorno (por `.env.<entorno>`)

```
APP_INITIAL_SALE_URL          # url del flujo de venta (flight-box → initial-sale)
APP_IMPORT_BUCKET             # bucket del import-map de MFEs
HM_LANG_PATH                  # mapa país→idioma/homemarket (JSON)
IP_STACK_ACCESS_KEY           # geolocalización ipstack
SKY_APP_ENVIRONMENT           # entorno del shell
SKY_APP_CHATBOT_ENVIRONMENT   # entorno del chatbot-sdk
SKY_APP_RECAPTCHA_KEY / SKY_APP_RECAPTCHA_ACTION_LOGIN
SKY_SHELL_HEADER_COLOR / SKY_SHELL_HEADER_LOGO   # branding del header
```

---

## Setup local

```bash
npm install
npm start          # levanta el shell con worker-dev-server
```

Variables: ver `.env.local` / `.env.qa` / `.env.stage` / `.env.production`

---

## Notas especiales

- **Es el punto de entrada de todo el portal público**: un fallo acá tumba la web entera aunque los MFEs estén sanos.
- El import-map (qué URL sirve cada `@skyairline/app-*`) se resuelve por entorno vía `server.mjs` + `APP_IMPORT_BUCKET`, no está hardcodeado en el repo.
- La resolución de idioma/homemarket (`base-url-redirection-engine.js`) corre **antes** de montar MFEs — cualquier MFE asume que la ruta ya trae `:language/:homeMarket`.
