# Initial Sale — flujo de compra B2C

- **Root-config**: `initial-sale` (`@skyairline/root-config`)
- **Layout**: `initial-sale/src/web-apps-layout.html`
- **Redirect raíz**: `/` → `/es/chile`
- **Prefijo de todas las rutas**: `/:language/:homeMarket`

Es el flujo de compra de un pasaje desde cero. Todas las páginas viven bajo el prefijo de
idioma y mercado, y comparten header, login, header corporativo y footer siempre montados.

---

## Árbol

```
/:language/:homeMarket
│
├── [siempre activos]
│   ├── @sky/app-retail-header ............................ app-retail-header
│   ├── @skyairline/app-sky-login ........................ app-sky-login
│   ├── @skyairline/app-business-header .................. app-business-header
│   └── @sky/app-retail-footer (props: useFlatVersion) ... —
│
├── (default) ── PASO 1 · Búsqueda y selección de vuelo
│   ├── col.1 @skyairline/flight-box ..................... flight-box
│   ├── col.1 @skyairline/is-flight-selector ............. is-flight-selector
│   └── col.2 @skyairline/app-shopping-cart .............. app-shopping-cart
│
├── /seats ──────── PASO 2 · Selección de asientos
│   ├── @skyairline/seats-mfe ........................... seats-availability
│   └── @skyairline/footer-shopping-cart ................ footer-shopping-cart
│
├── /passenger-detail ── PASO 3 · Datos de pasajeros
│   ├── @skyairline/passenger-detail-mfe ................ passenger-detail
│   └── @skyairline/footer-shopping-cart ................ footer-shopping-cart
│
├── /additional-services ── PASO 4 · Ancillaries (equipaje, servicios)
│   ├── @skyairline/ancillaries-mfe ..................... ancillaries-availability
│   └── @skyairline/footer-shopping-cart ................ footer-shopping-cart
│
├── /checkout ───── PASO 5 · Pago
│   ├── col.1 @skyairline/app-retail-payment-process ..... app-retail-payment-process
│   └── col.2 @skyairline/app-shopping-cart .............. app-shopping-cart
│
├── /booking ────── PASO 6 · Confirmación de compra
│   └── @skyairline/purchase-confirmation-mfe ........... app-reservation-order
│
├── /register ..... @skyairline/app-accounts ............ —
├── /login ........ @skyairline/app-accounts ............ —
├── /forgot-password  @skyairline/app-accounts ......... —
│
├── /profile ────── Perfil (sidebar + contenido)
│   ├── [sidebar] @skyairline/app-retail-sidebar ........ —
│   ├── /sky-my-profile
│   │     └── @skyairline/app-retail-account-profile .... app-retail-account-profile
│   ├── /points-purchase ── Compra de puntos SKY Plus
│   │     ├── @skyairline/app-retail-lyt-points-purchase  —
│   │     └── /payment-process
│   │           └── @skyairline/app-retail-payment-process  app-retail-payment-process
│   └── /wallet
│         └── @skyairline/app-retail-wallet ............. app-retail-wallet
│
└── /page-error ... @skyairline/app-page-error .......... error-page-hive
```

---

## Notas de layout

- **Dos columnas** en el paso 1 y en `/checkout`: contenido principal + carrito lateral
  (`main-apps-2c-to-1c`).
- **Una columna** en `/seats`, `/passenger-detail` y `/additional-services`
  (`main-apps-1c-static`): ahí el carrito aparece como barra inferior
  (`@skyairline/footer-shopping-cart`) en vez de sidebar.
- `/booking` no tiene contenedor de grilla: el MFE de confirmación ocupa todo el ancho.
- Todo el bloque de pasos está dentro de `div.desktop-layout` (máx. 1216px, 1312px en ≥1920px).

## Ruta de compra completa

```
(default) → /seats → /passenger-detail → /additional-services → /checkout → /booking
```

El estado entre pasos lo comparten los MFEs vía `util-shopping-cart`, `util-sale-core` y
`util-registry-manager` (librerías, no rutas).

## Repos relacionados sin ruta propia

`util-shopping-cart`, `util-sale-core`, `util-registry-manager`, `util-login-store`,
`util-login-api`, `util-payment-management-store`, `util-services-addition`,
`utils-marking-google-analytics`, `util-survey`, `designsystem`.

## Assets externos inyectados

`assetsEngine.js` inyecta Google Tag Manager y VWO (`vwo.js`); `mockUpsEngine.js` y
`mock-planes.html` / `transition-page.html` son la pantalla de transición entre pasos.
