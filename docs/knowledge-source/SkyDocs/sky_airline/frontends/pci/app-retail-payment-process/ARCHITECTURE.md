# app-retail-payment-process
> Version: 1.43.0 | Ultima actualizacion: 06-05-2026

Microfrontend de checkout que muestra medios de pago, inicializa la orden de pago y ejecuta el pago o reserva segun el canal. Cubre retail, app, kiosko, Payment Link y corporate; combina Wallet, SkyCash, TravelBank, giftcards, loyalty, BNPL, Kount y gateways externos como Mercado Pago, Niubiz, Deuna, Paypal, Rede, Safetypay, Cielo, Travelpay, Webpay y Cleo.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: root-config retail/corporate/payment-link por single-spa; `@skyairline/util-payment-management-store` entrega `payment_id`, `registry_id`, `stage`, `channel`, URLs de redireccion y flags de render.
- **Llamo a**: `sky-ms-wallet`/Wallet API (metodos, pago, captura, tokenizacion, estado), `wallet-skycash-ms` (cuenta SkyCash), `travel-bank` (cuenta TravelBank), `business-users` (sucursales), `business-bookings` (reserva BNPL corporate), `business-credit-line` (codigo MFA corporativo), `wallet-credit-line-bl` via API wallet, `registry-manager` (estado de registro).
- **Downstream de mi**: gateways de pago externos invocados desde Wallet o SDK/browser: Deuna SDK, Mercado Pago, Paypal, Niubiz, Cielo/Rede/Safetypay/Webpay/Travelpay/Cleo segun slug del medio de pago.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Framework | Vue 3.2 + Composition API |
| MFE | `single-spa-vue` 2.1 |
| Estado | Pinia 2.1 + stores compartidos Sky |
| HTTP | Axios 1.6 + `fetch` para algunos flujos Paypal/Deuna |
| UI | Ant Design Vue 4 + `@skyairline/designsystem` |
| Fraude | Kount Web Client SDK |
| Package name | `@skyairline/app-retail-payment-process` |

---

## Configuracion y endpoints

No tiene YAML propio en `configuration-qa-k8s`; sus endpoints salen de `.env.*`.

| Servicio real | Config/env | QA observado | Uso |
|---------------|------------|-------------|-----|
| Wallet API / `sky-ms-wallet` | `VUE_APP_API_GATEWAY_ADDRESS` | `https://dev-api.skyairline.com/wallet` | Inicializar metodos, pagar, capturar, tokenizar Niubiz/Paypal/Deuna, validar RUC, consultar estado. |
| `wallet-skycash-ms` | `VUE_APP_SKY_CASH_API_URL` | `https://wallet-skycash-ms-qa.skyairline.com` | Consultar cuenta SkyCash del usuario logueado. |
| TravelBank API | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_TRAVEL_BANK_ACCOUNT_URI` | `https://dev-api.skyairline.com/account` | Consultar saldo TravelBank. |
| `business-users` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_BUSINESS_USERS_URI` | `https://dev-api.skyairline.com/business/users` | Obtener sucursal/matriz corporate para facturacion. |
| `business-bookings` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_BUSINESS_BOOKINGS_URI` | `https://dev-api.skyairline.com/business-bookings` | Registrar reserva BNPL corporate en `/bookings/bnpl`. |
| `business-credit-line` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_BUSINESS_SECURITY_CODE` | `https://dev-api.skyairline.com/business/credit-line` | Enviar codigo de seguridad corporate en `/security/code`. |
| `wallet-credit-line-bl` | `VUE_APP_API_WALLET` + `VUE_APP_API_WALLET_ENDPOINT_CREDIT_LINE` | `https://dev-api.skyairline.com/wallet/v2/wallet/credit-line` | Consultar cupo de linea de credito. |
| `registry-manager` | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_API_SKYAIRLINE_REGISTRY` | `https://dev-api.skyairline.com/registry-manager/v1/registry` | Consultar registro, polling de estado y actualizar status. |

---

## Flujo principal

