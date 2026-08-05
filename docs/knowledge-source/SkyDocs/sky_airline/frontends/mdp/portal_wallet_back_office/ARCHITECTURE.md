# portal_wallet_back_office
> Versión: 1.39.0 | Última actualización: 29-04-2026

Portal operativo de Wallet para equipos internos de SKY. Permite administrar aplicaciones y métodos de pago, generar links de cobro, operar Gift Cards y Sky Cash, consultar reportes financieros/operacionales y revisar estados de medios de pago desde una sola consola.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: usuarios internos desde browser, después de autenticarse contra Auth API.
- **Llamo a**: `auth-api` (login, logout, recuperación y validación de token), `auth-api` Admin Apps (perfiles/roles), `sky-ms-wallet-bo` vía APIM `/wallet-bo/*`, `sky-ms-wallet` para iniciar checkout y consultar estado de pago, `wallet-giftcard-ms`, `wallet-skycash-ms`, `wallet-logs-ms`, `wallet-sernac-ms`.
- **Downstream de mí**: cambios operativos en configuración Wallet, reportes, Gift Card, Sky Cash y cobros manuales quedan persistidos/procesados por los servicios de Wallet detrás de APIM.
- **Upstream mío**: Auth Cloud define la sesión, el token y el rol que habilita menús/acciones con `vue-acl`.

---


---

## Stack

| Componente | Tecnología |
|------------|------------|
| Framework | Vue 2.6 + Vue CLI 4 |
| Aplicación | SPA standalone con `vue-router` history mode |
| Estado | Vuex 3.5, más store de `@skyairline/wallet-config-module` |
| HTTP | Axios 0.21 |
| UI | Bootstrap Vue, Element UI, ApexCharts, vue-good-table |
| Auth / ACL | Auth API + JWT decode + `vue-acl` |
| Sockets | `socket.io-client` contra Auth API; socket local comentado en `App.vue` |
| Servidor estático | Express 4 sirviendo `dist/` |
| Package name | `portal-wallet-backoffice` |

---

## Rutas y Capacidades

| Ruta | Regla ACL | Capacidad |
|------|-----------|-----------|
| `/login`, `/forgot`, `/reset`, `/reset-password` | `PUBLIC` | Inicio de sesión, recuperación y reemplazo de contraseña usando Auth API. |
| `/dashboard` | `PUBLIC` | Home con dashboards permitidos por rol. |
| `/dashboard/applications` | `APPLICATIONS` | Consulta y edición de aplicaciones Wallet; creación solo visible para `ADMIN`. |
| `/dashboard/payment_methods` | `METHODS` | Consulta, alta y edición de métodos de pago. |
| `/dashboard/error_codes` | `ERROR_CODES` | Administración de códigos de error operativos. |
| `/dashboard/currency` | `CURRENCY` | Administración de monedas y reglas multicurrency. |
| `/dashboard/configuracion/fop` | `FOP` | Configuración de formas de pago. |
| `/dashboard/configuracion/canales-de-venta` | `FOP` | Configuración de canales de venta. |
| `/dashboard/reportes/*` | `PUBLIC`, `REPORTS`, `REPORTS_LIMITED`, `REPORTS_SERNAC` | Reportes de pagos, saldo cuenta, logs, links, fondos, fraude, multicurrency, exchanges, SERNAC, CLEO y payroll. |
| `/dashboard/monitor` | `MONITOR` | Estado actual de métodos de pago y métricas del monitor Wallet. |
| `/dashboard/gift-card*` | `GIFT_CARD` | Operación Gift Card: vouchers, tipos, razones, costos, montos y porcentajes. |
| `/dashboard/sky-cash` | `SKY_CASH` | Configuración/consulta de Sky Cash. |
| `/dashboard/confirmation` | `LINK` | Retorno de pago embebido para cobros manuales de aeropuerto. |
| `/dashboard/md-configs` | módulo externo | Rutas inyectadas por `@skyairline/wallet-config-module`. |

---

## Stores Principales

