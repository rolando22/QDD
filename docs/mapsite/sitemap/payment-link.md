# Payment Link — pago por enlace

- **Root-config**: `payment-link`
- **Layout**: `payment-link/src/microfrontend-layout.html`
- **Prefijo**: `/:language/:homeMarket` (sin redirect raíz)

Portal al que llega un cliente desde un link de pago enviado por Sky (ventas de grupos,
call center, kiosco, corporativo). Cada rama es un tipo de link distinto.

---

## Árbol

```
/:language/:homeMarket
│
├── /reservation/:id (exact) ── PAGO DE UNA RESERVA
│   ├── [header sticky]
│   │     ├── @sky/app-retail-header ................ app-retail-header
│   │     ├── @skyairline/app-sky-login ............. app-sky-login
│   │     └── @skyairline/app-business-header ....... app-business-header
│   ├── @skyairline/app-retail-payment-link ......... app-retail-payment-link
│   ├── @skyairline/app-retail-payment-process ...... app-retail-payment-process
│   └── @sky/app-retail-footer ..................... —
│       (el carrito está comentado en el layout)
│
├── /payment ── RESULTADOS DE PAGO
│   ├── /kiosk-success ── Pago exitoso desde kiosco
│   │     ├── @sky/app-retail-header ............... app-retail-header
│   │     ├── @skyairline/kiosk-success ............ —
│   │     └── @sky/app-retail-footer ............... —
│   └── /success/:id ── Confirmación de pago por link
│         ├── @sky/app-retail-header ............... app-retail-header
│         ├── @skyairline/app-retail-confirmation-payment-link  app-confirmation-payment-link
│         └── @sky/app-retail-footer ............... —
│
├── /corpo/reservation/:id (exact) ── VARIANTE CORPORATIVA
│   ├── [header sticky] @skyairline/app-business-header  app-business-header
│   ├── @skyairline/app-business-login ............. app-business-login
│   └── @sky/app-retail-footer .................... —
│
├── /login ── Login corporativo
│   ├── [header sticky] @skyairline/app-business-header  app-business-header
│   └── @skyairline/app-business-login ............. app-business-login
│
└── /profile ── Perfil
    ├── [sidebar] @skyairline/app-retail-sidebar ... —
    ├── /sky-my-profile → app-retail-account-profile  app-retail-account-profile
    └── /wallet         → app-retail-wallet ........ app-retail-wallet
```

---

## Notas

- **`/corpo/reservation/:id` monta el login, no el pago**: la variante corporativa exige
  autenticarse antes; el pago propiamente dicho ocurre después, en el flujo corporativo.
- `/payment/success/:id` monta header y footer de retail alrededor de la confirmación.
- El header/footer **no son globales acá**: cada rama declara los suyos. Es el único portal
  donde el chrome se decide por ruta.
- El carrito está comentado en `/reservation/:id` (`landing-payment-link__shopping-cart`).
- Los mocks del repo (`mock-cart.html`, `mock-claim.html`, `mock-header.html`,
  `mock-footer.html`, `mock-planes.html`) son para desarrollo local, no se despliegan.

## Backend relacionado

`process-payment-link-bl`, `process-payment-link-is-bl`, `management-payment-link-publisher-ms`,
`management-payment-link-subscriber-ms`, `payement-groupsalesnotifier-il` (ventas de grupos),
`skyin-wallet-paymentlink-module` (generación del link desde el backoffice).
