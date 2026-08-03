# portal-backoffice-perucompras
> Versión: 2.15.0 | Última actualización: 14-07-2026

Backoffice web del canal **PerúCompras** (Estado peruano / Portal del Estado PE). Permite a operadores de Sky gestionar el negocio corporativo del mercado público de Perú: alta y mantenimiento de **entidades del Estado** y sus **gestores/usuarios delegados**, **líneas de crédito**, **códigos promocionales**, contenidos (CMS), **reportes** (movimientos, semanal FUA, actividad de usuarios PE) y operación de **reservas (PNR)**: crear, modificar y cancelar reservas individuales y grupales para clientes corporativos del Estado. Es el equivalente peruano del backoffice de mercado público chileno.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: operadores internos de Sky (backoffice, no cliente final).
- **Yo llamo (HTTP)**:
  - `corporate-business-bl` — negocio corporativo/entidades (`VUE_APP_CORPORATE_BUSINESS_BL`, con subscription key APIM).
  - `corporate-reports-bl` — reportes corporativos (`VUE_APP_CORPORATE_REPORTS_BL_URL`).
  - `business-user` / `business-management` / `business-login` — usuarios, gestión y login del dominio *business* (vía APIM `VUE_APP_BASE_URL`).
  - `wallet` API v2 (`VUE_APP_SKY_WALLET_API`) — billetera/crédito corporativo.
  - `sws-integration-retrieve-pnr` (`VUE_APP_SWS_INTEGRATION_RETRIEVE_PNR_URL`) — recuperación de PNR desde Sabre.
  - `portal-estado-be` (PerúCompras backend, `VUE_APP_SKY_PERU_BACK`) — portal del Estado PE.
  - `digitalgateway` (`VUE_APP_SKY_BUS_URL`) — bus/gateway digital de Sky.
- **Autenticación**: JWT (`jwt-decode`, cookies `js-cookie`); guards de sesión en el router.

Portal frontend puro (SPA): no publica HTTP ni eventos; toda su lógica es consumo de las BL/MS corporativas anteriores.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 2.6** + Vue Router 3 + Vuex (store modular) |
| UI | BootstrapVue 2.5, ApexCharts / ECharts / Chart.js, vue-good-table, vue-form-wizard |
| HTTP | Axios (instancias por servicio en `src/api/`) |
| i18n | vue-i18n 8 (`src/lang/`) |
| Auth | JWT (`jwt-decode`) + cookies (`js-cookie`) |
| Hosting | **Express** (`server.js`) sirviendo el build estático + compresión/morgan |
| Build | vue-cli-service (modos `local`/`qa`/`stage`/`production`) |
| Package | `portal-backoffice-perucompras` (privado) |

---

## Módulos / rutas principales (Vue Router)

| Ruta | Módulo | Función |
|------|--------|---------|
| `/dashboard` | Dashboard | Tablero inicial |
| `/datos-maestros/entidades` | Datos maestros | ABM de entidades del Estado |
| `/datos-maestros/usuarios` | Datos maestros | Gestores/usuarios delegados (+ `detalle-usuarios`) |
| `/datos-maestros/promo-codes` | Datos maestros | Códigos promocionales |
| `/datos-maestros/cms` | Datos maestros | Contenidos (CMS) |
| `/reportes/reporte-movimientos` | Reportes | Movimientos |
| `/reportes/reporte-semanal` | Reportes | Reporte semanal (FUA) |
| `/reportes/usuario-pe` | Reportes | Actividad de usuarios PE (PNR de compra, usuarios creados/modificados) |
| `/finanzas/gestion-linea-credito` | Finanzas | Gestión de línea de crédito |
| `/reservas/modificacionPNR` | Reservas | Buscar + modificar PNR |
| `/reservas/cancelacionPNR` | Reservas | Buscar + cancelar PNR |
| `/reservas/crear-pnr` · `crear-pnr-grupal` | Reservas | Creación de PNR individual / grupal |
| `/seguridad/roles-perfiles` | Seguridad | Roles y perfiles |
| `/cambiar-contrasenia` | Sesión | Cambio de contraseña |

---

## Dependencias externas (HTTP)