| Store | Estado principal | Acciones relevantes |
|-------|------------------|---------------------|
| `authData` | usuario, rol, token, perfiles, pago temporal de link | `login`, `forgot`, `reset`, `logOut`, `getProfiles`, persistencia en `localStorage` para retorno de pago. |
| `application` | listado y detalle de aplicaciones | Crear, editar, consultar y subir assets de aplicaciones Wallet. |
| `paymentMethods` | métodos de pago | Consultar, crear y actualizar métodos. |
| `reports` | resultados de reportes de pagos, logs, fraude, SERNAC, CLEO, payroll | Dispara consultas contra `wallet-bo`, `wallet-logs-ms`, `wallet-sernac-ms` y Auth job-order. |
| `giftCards` | Gift Cards, tipos, razones, costos, montos, porcentajes y link generado | CRUD Gift Card y generación de link de cobro. |
| `link` | sin estado propio | Crea link de cargo y dispara `sky-ms-wallet` para iframe de pago. |
| `monitor` | estado de métodos e indicadores | Consulta `/wallet-bo/monitor/query`. |
| `skyCash` | listado Sky Cash | CRUD y consulta combinada contra `wallet-skycash-ms` y `wallet-bo/skycash/find-all`. |
| `payroll` | nóminas, cargas y compensaciones | Carga archivo de compensaciones y consulta payroll. |
| `socketsData` | socket principal y socket Auth | Inicializa listeners de Socket.IO, aunque el socket local principal no se ve usado en el flujo montado. |

---

## Dependencias Externas HTTP

| Servicio | Config key URL | URL en QA/local | Cuándo lo llama |
|----------|----------------|-----------------|-----------------|
| `auth-api` | `VUE_APP_AUTH_API_URL` | `https://auth-api-qa.skyairline.com` | Login, logout, forgot, validate-token, replace-password y consulta de perfiles. |
| `sky-ms-wallet-bo` vía APIM | `VUE_APP_API_GATEWAY_URL` | `https://dev-api.skyairline.com` | Casi toda la operación backoffice bajo `/wallet-bo/*`: aplicaciones, métodos, moneda, FOP, reportes, monitor, payroll, links, Sky Cash agregado. |
| APIM subscription | `VUE_APP_API_GATEWAY_SUBSCRIPTION_TOKEN` | valor expuesto en `.env.qa` | Header `Ocp-Apim-Subscription-Key` para llamadas por gateway. |
| `sky-ms-wallet` | `VUE_APP_MS_WALLET` | `https://sky-ms-wallet-qa.skyairline.com` | Integración legacy/configurada, no aparece como base directa en los requests leídos. |
| `wallet` checkout | `VUE_APP_SKY_WALLET` | `https://wallet-qa.skyairline.com` | `POST /wallet/auth`, `GET /wallet/payment/status/:id` y render del iframe `/wallet/checkout/:jwt`. |
| `wallet-giftcard-ms` | `VUE_APP_API_GIFTCARD_URL` | `https://dev-api.skyairline.com/giftcard` | CRUD de Gift Cards, tipos, razones, costos, montos y porcentajes. |
| `wallet-skycash-ms` | `VUE_APP_API_SKYCASH_URL` | `https://wallet-skycash-ms-qa.skyairline.com` | CRUD directo de Sky Cash. |
| `wallet-logs-ms` | `VUE_APP_API_LOGS_GIFTCARD_URL` | `https://wallet-logs-ms-qa.skyairline.com` | Logs de pagos y Gift Card, incluyendo export XLS. |
| `wallet-sernac-ms` | `VUE_APP_API_SERNAC_URL` | `https://wallet-sernac-ms-qa.skyairline.com` | Reporte SERNAC, bancos activos y tipos de cuenta para CLEO. |
| reCAPTCHA Enterprise | `VUE_APP_RECAPTCHA_KEY` | key QA en `.env.qa` | Login/forgot cargan script Enterprise y envían token a Auth API. |

---

## Variables de entorno relevantes

```bash
VUE_APP_TITLE                         # título del portal por ambiente
MINUTES_REFRESHER                     # refresco de indicadores/reportes
VUE_APP_AUTH_API_URL                  # Auth API
VUE_APP_API_KEY                       # x-api-key del portal y del iframe Wallet
VUE_APP_AUTH_KEY_PROFILES             # x-api-key para consultar perfiles en Auth Admin
VUE_APP_AUTH_AUTHORIZATION_PROFILES   # Token fijo para Auth Admin Apps
VUE_APP_API_GATEWAY_URL               # APIM; base de /wallet-bo/*
VUE_APP_API_GATEWAY_SUBSCRIPTION_TOKEN
VUE_APP_SKY_WALLET                    # URL web/API de Wallet checkout
VUE_APP_SKY_WALLET_APLICATION_KEY_AIRPORT_MIAMI
VUE_APP_API_GIFTCARD_URL
VUE_APP_API_SKYCASH_URL
VUE_APP_API_LOGS_GIFTCARD_URL
VUE_APP_API_SERNAC_URL
VUE_APP_HM_CL / VUE_APP_HM_US / VUE_APP_HM_PE / VUE_APP_HM_BR / VUE_APP_HM_ES
VUE_APP_RECAPTCHA_KEY
VUE_APP_RECAPTCHA_ACTION_LOGIN
VUE_APP_RECAPTCHA_ACTION_FORGOT
```

