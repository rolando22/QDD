# SKYIN — backoffice interno

- **Root-config**: `root-skyin`
- **Layout**: `root-skyin/src/microfrontend-layout.html`
- **Sin prefijo de idioma/mercado**: las rutas cuelgan de la raíz
- **Redirect**: `/` → `auth/login` (dentro del `<route default>`)

Backoffice de uso interno de Sky. A diferencia de los portales públicos, usa el scope
`@skyin/` y estructura sidebar + contenido en todas las rutas autenticadas.

---

## Árbol

```
[siempre activo]
└── @skyin/app-skyin-header

├── /auth ............... @sky/app-auth-cloud        · login
├── /reset-password ..... @sky/app-auth-cloud        · recuperar clave
│
└── (default) ── ÁREA AUTENTICADA  [redirect / → auth/login]
    ├── [sidebar] @skyin/app-skyin-sidebar
    └── [contenido]
        │
        ├── /base ......................... @skyin/app-skyin-home            · home del backoffice
        │
        ├── FINANZAS Y PAGOS
        │   ├── /financial ............... @skyin/app-financial-module
        │   ├── /payout-refund ........... @skyairline/app-skyin-payout-refund
        │   ├── /payout-refund-reports ... @skyin/app-skyin-refunds
        │   ├── /payrolls ................ @skyairline/app-skyin-payout-payroll
        │   ├── /pe-receipts-misc ........ @skyin/app-voucher-peru          · comprobantes Perú
        │   └── /igv-statement ........... @skyin/app-igv-statement         · declaración IGV (PE)
        │
        ├── VENTA Y ÓRDENES
        │   ├── /order ................... @skyin/app-skyin-order
        │   ├── /indirect-sale ........... @skyin/app-indirect-sale
        │   ├── /check-out ............... @skyin/app-skyin-check-out
        │   └── /resend-receipt .......... @skyin/app-skyin-resend-receipt
        │
        ├── OPERACIÓN
        │   ├── /manifest ................ @skyin/app-skyin-manifest
        │   ├── /adp ..................... @skyin/app-skyin-adp-manifest
        │   ├── /aeropathways ............ @skyin/aeropathways-manager-module
        │   ├── /bau ..................... @skyin/aeropathways-manager-module   (mismo MFE)
        │   ├── /airport-routes-admin .... @skyairline/app-skyin-routers
        │   └── /fit ..................... @skyin/app-fit-information
        │
        ├── AFECTACIONES
        │   └── /affectations
        │       ├── /protected ........... @skyin/app-skyin-affectations
        │       ├── /notifications ....... @skyin/app-skyin-affectations
        │       └── /customer-notification  @skyin/app-skyin-notifications
        │
        ├── COMERCIAL
        │   └── /dynamic-bundles-deployment  @skyin/app-dynamic-bundles-deployment-module
        │
        ├── CLIENTES Y EMPRESAS
        │   ├── /business-management ..... @skyin/app-skyin-business-management
        │   └── /profiles ................ @SkyIn/app-skyplus-profiles
        │
        ├── WALLET
        │   └── /sky-wallet .............. @skyin/app-skyin-wallet-report
        │
        └── /payment-link ................ @skyin/app-skyin-payment-link   · repo no clonado
```

---

## Notas

- **`/aeropathways` y `/bau` montan el mismo MFE** (`aeropathways-manager-module`). Son dos
  entradas al mismo módulo.
- **Tres scopes conviven**: `@skyin/` (mayoría), `@skyairline/` (`app-skyin-payout-refund`,
  `app-skyin-payout-payroll`, `app-skyin-routers`) y `@SkyIn/` con mayúsculas
  (`app-skyplus-profiles`) — el casing importa en el importmap.
- `/affectations` es la única rama con sub-rutas de segundo nivel.
- El redirect a `auth/login` vive **dentro** del `<route default>`, no en la raíz del router.

---

## Módulos de backoffice sin ruta en este layout

El dominio "Publish" tiene ~48 módulos. Los que **no** aparecen en `root-skyin` se montan en
otros shells de backoffice (SKYOPS, Portal Wallet Backoffice) o se cargan dinámicamente:

**SKYOPS** (operaciones de vuelo): `skyops-md-aircrafts-module`, `skyops-md-aircrafttypes-module`,
`skyops-md-config-module`, `skyops-md-crew-module`, `skyops-md-flight-assignment-module`,
`skyops-md-flights-module`, `skyops-md-managers-module`, `skyops-md-notifications-module`,
`skyops-md-weightbalance-module`, `skyops-reports-documents-module`.

**Wallet BO**: `wallet-frame-module`, `wallet-md-config-module`,
`wallet-users-compensation-module`, `wallet-users-sernac-module`, `sky-wallet-lib`,
`portal-wallet-backoffice`, `portal_wallet_back_office`.

**SKYIN adicionales**: `skyin-adp-module`, `skyin-auth-module`, `skyin-boarding-app-backoffice-module`,
`skyin-charters-module`, `skyin-clients-module`, `skyin-corp-benefits-module`,
`skyin-credit-line-module`, `skyin-deudores-upload-module`, `skyin-finance-module`,
`skyin-financial-module`, `skyin-gestor-procesos-conciliacion-module`,
`skyin-giftcard-manager-module`, `skyin-groups-booking`, `skyin-manifest-extractor-module`,
`skyin-payments-module`, `skyin-payments-upload-module`, `skyin-reacomodation-module`,
`skyin-refund-control-module`, `skyin-refund-display-module`, `skyin-release-strategy-module`,
`skyin-report-issuedpnrs-module`, `skyin-send-mails-module`, `skyin-users-manager-module`,
`skyin-voucher-display-module`, `skyin-voucher-expiration`, `skyin-wallet-paymentlink-module`.

**Otros**: `atos-validation-engine`, `auth-module`, `base-module`, `sky-login-module`,
`ops-dowdoi-simulator-module`, `sky-design-system`, `skycargosupplier-manifest-module`.

> Estos nombres salen del índice de repos, no de un layout. Para mapearlos a rutas hay que
> abrir el shell correspondiente — `root-skyin` no los declara.
