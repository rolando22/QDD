# Backends por ruta — qué microservicios llama cada página

> Complemento del [site map](../SITEMAP.md). Para cada ruta, los servicios que consume el MFE
> que la monta, extraídos de los `src/services/` de cada repo.
> Última extracción: 06-08-2026.

Siguiendo la convención de Sky, cada afirmación está marcada:
**✅ Confirmado** (leído en el código) · **🔶 Inferencia** (deducido por nombre) · **❌ Faltante** (no verificable localmente).

---

## Cómo llaman los MFEs al backend

Ningún MFE llama a un microservicio por su host. Todos pasan por **Azure APIM**, con dos piezas:

```js
// patrón repetido en todos los MFEs
axios.create({
  baseURL: `${process.env.VUE_APP_APIM_URL}/<segmento>`,
  headers: { "ocp-apim-subscription-key": process.env.VUE_APP_APIM_NCD_KEY }
})
```

**✅ Confirmado.** El `<segmento>` de la baseURL es lo que identifica al servicio destino, y en
muchos repos el archivo del cliente lleva el nombre del BL — por ejemplo
`mmb-refund/src/services/clients/refund-rule-bl.js` apunta a `${APIM_URL}/refund-rule`.
Esa correspondencia nombre-de-archivo ↔ segmento es la evidencia más fuerte del mapeo.

Consecuencia práctica: **el frontend no sabe a qué microservicio llega**. La ruta real
`segmento APIM → microservicio` vive en la configuración de APIM, fuera de estos repos.
Lo de abajo es el segmento + el nombre que el propio MFE le da.

---

## 1. Login retail — el flujo que mejor se reconoce

Es el más interesante porque **la autenticación no la hace Sky**.

**✅ Confirmado** en `app-sky-login/src/services/`:

```
1. Firebase Auth (cliente)     signInWithEmailLink / getAuth
   └── firebase/auth.ts · firebase/firebase.ts
   No hay microservicio de Sky en el paso de credenciales.

2. clients-user-profile        PUT /v1/profile?integrationV2=true
   └── env VUE_APP_CLIENTS_USER_PROFILE
   Sincroniza el perfil una vez que Firebase devolvió el token.

3. travel-bank-account         GET /account   (Bearer <skyToken>)
   └── env VUE_APP_TRAVEL_BANK_ACCOUNT → 🔶 travel-bank-account-management-ms
   Trae el saldo de la billetera para pintarlo en el header.
```

**El flujo:** Firebase emite el token → el MFE hace upsert del perfil contra
`clients-user-profile` → pide el saldo de travel bank. Sky no valida contraseñas: delega
identidad en Firebase y solo mantiene el perfil espejado. `app-sky-login` también maneja
`oobCode` y `mode` de la URL — el link de recuperación de contraseña de Firebase.

También carga **Kount** (`VUE_APP_CLIENT_ID_KOUNT`) — antifraude, en el login.

> `app-sky-login` está montado **siempre activo** en Retail, Initial Sale, MMB, CDA y
> Mercado Público IS. Estos tres servicios se tocan en cualquier ruta de esos portales,
> no en una en particular.

---

## 2. Login corporativo — flujo distinto, sin Firebase

**✅ Confirmado** en `app-business-login`:

| Llamada | Env / servicio |
|---|---|
| `POST /auth/login` · `POST /v2/auth/login` | `VUE_APP_BUSINESS_LOGIN_BASEURL` → `business-login` |
| `POST /auth/password/recovery` | `business-login` |
| `GET /business` · `GET /businesses/holding` | `VUE_APP_BUSINESS_BUSINESS_BASEURL` → `business-management` |
| `GET /my-profile` | `VUE_APP_BUSINESS_USERS_BASEURL` → `business-users` |

**El flujo:** login propio de Sky (no Firebase) → resuelve la empresa y, si aplica, el holding
→ carga el perfil del usuario corporativo. Las rutas `/login/holding` y `/login/update-profile`
del portal montan **el mismo MFE**: son estados del mismo flujo, no pantallas distintas.

`business-mfa` y `business-credit-line` existen como microservicios del canal (OTP y código de
seguridad) pero **no se llaman desde este MFE** — 🔶 probablemente los invoca `business-login`
del lado servidor.

**Contraste que vale la pena:** dos portales de Sky autentican de forma incompatible —
retail con Firebase, corporativo con `business-login`. Payment Link monta los dos.

---

## 3. Initial Sale — ruta por ruta

### `(default)` · Búsqueda y selección de vuelo

`flight-box` — **✅ Confirmado**:

| Llamada | Servicio |
|---|---|
| `GET v1/aeropathways` · `GET v1/getRoutesList` | `VUE_APP_API_AEROPATH` → 🔶 `aero-path-ways-ms` |
| `GET /benefit-assignations/business/{id}` | `VUE_APP_CORPORATE_BENEFITS_BL_BASE_URI` → `corp-benefits-bl` |
| `POST /auth/redirect` | `VUE_APP_BUSINESS_LOGIN_BASE_URI` → `business-login` |
| `POST` · `GET` · `PATCH` (sin path) | `VUE_APP_BUSINESS_REDIRECTION_BASE_URI` → `business-redirection` |
| — | `VUE_APP_GROUPS_BASE_URI` → 🔶 ventas de grupos |
| — | `VUE_APP_UNLEASH_PROXY_URL` → feature flags |

`is-flight-selector` — **✅ Confirmado** (URLs completas leídas en cada servicio):

| Llamada | Servicio |
|---|---|
| `POST {BASE}/{FAREQUOTING}/v1/search/flight?stage=IS` | 🔶 `fare-quote-ms` / `flight-fare-bl` |
| `POST {BASE}/{LOWEST_FARES}/lowest-fares/v1/search` | `shopping-lowest-fares` |
| `POST {BASE}/{REGISTRY}/v1/registry/create` | `initial-sale-registry-management` |
| `POST {BASE}/bundles-availability` | 🔶 `pricing-bundles-bl` |
| `POST {BASE}/v1/products/brand` | `brand-products-ms` |
| — | `VUE_APP_API_BUTTER_URI` → ButterCMS (contenido) |

**El flujo:** el buscador resuelve rutas contra aeropathways; al buscar, se cotizan tarifas
(`fare quoting`), se piden las más bajas del calendario (`lowest-fares`) y los bundles;
al elegir vuelo se hace `registry/create` — **ese POST es el que abre el registro de venta**
y devuelve el id que arrastran todos los pasos siguientes. Es el hilo conductor de toda la compra.

Nótese que `flight-box` está lleno de lógica corporativa (beneficios, redirección, holding)
aunque sea el buscador público: es el mismo MFE para retail y B2B.

### `/seats` · Asientos

`seats-availability` — **✅ Confirmado**:

| Llamada | Servicio |
|---|---|
| `POST /v1/shopping/seats/sabre` | 🔶 `seats-availability-bl` → `seats-availability-ms` → Sabre DC |
| `POST /v1/shopping/blockedseats/add` | 🔶 `seats-availability-bl` |
| `GET /aeropath/v1/aeropathways` | 🔶 `aero-path-ways-ms` |
| `POST /v1/products/brand` | `brand-products-ms` |

El bloqueo de asiento (`blockedseats/add`) es una reserva temporal: el asiento queda tomado
antes de pagar.

### `/passenger-detail` · Pasajeros

`passenger-detail` — **✅ Confirmado**:

| Llamada | Servicio |
|---|---|
| `/api/business-passengers/*` | `business-passengers` (libreta corporativa) |
| `/api/public-market-passengers/*` | `public-market-passengers` |
| `POST /v1/registry/forgotFFN` | `initial-sale-registry-management` |
| — | `VUE_APP_API_PUBLIC_MARKET_FUNDAMENTS_BASE_URI` → `public-market-fundaments-ms` |
| — | Firebase (`api/auth-firebase.*`) |

Un solo MFE sirve los tres canales: retail, corporativo y estatal. La libreta de pasajeros
frecuentes solo aparece si venís del canal que corresponde.

### `/additional-services` · Ancillaries

`ancillaries-availability` — **✅ Confirmado**:

| Llamada | Servicio |
|---|---|
| `POST /v1/shopping/services` | `services-availability-bl` (carpeta `api/services-availability`) |
| `GET /aeropath/v1/aeropathways` | 🔶 `aero-path-ways-ms` |
| `POST /v1/products/brand` | `brand-products-ms` |

### `/checkout` · Pago

`app-retail-payment-process` — **✅ Confirmado**. El MFE **no** llama a los microservicios de
pasarela. Casi todas las rutas `/wallet` y `/v2/wallet` salen de `VUE_APP_API_GATEWAY_ADDRESS`
(`WALLET_MS_CONFIG` y `WALLET_API` son el mismo host).

Flujo canónico: [retail-checkout-payment](../../knowledge-source/flows/mdp/retail-checkout-payment.md).

```text
MFE → APIM /wallet → 🔶 sky-wallet-api → ✅ sky-ms-wallet
                                          → PaymentGatewayFactory (slug)
                                          → wallet-*-ms / wallet-deuna-il
                                          → sky-ms-crud-wallet
                                          → payment-management-publisher-ms
```