---

## Estructura Principal

```text
src/
├── router.js                         # rutas, reglas ACL y validación de reset token
├── acl.js                            # matriz de roles/permisos con vue-acl
├── api/
│   ├── index.js                      # axios gateway con x-api-key, APIM token y redirect 401
│   ├── sky-auth.js                   # axios Auth API para sesión
│   ├── auth-cloud.js                 # axios Auth Admin Apps para perfiles
│   └── request/                      # clientes por dominio wallet/reportes/giftcard
├── store/modules/                    # Vuex por dominio operativo
├── components/dashboards/            # tablas, formularios, filtros y modales del backoffice
├── views/app/dashboards/             # páginas montadas por router
└── injector/index.js                 # inicializa wallet-config-module y reglas vee-validate
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant User as Usuario interno
    participant Portal as portal_wallet_back_office
    participant Auth as auth-api
    participant ACL as vue-acl
    participant BO as sky-ms-wallet-bo/APIM
    participant Wallet as sky-ms-wallet / wallet checkout
    participant Aux as giftcard/skycash/logs/sernac

    User->>Portal: Abre /login
    Portal->>Auth: POST /auth/authenticate {email,password,token_captcha,socket_id}
    Auth-->>Portal: access_token + header token + role
    Portal->>ACL: Cambia rol y habilita menús/rutas
    User->>Portal: Opera aplicaciones, reportes, Gift Card, Sky Cash o link de cargo
    Portal->>BO: /wallet-bo/* con Bearer token + x-api-key + APIM subscription
    Portal->>Aux: Reportes/logs/sernac/giftcard/skycash cuando el módulo lo requiere
    alt Link aeropuerto Miami
        Portal->>Wallet: POST /wallet/auth con payment CHARGE/AEROPUERTO
        Wallet-->>Portal: JWT de checkout
        Portal->>User: Render iframe /wallet/checkout/:jwt
        Wallet-->>Portal: Redirect /dashboard/confirmation?orderId=...
        Portal->>Wallet: GET /wallet/payment/status/:orderId
        Portal->>User: Muestra confirmación o error
    end
```

---

## Setup local

```bash
npm install
npm run serve
npm run build-qa
npm run test:unit
```

Variables: ver `.env.qa`, `.env.local`, `.env.stage`, `.env.tsts`, `.env.production`. No se encontró YAML propio en `configuration-qa-k8s` para este front.

---

## Notas especiales

- La aplicación es un SPA standalone de backoffice, no un microfrontend single-spa.
- `@skyairline/wallet-config-module` agrega store, validaciones, cliente REST y rutas bajo `/dashboard/md-configs`; parte de la configuración operativa vive fuera de este repo.
- El formulario de link de cargo tiene un camino especial para `channel=AEROPUERTO` y `homemarket=AIRPORT_MIAMI`: puede abrir iframe de Wallet checkout además de crear link.
- Los roles definidos en `acl.js` mezclan permisos de administración, contact center, aeropuerto, multicurrency, tesorería y Gift Card; las rutas no hacen autorización server-side por sí mismas, dependen del token y del backend.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `.env.*` contiene API keys, tokens APIM, Auth Admin token y reCAPTCHA keys versionados como variables frontend; cualquier valor `VUE_APP_*` queda embebido en el bundle. | `.env.qa`, `.env.production`, `.env.stage`, `.env.tsts`, `.env.local` | Revisar rotación y mover secretos reales a un backend/BFF; dejar en front solo public keys tolerables. |
| Media | Los clientes Axios usan `timeout: 999999`, por lo que una operación puede quedar esperando demasiado tiempo y degradar UX/soporte. | `src/api/index.js`, `src/api/sky-auth.js`, `src/api/auth-cloud.js` | Definir timeouts por tipo de operación y manejo explícito de retry/error. |
| Media | El interceptor de 401 asume `error.response.status`; si la falla es de red o CORS, `error.response` puede ser `undefined`. | `src/api/index.js` | Proteger el acceso a `error.response` y mostrar error operacional claro. |
| Media | `App.vue` tiene comentada la inicialización del socket local y el `auth_socket_id`; el login sigue enviando `socket_id` desde `sessionStorage`. | `src/App.vue`, `src/api/request/sky-auth-requests.js` | Confirmar si Auth API aún requiere socket; si no, retirar el contrato muerto. |
| Baja | El iframe de pago genera datos de pagador dummy (`id` aleatorio, teléfono fijo, género fijo) para cobros de aeropuerto. | `src/components/dashboards/wallet/WalletEnrollmentIframe.vue` | Documentar contrato con Wallet o capturar datos reales si el downstream los usa. |
