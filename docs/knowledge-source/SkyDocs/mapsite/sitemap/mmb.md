# MMB — Manage My Booking

- **Root-config**: `mmb`
- **Layout**: `mmb/src/microfrontend-layout.html`
- **Redirect raíz**: `/` → `/es/chile`
- **Prefijo de todas las rutas**: `/:language/:homeMarket`

Portal de gestión post-venta: el pasajero recupera su reserva y desde ahí cambia el vuelo,
pide devolución, endosa, agrega asientos o servicios, actualiza pasajeros o abre un reclamo.
Es el portal con más rutas de todos.

---

## Árbol

```
/:language/:homeMarket
│
├── [siempre activos]
│   ├── @sky/app-retail-header ............................ app-retail-header
│   ├── @skyairline/app-business-header .................. app-business-header
│   ├── @skyairline/app-public-market-header ............. app-public-market-header
│   ├── @skyairline/util-chatbot-sdk (props getChatbotProps)  util-chatbot-sdk
│   ├── @skyairline/app-sky-login ....................... app-sky-login
│   └── @sky/app-retail-footer .......................... —
│
├── (default) ── Buscar reserva (entrada al portal)
│   └── @skyairline/mmb-search-booking .................. mmb-search-booking
│
├── /dashboard ─── Panel de la reserva recuperada
│   ├── @skyairline/mmb-dashboard ...................... mmb-dashboard
│   └── @skyairline/app-shopping-cart (oculto, .d-none)  app-shopping-cart
│
├── CAMBIO DE VUELO
│   ├── /exchange ............ @skyairline/mmb-exchange ....... mmb-exchange
│   ├── /exchange/modify-flight  mmb-exchange + carrito (2 col.)  mmb-exchange
│   ├── /exchange/overview ... mmb-exchange + carrito (2 col.) .. mmb-exchange
│   └── /exchange-success .... @skyairline/mmb-exchange ....... mmb-exchange
│
├── DEVOLUCIÓN Y ENDOSO
│   ├── /refund .............. @skyairline/mmb-refund ......... mmb-refund
│   └── /endorsement ......... @skyairline/mmb-endorsement .... mmb-endorsement
│
├── ANCILLARIES Y ASIENTOS
│   ├── /seats ─────────────── 2 columnas
│   │     ├── @skyairline/seats-mfe .................... seats-availability
│   │     └── @skyairline/app-shopping-cart ............ app-shopping-cart
│   ├── /additional-services ─ 2 columnas
│   │     ├── @skyairline/ancillaries-mfe .............. ancillaries-availability
│   │     └── @skyairline/app-shopping-cart ............ app-shopping-cart
│   ├── /ancillaries-success . @skyairline/ancillaries-successful  ancillaries-successful
│   └── /ancillaries-error ... @skyairline/ancillaries-error ..... ancillaries-error
│
├── PAGO
│   └── /payment-process ───── 2 columnas
│         ├── @skyairline/app-retail-payment-process ... app-retail-payment-process
│         ├── @skyairline/app-public-market-checkout ... app-public-market-checkout
│         └── @skyairline/app-shopping-cart ............ app-shopping-cart
│
├── DATOS DE PASAJERO
│   ├── /passenger ........... @skyairline/mmb-update-passenger  mmb-update-passenger
│   ├── /prefill ............. @skyairline/sky-form-passengers . —
│   └── /ffn ................. @skyairline/mmb-ffn ............. mmb-ffn
│
├── ATENCIÓN
│   ├── /claim-form .......... @skyairline/mmb-claim-form ...... mmb-claim-form
│   └── /contact-form ........ @skyairline/mmb-contact-form .... mmb-contact-form
│
├── CUENTA
│   ├── /register ............ @skyairline/app-sky-registeraccount  app-sky-registeraccount
│   ├── /profile/wallet ...... @skyairline/app-retail-wallet .... app-retail-wallet
│   └── /profile ──────────── sidebar + contenido
│         ├── [sidebar] @skyairline/app-retail-sidebar ......... —
│         └── /sky-my-profile
│               └── @skyairline/app-retail-account-profile ..... app-retail-account-profile
```

---

## Notas de layout

- `/payment-process` monta **dos MFEs de checkout en la misma ruta**: el de retail y el de
  mercado público. Cuál se activa depende del contexto de la reserva — MMB atiende también
  reservas del canal estatal, por eso además carga `app-public-market-header`.
- `/seats` es la única ruta envuelta en `div.desktop-layout`; el resto cuelga directo de
  `div.height-footer` (`min-height: 70vh`).
- El carrito en `/dashboard` se monta **oculto** (`.d-none`): se instancia para tener el estado
  disponible, no para mostrarse.
- `/exchange`, `/exchange-success`, `/exchange/modify-flight` y `/exchange/overview` montan
  **el mismo MFE** (`mmb-exchange`); cambia el layout: las dos últimas agregan el carrito.

## Flujos típicos

```
Cambio:     (default) → /dashboard → /exchange → /exchange/modify-flight → /exchange/overview → /payment-process → /exchange-success
Ancillary:  (default) → /dashboard → /additional-services → /payment-process → /ancillaries-success | /ancillaries-error
Devolución: (default) → /dashboard → /refund
Endoso:     (default) → /dashboard → /endorsement
```

## Landings relacionadas (viven en el portal Retail, no acá)

- `/standby` → `app-landing-standby-mmb`
- `/devoluciones` → `app-landing-refunds`

## Repos relacionados sin ruta propia

`util-state-mmb` (estado compartido entre los MFEs de MMB), `util-shopping-cart`.