| Llamada del MFE | Destino inmediato | Quién ejecuta después |
|---|---|---|
| `POST /wallet/access-token/{id}` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` |
| `POST /v2/wallet/payment-methods` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` |
| `POST /v2/wallet/payment` · `/v2/wallet/payment/bnlp` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` (bnlp = buy now, pay later) |
| `POST /v2/wallet/payment/{}/{}/capture` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` |
| `GET /wallet/payment/status/{id}` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` |
| `POST /v2/wallet/niubiz/token` · `/niubiz/capture/{}` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` → `wallet-niubiz-ms` |
| `POST /v2/wallet/deuna/token` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` → `wallet-deuna-il` |
| `POST /wallet/paypal-tokenize/token` · `/agreement` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` → adapter PayPal |
| `POST /v2/wallet/redeem-giftcard` · `/check/voucher-giftcard` | 🔶 `sky-wallet-api` | check giftcard puede ir a `wallet-giftcard-ms`; redeem pasa por `sky-ms-wallet` |
| `GET /v2/wallet/credit-line/{}` | 🔶 `sky-wallet-api` | 🔶 `wallet-credit-line-bff` / BL |
| `GET /wallet/validate/ruc/{}` | 🔶 `sky-wallet-api` | 🔶 `wallet-ruc-ms` |
| `POST /wallet/validate-installments` | 🔶 `sky-wallet-api` | ✅ `sky-ms-wallet` |
| `GET /sky-cash/account` | ✅ `wallet-skycash-ms` (`VUE_APP_SKY_CASH_API_URL`) | canal lateral; el cargo vuelve a Wallet |
| Travel Bank account | ✅ URI de account | canal lateral; slug `travel-bank` cobra en Wallet |
| `GET /user/branchoffices/main-data` | `business-users` | corporativo |
| — | `VUE_APP_BUSINESS_BOOKINGS_URI` → `business-bookings` | BNPL corporativo |

**El flujo de pago:** `payment-methods` → tokenización opcional (Niubiz / DEUNA / PayPal **vía Wallet API**)
→ `payment` → `capture` si aplica → polling de `payment/status` → evento `wallet-order-settled`.
Hay un microservicio por medio, pero **el router es `sky-ms-wallet`**, no el MFE.

Pagos combinados (parcial + pasarela), documentados aparte:

- [Loyalty / SKY Plus](../../knowledge-source/flows/mdp/combined-payment-loyalty.md)
- [Billetera SKY (SkyCash) / Travel Bank](../../knowledge-source/flows/mdp/combined-payment-billetera.md)
- [Giftcard / travel voucher](../../knowledge-source/flows/mdp/combined-payment-voucher.md)

### `/booking` · Confirmación

`app-reservation-order` — **✅ Confirmado** solo a nivel env: `VUE_APP_API_SKYAIRLINE_REGISTRY`
→ `initial-sale-registry-management`. Cierra el registro abierto en el paso 1.

---

## 4. MMB — ruta por ruta

### `(default)` · Buscar reserva

`mmb-search-booking` — **✅ Confirmado** por nombre de carpeta de servicio:

| Servicio (carpeta) | Llamada |
|---|---|
| `get-reservation-bff` | recupera el PNR completo |
| `servicing-city-code-ms` | `POST` de códigos de ciudad |
| `routes/airports` | `GET /aeropath/v1/aeropathways` |
| `contactability` | feature flag de SKY Plus |
| `settings` | `VUE_APP_CHECK_IN_SETTINGS_URI` (mantenimiento / check-in) |

`get-reservation-bff` es la pieza central de todo MMB: agrega en una respuesta lo que los
frontends necesitan de una reserva.

### `/dashboard` · Panel de la reserva

`mmb-dashboard` — **✅ Confirmado**:

| Llamada | Servicio |
|---|---|
| `POST /registry/v1/create` · `/registry/v1/emmit` | `initial-sale-registry-management` |
| `POST /chatbot/v1/receipt/send` | 🔶 envío de comprobante por chatbot |
| `POST /v1/products/brand` | `brand-products-ms` |
| `GET /aeropath/v1/aeropathways` | 🔶 `aero-path-ways-ms` |
| `api/special-services-request` | 🔶 SSR (servicios especiales) |
| — | `VUE_APP_URL_BOARDING_PASS`, `VUE_APP_AIRLINES_API_URL` |

Detalle revelador: el dashboard **crea un registro nuevo** (`registry/v1/create`). Cualquier
gestión post-venta que implique cobro abre su propio registro de venta, igual que una compra.

### `/exchange*` · Cambio de vuelo