| Servicio | Config key (env) | URL en QA | Cuándo se llama |
|----------|------------------|-----------|-----------------|
| `corporate-business-bl` | `VUE_APP_CORPORATE_BUSINESS_BL` | `dev-api.skyairline.com/corporate/business/v1/` | Entidades, gestión corporativa |
| `corporate-reports-bl` | `VUE_APP_CORPORATE_REPORTS_BL_URL` | `dev-api.skyairline.com/corporate/reports/v1` | Reportes de movimientos/semanales |
| `business-user` | `VUE_APP_BUSINESS_USERS_URL` | `dev-api.skyairline.com/business/user/v1/` | Usuarios/gestores |
| `business-management` | `VUE_APP_BUSINESS_MANAGEMENT` | `/business/management` (APIM) | Gestión business |
| `business-login` | `VUE_APP_BUSINESS_LOGIN` | `/business/login` (APIM) | Autenticación |
| `wallet` v2 | `VUE_APP_SKY_WALLET_API` | `dev-api.skyairline.com/wallet/v2/` | Billetera / línea de crédito |
| `sws-integration-retrieve-pnr` | `VUE_APP_SWS_INTEGRATION_RETRIEVE_PNR_URL` | `sws-integration-retrieve-pnr-qa.skyairline.com/v1` | Recuperar PNR (Sabre) |
| `portal-estado-be` (PerúCompras) | `VUE_APP_SKY_PERU_BACK` | `portalestado-be-qa.skyairline.com` | Portal del Estado PE |
| `digitalgateway` | `VUE_APP_SKY_BUS_URL` | `digitalgateway-stage.skyapis.app` | Bus/gateway digital |

> Las llamadas vía APIM usan `subscription-key` por servicio (`*_SUBSCRIPTION_KEY`). reCAPTCHA en formularios sensibles (`VUE_APP_RECAPTCHA_KEY`).

---

## Variables de entorno (`.env.{local,qa,stage,production}`)

```
VUE_APP_BASE_URL                        # base APIM (dev/stage/prod)
VUE_APP_CORPORATE_BUSINESS_BL           # BL negocio corporativo
VUE_APP_CORPORATE_BUSINESS_SUBSCRIPTION_KEY
VUE_APP_CORPORATE_REPORTS_BL_URL        # BL reportes corporativos
VUE_APP_BUSINESS_USERS_URL              # MS usuarios business
VUE_APP_BUSINESS_MANAGEMENT / _USERS / _LOGIN
VUE_APP_SKY_WALLET_API / _KEY / _SUBSCRIPTION_KEY   # wallet v2
VUE_APP_SWS_INTEGRATION_RETRIEVE_PNR_URL / _KEY     # retrieve PNR (Sabre)
VUE_APP_SKY_PERU_BACK / _FRONT          # portal del Estado PE
VUE_APP_SKY_BUS_URL                     # digitalgateway
VUE_APP_STATE_PORTAL_SUBSCRIPTION_KEY
VUE_APP_SKY_TICKET_BUCKET / _PERU_TICKET_URL        # tickets en S3
VUE_APP_RECAPTCHA_KEY
```

---

## Estructura principal

```
src/
├── router.js               # rutas (dashboard, datos-maestros, reportes, finanzas, reservas, seguridad)
├── api/
│   ├── corporate/          # booking, movements, business-management, users, wallet, reports, entity
│   ├── request/            # flightRequest, userRequest, reportRequest, authRequest, entityRequest, buyRequest, promoCodeRequest, cmsRequest
│   ├── *-intance.js        # instancias axios por servicio (corporate-business, corporate-reports, business-user, wallet, business-login, sws)
├── store/modules/          # 23 módulos Vuex (security, authData, cart, users, entities, reports, movementsReports, promoCode, cms, mmb, invoice, payment, config, ...)
├── views/app/              # dashboards, dataMaster, reports, finance, reservation, reserve, security, sessions
├── components/             # datatable, chart, flight, reservation, uiKits, common
├── auth/                   # guards de sesión / JWT
└── lang/                   # i18n
```

---

## Flujo principal

```
1. Operador entra al portal → login (business-login) → JWT en cookie
2. Router aplica guard de sesión → carga módulo (datos-maestros / reportes / reservas / finanzas)
3. Vista dispara acción Vuex → instancia axios del servicio correspondiente
   - Entidades/gestores → corporate-business-bl / business-user
   - Reportes → corporate-reports-bl
   - Reserva PNR → sws-integration-retrieve-pnr (buscar) + corporate booking
   - Crédito → wallet v2
4. Respuesta se guarda en el store modular y se renderiza (tablas vue-good-table / charts)
```

---

## Notas especiales

- **Análogo peruano de mercado público (Chile)**: mismo patrón de backoffice corporativo del Estado, pero contra el stack `corporate/*` y `portal-estado` de Perú (PerúCompras). Verificar solapamiento funcional con `app-public-market-*` y `bo-sky-corporate-gateway`.
- **Multi-backend**: consume ~9 servicios distintos vía APIM con subscription keys por servicio; los `.env` traen las URLs reales por entorno (ver tabla).
- **Servido por Express** (`server.js`) con history-fallback: es SPA + host propio, no un microfrontend single-spa.
- Contiene claves/subscription keys en los `.env` versionados (dev/stage/prod) — revisar si deberían moverse a secretos de despliegue.
