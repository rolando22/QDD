# Mercado Público — canal estatal

Es el único canal con **dos root-config**: uno para el portal de gestión y otro para su
propio flujo de venta inicial.

| Root-config (repo) | Rol |
|--------------------|-----|
| `root-public-market` | Portal del organismo público: declaración, home, gestión, viajes, checkout |
| `root-public-market-initial-sale` | Flujo de compra completo, clonado del Initial Sale B2C |

---

## 1. Portal — `root-public-market`

- **Layout**: `root-public-market/src/microfrontend-layout.html`
- **Redirect raíz**: `/` → `/es/chile`
- **Prefijo**: `/:language/:homeMarket`

```
[siempre activo]
└── @skyairline/app-public-market-header ................ app-public-market-header

/:language/:homeMarket
│
├── (default) ── Declaración (gate de entrada al canal)
│   └── @skyairline/app-public-market-declaration (props: token)  app-public-market-declaration
│
├── /home ──────── Home del organismo
│   ├── @skyairline/app-public-market-declaration (props: token)  app-public-market-declaration
│   ├── @skyairline/app-business-navbar (props: token) . app-business-navbar
│   └── @skyairline/app-public-market-home (props: token)  app-public-market-home
│
├── /management ── Gestión (reutiliza el MFE corporativo)
│   ├── @skyairline/app-business-navbar ................ app-business-navbar
│   └── @skyairline/app-business-management ............ app-business-management
│
├── /my-travels ── Viajes (reutiliza el MFE corporativo)
│   ├── @skyairline/app-business-navbar ................ app-business-navbar
│   └── @skyairline/app-business-travels ............... app-business-travels
│
├── /checkout ──── Pago
│   └── @skyairline/app-retail-payment-process ......... app-retail-payment-process
│       (+ hueco reservado para el carrito, sin MFE montado)
│
└── /booking ───── Confirmación
    └── @skyairline/purchase-confirmation-mfe .......... app-reservation-order
```

Notas:

- La **declaración se monta dos veces**: como ruta default y también dentro de `/home`. Es el
  paso obligatorio de declaración del organismo antes de operar.
- El **footer está comentado** en el layout: este portal se despliega sin `app-retail-footer`.
- `get-chatbot-props.ts` existe en `src/`, pero el layout **no monta** `util-chatbot-sdk`.
- Reutiliza `app-business-navbar/management/travels` del portal corporativo tal cual.

---

## 2. Venta inicial — `root-public-market-initial-sale`

- **Layout**: `root-public-market-initial-sale/src/web-apps-layout.html`
- **Redirect raíz**: `/` → `/es/chile`
- **Prefijo**: `/:language/:homeMarket`

```
/:language/:homeMarket
│
├── [siempre activos]
│   ├── @sky/app-retail-header ......................... app-retail-header
│   ├── @skyairline/app-sky-login ..................... app-sky-login
│   ├── @skyairline/app-public-market-header .......... app-public-market-header
│   └── @sky/app-retail-footer ........................ —
│
├── /register ..... @skyairline/app-sky-registeraccount  app-sky-registeraccount
│
├── (default) ── PASO 1 · Búsqueda y selección de vuelo (2 columnas)
│   ├── @skyairline/flight-box ........................ ver nota de resolución ▼
│   ├── @skyairline/is-flight-selector ................ ver nota de resolución ▼
│   └── @skyairline/app-shopping-cart ................. app-shopping-cart
│
├── /seats ──────── PASO 2 · Asientos (2 columnas, con carrito)
│   ├── @skyairline/seats-mfe ......................... seats-availability
│   └── @skyairline/app-shopping-cart ................. app-shopping-cart
│
├── /passenger-detail ── PASO 3 · Pasajeros (2 columnas, con carrito)
│   ├── @skyairline/passenger-detail-mfe .............. ver nota de resolución ▼
│   └── @skyairline/app-shopping-cart ................. app-shopping-cart
│
├── /additional-services ── PASO 4 · Ancillaries (2 columnas)
│   ├── @skyairline/ancillaries-mfe ................... ancillaries-availability
│   └── @skyairline/app-shopping-cart ................. app-shopping-cart
│
├── /checkout ───── PASO 5 · Pago (checkout PROPIO del canal)
│   ├── @skyairline/app-public-market-checkout ........ app-public-market-checkout
│   └── @skyairline/app-shopping-cart ................. app-shopping-cart
│
├── /booking ────── PASO 6 · Confirmación
│   └── @skyairline/purchase-confirmation-mfe ......... app-reservation-order
│
├── /profile ────── Perfil
│   ├── [sidebar] @skyairline/app-retail-sidebar ...... —
│   ├── /sky-my-profile → @skyairline/app-retail-account-profile  app-retail-account-profile
│   └── /wallet         → @skyairline/app-retail-wallet .......... app-retail-wallet
│
└── /page-error ... @skyairline/app-page-error ........ error-page-hive
```

### Diferencias contra el Initial Sale B2C

| | Initial Sale (B2C) | Mercado Público IS |
|---|---|---|
| Header de canal | `app-business-header` | `app-public-market-header` |
| Checkout | `app-retail-payment-process` | `app-public-market-checkout` |
| Carrito en pasos 2–4 | barra inferior (`footer-shopping-cart`) | sidebar en 2 columnas |
| Registro | `app-accounts` (`/register`, `/login`, `/forgot-password`) | `app-sky-registeraccount` (solo `/register`) |
| `/profile/points-purchase` | sí | no |

---

## ▼ Nota de resolución de paquetes (importante)

El layout nombra `@skyairline/flight-box`, `@skyairline/is-flight-selector` y
`@skyairline/passenger-detail-mfe`, pero existen **repos paralelos con el mismo nombre de paquete**:

| Nombre en el layout | Repo B2C | Repo Mercado Público |
|---|---|---|
| `@skyairline/flight-box` | `flight-box` | `app-public-market-flight-box` |
| `@skyairline/is-flight-selector` | `is-flight-selector` | `app-public-market-is-flight-selector` |
| `@skyairline/passenger-detail-mfe` | `passenger-detail` | `app-public-market-passenger-detail` |

Cuál se carga **no se decide en el código del root**: el importmap de `src/index.ejs` resuelve
cada paquete por variable de entorno (`SKY_APP_FLIGHT_BOX`, `SKY_APP_IS_FLIGHT_SELECTOR`,
`SKY_APP_PASSENGER_DETAIL`, …). Para saber qué build corre en cada ambiente hay que mirar los
values del despliegue del root, no este repo. Los `configuration-*-k8s` de Sky no contienen
estos frontends.

---

## Backoffice del canal

`portal-backoffice-perucompras` — backoffice de PerúCompras, fuera de estos dos roots.

## Backend del canal

`public-market-audits`, `public-market-bookings`, `public-market-bookings-subscriber`,
`public-market-business`, `public-market-extra-reservation-fields`, `public-market-fundaments-ms`,
`public-market-oc`, `public-market-passengers`, `public-market-redirection`,
`public-market-reports`, `public-market-user-auth`.
