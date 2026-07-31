# utils-marking-google-analytics
> Version: 1.13.0 | Ultima actualizacion: 06-05-2026

Libreria compartida de analytics que transforma contexto de venta, pago, ancillaries, check-in, MMB, login y corporate en eventos `dataLayer` para Google Analytics/GA4. Tambien inicializa tracking anonimo contra `identity-tracking` y puede leer `registry-manager` para construir eventos con informacion completa del registro.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: MFEs que importan `@skyairline/utils-marking-google-analytics`, especialmente checkout/pagos, initial-sale, ancillaries, login/register, check-in, MMB y corporate.
- **Llamo a**: `registry-manager` (HTTP `GET /registry-manager/v1/registry/:id`), `identity-tracking-bl`/tracking API (HTTP `POST /services/v1/tracking/identify`).
- **Downstream de mi**: `window.dataLayer` consumido por GTM/GA4; Insider SDK cuando se inicializa identidad Insider.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Runtime | Browser module |
| MFE contract | single-spa/SystemJS package |
| HTTP | Axios 1.7.9 + browser `fetch` |
| Date handling | dayjs |
| Crypto | crypto-js |
| Package name | `@skyairline/utils-marking-google-analytics` |

---

## Configuracion y endpoints

No tiene YAML propio; usa `.env.*`.

| Servicio real | Config/env | QA observado | Uso |
|---------------|------------|-------------|-----|
| `registry-manager` | `APP_API_SKYAIRLINE_BASE_URI`, `APP_SKYAIRLINE_SUSCRIPTION_KEY` | `https://dev-api.skyairline.com/registry-manager/v1/registry/:id` | Obtener registro para `begin_checkout`, business frequent passengers y purchase. |
| `identity-tracking` | `APP_API_SKYAIRLINE_BASE_URI`, `APP_IDENTIFY_SUSCRIPTION_KEY` | `https://dev-api.skyairline.com/services/v1/tracking/identify` | Crear/relacionar anonymous id, email e Insider id. |

---

## Contrato exportado

| Familia | Exports principales | Que publica |
|---------|---------------------|-------------|
| Base | `createMainPushEventDataLayer` | Push directo de objeto/array a `window.dataLayer`. |
| VPV/search/register/login | `createVpvEvent`, `CreateSearchEvent`, `createVpvRegisterEvent`, `createLoginOpenEvent`, `createRegisterOpenEvent`, `createRegisterSuccessEvent` | Page views y acciones de busqueda/login/registro. |
| Venta/carrito | `createAddToCartEvent`, `createAddToCartSellEvent`, `createBeginCheckOutEvent`, `createPurchaseEvent`, `createFaresCacheEvent` | Ecommerce GA4 con tickets, seats, bags, carry-on, ancillaries y fares. |
| Pago | `createVpvPaymentEvent`, `createAddPaymentInfoEvent`, `createSelectPaymentMethodEvent`, `createConfirmedPaymentMethodEvent` | Eventos de checkout de pago usados por `app-retail-payment-process`. |
| Ancillaries | `createAncEvent`, `createSelecteItemInBundleSelection`, `createSelecteItemInCardFlightSelection` | Interacciones y seleccion de bundles/itinerarios/ancillaries. |
| Corporate | `CreateBusinessEventDataLayer`, `CreateBusinessInteractEventDataLayer`, `CreateBusinessPaymentInteractEventDataLayer`, `CreateBusinessFrequentPassengersInteractEventDataLayer` | VPV e interacciones de portal empresas. |
| Check-in/MMB | `CreateCheckInVPVEventDataLayer`, `CreateCheckInInteractionEventDataLayer`, `CreateMMBEVPVEventDataLayer`, `CreateMMBEInteractionDataLayer` | Eventos especificos de check-in y MMB. |
| Identidad | `initAnonymousIdentity`, `getAnonymousId`, `sendIdentifyEvent`, `initInsiderIdentity` | Relaciona cookie anonima con identity-tracking e Insider. |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MFE as MFE consumidor
    participant GA as utils-marking-google-analytics
    participant LS as localStorage/cookies
    participant Reg as registry-manager
    participant DL as window.dataLayer
    participant Id as identity-tracking

    MFE->>GA: createBeginCheckOutEvent(registryId)
    GA->>LS: lee initialSaleEventContext, seats, services, Origin
    GA->>Reg: GET /registry-manager/v1/registry/:id
    GA->>DL: push begin_checkout
    MFE->>GA: createAddPaymentInfoEvent / createPurchaseEvent
    GA->>LS: reconstruye trip, pax, seats, bags, ancillaries
    GA->>DL: push evento GA4
    MFE->>GA: initAnonymousIdentity/sendIdentifyEvent
    GA->>Id: POST /services/v1/tracking/identify
```

---

## Fuentes de datos que combina

- `initialSaleEventContext`: `env`, `isApp`, `isCorpo`.
- `iSSeatsRequest`: itinerarios, segmentos, pasajeros, currency y contexto de venta.
- `isSelectedSeats` e `isSelectedServices`: conteo de asientos, equipaje, carry-on, mascotas y otros ancillaries.
- `Origin`, `Return`, `searchFlightValues`, `utilCart`: fechas, rutas, pasajeros, bundle, subtotales e impuestos.
- `registry-manager`: `itineraryParts`, `paymentDetails`, `referenceCodes` y servicios adicionales cuando el evento necesita estado server-side.
- Cookies: `_ga`, `_ga_*`, `sky_anon_id` y validacion de sesion.

---

## Notas especiales y riesgos

| Riesgo | Evidencia | Impacto |
|--------|----------|---------|
| Parseos de localStorage sin fallback consistente | Varios handlers usan `JSON.parse(localStorage.getItem(...) ?? "")`. | Si falta una key, algunos eventos pueden romper antes de hacer push. |
| Secretos/keys en `.env.*` versionados | APIM keys, registry auth/x-api-key y subscription keys estan en env de QA/production. | Exposicion en bundle o repositorio de credenciales operativas. |
| Registro hardcodea headers CL | `registry.ts` usa `homeMarket: "CL"` y `pointOfSale: "CL"`. | Eventos de otros homemarkets pueden consultar registry con headers incorrectos. |
| `createPurchaseEvent` lanza si no obtiene orderId | Si no llega parametro ni matchea `/reservation/:id`, hace `throw`. | Puede interrumpir confirmacion analytics en rutas nuevas. |
| Identity tracking falla silenciosamente | `initAnonymousIdentity`/`sendIdentifyEvent` loguean warning/error y no propagan. | El usuario no se bloquea, pero analytics de identidad puede perderse sin alerta funcional. |