`mmb-exchange` — **✅ Confirmado**:

| Llamada | Carpeta / servicio |
|---|---|
| `POST /v1/search` | `find-offers` |
| `POST /v1/select-flight` | `select-flight` (env `VUE_APP_SELECT_FLIGHT_MS_JIPCC`) |
| `POST /v1/total-detail` | `total-detail` |
| `POST /register/v2` | `register/exchange` |
| `POST` lowest fares | `shopping-lowest-fares` |
| `POST /v1/products/brand` | `brand-products-ms` |
| — | `offload`, `servicing-city-code-ms`, `routes` |

**El flujo:** buscar ofertas de cambio → seleccionar vuelo → calcular la diferencia
(`total-detail`) → registrar el cambio (`register/v2`) → pagar en `/payment-process`.

### `/refund` · Devolución

`mmb-refund` — **✅ Confirmado**, los nombres de los clientes son explícitos:

| Llamada | Cliente → segmento APIM |
|---|---|
| `POST /rules/v2/validate` | `refund-rule-bl` → `${APIM}/refund-rule` |
| `POST /v1/pnr/cancel/quote` | `pnr-cancel-refund-bl` → `${APIM}/pnr-refund` |
| `POST /register/v1` · `/register/v1/confirm` · `/confirm/ticket` | `register-refund-bl` → `${APIM}/refund` |
| `POST /v1/ticket` | `ticket-management-bl` → `${APIM}/ticket` |
| `POST /offload/keep-seat/pnr` | `offload-request` → `${APIM}/offload-request` |

**El flujo:** validar reglas de devolución → cotizar el monto → registrar → confirmar →
emitir el ticket de devolución. El `offload/keep-seat` libera o retiene el asiento según el caso.

### `/endorsement` · Endoso

`mmb-endorsement` — **✅ Confirmado**: `POST /v1/ticket` contra `${APIM}/ticket`
(`ticket-management-bl`). 🔶 El backend del endoso propiamente dicho es
`booking-transfer-endorsement-bl` / `-ms`, que este MFE no llama directo.

### `/claim-form` y `/contact-form` · Atención

| MFE | Llamada | Servicio |
|---|---|---|
| `mmb-claim-form` | `POST /form/claim/v1/notify` · `/v1/ticket` | 🔶 notificador de reclamos + `ticket-management-bl` |
| `mmb-contact-form` | `POST /v1/cases` · `/v1/email/validate` · `/v1/ticket` | 🔶 `servicios-ticket-management-bl` → Salesforce |

`/v1/cases` termina en Salesforce: los casos de atención se crean allí.

### Resto de MMB

| Ruta | Servicios |
|---|---|
| `/ffn` | `VUE_APP_SWS_PASSENGER_URL` → `sws-passenger-il` (actualiza el Frequent Flyer Number en Sabre) ✅ |
| `/passenger` | `VUE_APP_CHECKIN_URL`, `VUE_APP_REGISTER_SKY_PLUS_URL` ✅ |
| `/seats`, `/additional-services` | mismos servicios que en Initial Sale (mismos MFEs) ✅ |
| `/payment-process` | mismos servicios de wallet que el checkout retail, más `app-public-market-checkout` ✅ |

---

## 5. Corporativo — ruta por ruta

**✅ Confirmado**:

| Ruta | Llamada | Servicio |
|---|---|---|
| `/login*` | `POST /auth/login`, `/v2/auth/login`, `/auth/password/recovery` | `business-login` |
| `/login*` | `GET /business`, `/businesses/holding` | `business-management` |
| `/login*` | `GET /my-profile` | `business-users` |
| `/home` | — | solo `VUE_APP_INITIAL_SALES_BASE_URI` (redirige a comprar) |
| `/management` | `GET /users` | `business-users` |
| `/management` | `/business/branchoffices` | `business-branchoffices` |
| `/management` | `/businesses/{id}/admins` | `business-management` |
| `/management` | `/documents` | `business-documents` |
| `/my-travels` | `/bookings` | `business-bookings` |
| `/my-travels` | `/movements` | `business-movements` |
| `/my-travels` | `/purchase-document` | `business-documents` |
| `/my-travels` | `/report/movements` | `corporate-reports-bl` |
| `/my-travels` | — | `public-market-bookings` (env `PM_BOOKINGS_BASEURL`) |
| `/frequent-passengers` | `/frequent-passengers`, `/bulk` | `business-passengers` |
| `/checkout` | igual que el checkout retail | wallet + `business-users` |

**Flujo notable — `/home` no llama a nada.** Su única variable de entorno es la URL de Initial
Sale: la home corporativa existe para mandarte a comprar al root de venta. El canal B2B no
tiene buscador propio.