1. El root-config monta el MFE con props `isMMB`, `isCorpo` y `rootConfigName`; `main.ts` crea Pinia/i18n y provee esos flags.
2. `AppRetailPaymentProcess.vue` lee `@skyairline/util-payment-management-store`, `@skyairline/util-business-store`, query params y localStorage para resolver `registry_id`, `payment_id`, stage, channel, homemarket y token.
3. Antes de mostrar medios, valida el registro IS con polling contra `registry-manager` hasta `COMPLETED`, `PAYMENT_PENDING` o `FAILED`; si hay recotizacion emite `reQuoteCartChange` para el carrito.
4. Selecciona public key por canal/homemarket: retail, app, kiosko, Payment Link, EPL group retail/corporate o corporate directo.
5. Llama `POST /v2/wallet/payment-methods` en Wallet API con order/stage/token/channel/public_key/payment_id; la respuesta define metodos disponibles, cuentas, terminos, tarjetas tokenizadas, flags RUC/tributary y saldos.
6. El usuario combina loyalty, SkyCash, TravelBank, giftcards/vouchers o un gateway externo; el store arma payload con `payment_id`, `payment_method_id`, montos parciales, `sessionId` Kount, datos tributarios y datos corporate.
7. `checkout()` llama `POST /v2/wallet/payment`; segun el slug puede capturar (`/capture`), tokenizar Niubiz/Paypal/Deuna, redirigir a un gateway o confirmar en el mismo front.
8. En corporate privado puede elegir `Pagar ahora` o `Reservar ahora`; la reserva usa Wallet BNPL y luego registra la booking en `business-bookings`.

```mermaid
sequenceDiagram
    participant Root as root-config
    participant MFE as app-retail-payment-process
    participant Store as util-payment-management-store
    participant Reg as registry-manager
    participant Wallet as Wallet API / sky-ms-wallet
    participant Corp as business-* services
    participant Gateway as external gateway/SDK

    Root->>MFE: mount props + shared store
    MFE->>Store: read payment context
    MFE->>Reg: GET registry/payment until valid status
    MFE->>Wallet: POST /v2/wallet/payment-methods
    Wallet-->>MFE: methods, accounts, cards, terms
    MFE->>Corp: optional branches/credit-line/security-code
    MFE->>Wallet: POST /v2/wallet/payment
    Wallet-->>MFE: gateway/capture/redirection data
    MFE->>Gateway: SDK submit or redirect/capture
```

---

## Estado y eventos de browser

- Pinia `payment-process` concentra payment methods, cuentas, montos parciales, loyalty, tokenizacion, corporate data, timers y errores.
- Depende de `localStorage` para overrides `skyHomemarket`, `skyChannel`, `skyOrderId`, `skyStage`, `hmPublicKey`, contexto GA `Origin`/`Return`, seats/services y Payment Link amounts.
- Usa `sessionStorage` para `registryId`, `previousRegistryId` y timer del checkout.
- Emite `paymentProcessAmounts`, `changeAmounts` y `reQuoteCartChange` para sincronizar carrito/Payment Link.
- Integra analytics con `@skyairline/utils-marking-google-analytics` para VPV, add payment, select/confirmed payment y eventos corporate.

---

## Notas especiales y riesgos

| Riesgo | Evidencia | Impacto |
|--------|----------|---------|
| Secretos/client keys en `.env.*` versionados | OCP subscription keys, X-API-Key, public keys por canal y claves registry/Deuna estan en archivos env. | Aunque algunas sean public keys, hay llaves APIM y x-api-key expuestas al bundle. |
| `catch` puede romper si `errorContent` no es string | `checkout()` usa `errorContent.includes(...)` sin validar existencia. | Un error distinto de Wallet puede provocar error secundario y no mostrar modal correcto. |
| Public key override por localStorage | `setPublicKeyByHomemarket` prioriza `localStorage.hmPublicKey`. | Permite cambiar la application key efectiva desde el browser. |
| Polling largo de registry | `validateBookingStatus` hace hasta 51 intentos de 5s. | En fallas de registry el usuario puede quedar esperando varios minutos. |
| README generico | El README es plantilla GitLab y no describe operacion real. | La fuente confiable para onboarding es este documento y el codigo. |