**Flujo de redirección entre portales:** `business-redirection` (llamado desde `flight-box` y
`mmb-dashboard`) resuelve el ida y vuelta entre el portal corporativo y el flujo de venta,
conservando el contexto de empresa. Es lo que permite que un usuario corporativo compre en el
root retail sin perder su sesión B2B.

---

## 6. Mercado Público

**✅ Confirmado**:

| Ruta | Servicio |
|---|---|
| `(default)` · `/home` — declaración | `public-market-user-auth`, `public-market-redirection`, `business-management` (`/businesses/holding`) |
| `/management`, `/my-travels` | los mismos servicios `business-*` del corporativo |
| `/checkout` (IS estatal) | wallet completo + `public-market-bookings` + `business-users` + `MERCADO_PUBLICO_SWORN_DECLARATION_URI` |
| `/passenger-detail` (IS estatal) | `public-market-passengers`, `public-market-fundaments-ms` |

**El flujo de la declaración jurada** es propio del canal: antes de operar, el organismo firma
una declaración (`sworn declaration`), y por eso el MFE se monta como ruta default *y* dentro
de `/home`. Sin ese paso no se accede al resto.

`wallet-mercadopublico-ms` existe en el ecosistema — 🔶 el canal tiene su propio medio de pago
dentro del wallet.

---

## 7. Payment Link, CDA y perfil

| Ruta / MFE | Servicios |
|---|---|
| `/reservation/:id` — `app-retail-payment-link` | `VUE_APP_FLIGHT_BOX_API_PATH`, `business-login`, `business-users` ✅ |
| `/payment/success/:id` — `app-confirmation-payment-link` | `VUE_APP_SKY_WALLET_API_URL` → 🔶 `sky-wallet-api` ✅ |
| `(default)` — `cda-home` | **ninguna llamada HTTP propia** ✅ — el centro de ayuda es contenido estático + chatbot |
| `/profile/sky-my-profile` — `app-retail-account-profile` | `sky-login-bff`, `accounts-ms`, `clients-user-profile`, terms-and-conditions (`GET /v1/accepted-terms/{}`), `VUE_APP_LOYALTY_URL` ✅ |
| `/profile/wallet` — `app-retail-wallet` | `mfa-handler-ms`, `wallet-crud-config-il`, `travel-bank-account-management-ms`, 🔶 `wallet-refund-bl` (env `PAYOR_REFUND_BL_URL`) ✅ |

**Flujo de MFA en el wallet:** `app-retail-wallet` es el único MFE de cara al pasajero que llama
a `mfa-handler-ms` — operar la billetera exige segundo factor, comprar un pasaje no.

---

## Servicios transversales

Se tocan desde cualquier ruta del portal donde el MFE esté siempre activo:

| Servicio | Desde | Dónde aplica |
|---|---|---|
| Firebase Auth + `clients-user-profile` + travel bank | `app-sky-login` | Retail, Initial Sale, MMB, CDA, MP-IS |
| `aero-path-ways-ms` | `flight-box`, varios | Retail y todo flujo con rutas/aeropuertos |
| `brand-products-ms` | seats, ancillaries, dashboard, is-flight-selector | todo el flujo de venta y MMB |
| ButterCMS | `util-butter-cms`, `is-flight-selector` | landings y contenido |
| Unleash (feature flags) | `flight-box`, `app-business-login`, declaración | conmutación de features |
| Chatbot SDK | `util-chatbot-sdk` | Retail, MMB, CDA, Chat |

---

## ❌ Faltante — lo que no se puede resolver leyendo estos repos

1. **El mapeo `segmento APIM → microservicio` real.** Vive en la configuración de Azure APIM.
   Los `configuration-*-k8s` no contienen los frontends ni las rutas de APIM.
2. **Qué build de MFE corre en cada ambiente** para Mercado Público (ver la nota de importmap
   en [mercado-publico.md](mercado-publico.md)).
3. **Las llamadas que hacen los BL/BFF hacia adentro.** Lo de arriba es solo el primer salto
   desde el navegador. Para el recorrido completo (ej. `seats-availability-bl` →
   `seats-availability-ms` → Sabre DC) hay que seguir por los `ARCHITECTURE.md` de cada servicio
   o el grafo local (`consultar.sh impacto|deps <repo>`).
4. **MFEs sin checkout local** (`app-accounts`, `app-retail-sidebar`, `sky-form-passengers`,
   `kiosk-success`, `sky-wallet-mfe` y la mayoría de las landings): no se pudo inspeccionar
   su código.
