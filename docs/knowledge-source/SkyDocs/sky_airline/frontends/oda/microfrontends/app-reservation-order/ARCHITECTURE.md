# app-reservation-order
> Version: 2.13.0 | Last updated: 20-10-2026

Muestra el resultado de una compra y acompaña la espera hasta presentar la reserva, las instrucciones de pago pendiente o un error. También permite personalizar el banner por destino y descargar el comprobante cuando la compra y la configuración lo permiten.

---

## Document traceability

- **Generated with**: `sky-document-repository-architecture`
- **Skill version**: `2.2.0`
- **LLM**: `unknown-session-model`
- **Verificación de fuentes**: 20-10-2026; refs remotos leídos sin modificar código de aplicación.

| Fuente | Ref | SHA consultado |
|---|---|---|
| `app-reservation-order` | `main` | [`07afca7d28e3e9285ad8cef8ae08f69a579ff920`](https://gitlab.com/sky_airline/frontends/oda/microfrontends/app-reservation-order/-/tree/07afca7d28e3e9285ad8cef8ae08f69a579ff920) |
| `initial-sale` | `main` | [`f8932fa99035d4f407ea63fcd3eda0c095c71af9`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/initial-sale/-/tree/f8932fa99035d4f407ea63fcd3eda0c095c71af9) |
| `root-public-market` | `main` | [`26ce334e76dd4785cb62c4f6f0d46da0ff7f04c4`](https://gitlab.com/sky_airline/frontends/corporativo/microfrontends/mercado-publico/root-public-market/-/tree/26ce334e76dd4785cb62c4f6f0d46da0ff7f04c4) |
| `initial-sale-registry-management` | `main` | [`796547a3ccc4dca683371debae134388312a5337`](https://gitlab.com/sky_airline/integraciones/microservicio/orden/initial-sale-registry-management/-/tree/796547a3ccc4dca683371debae134388312a5337) |
| `configuration-qa-k8s` | `master` | [`f20c2b1d1b42c2e02fe1be6a767864cc79766da7`](https://gitlab.com/sky_airline/integraciones/configuracion/configuration-qa-k8s/-/tree/f20c2b1d1b42c2e02fe1be6a767864cc79766da7) |

---

## Evidence basis

- **Direct source**: `src/store/bookingStore.js:initBookingProcess/handleRetryRegistry`, `src/services/registry.js:getRegistry` — polling y decisiones de estado.
- **Direct source**: `src/components/page/BookingController.vue`, `src/services/destinationBanner.js`, `src/utils/destinationBannerFeatureFlag.js` — evaluación del flag y selección de destino/CMS.
- **Direct source**: `src/services/purchaseReceipt.js`, `ReservationPage.vue:handleDownloadReceipt` — contrato de descarga y consumo de base64.
- **Cross-repo evidence**: layouts de `initial-sale` y `root-public-market`; `initial-sale-registry-management/src/microservice/user-interface/controllers/registry.controller.ts:getRegistry` — montaje y receptor de registry.
- **QA runtime/config**: no hay YAML dedicado en el árbol QA consultado; los nombres `VUE_APP_*` vienen de los consumidores. Valores de build, flags, CMS, APIM y resultado funcional desplegado permanecen sin verificar.

---

## Position in the system

- **Called by**: `initial-sale` y `root-public-market` mediante single-spa, import `@skyairline/purchase-confirmation-mfe`.
- **I call**: registry, productos de marca y comprobante vía APIM; ButterCMS mediante el util compartido.
- **Downstream from me**: navegación del navegador, descarga local, analytics y encuesta; usa shared stores de pago y negocio. No declara RabbitMQ ni persistencia MongoDB.

---

## Stack

- Runtime: Vue 3.2 + single-spa-vue 2.1
- State: Pinia
- HTTP client: `@vueuse/core` `useFetch`
- UI/shared libs: `@skyairline/designsystem`, Ant Design Vue icons, `dayjs`, `vue-i18n`
- Build: Vue CLI 5, SystemJS output (`libraryTarget: system`)
- Package name: `@skyairline/purchase-confirmation-mfe`
- GitLab repo path: `sky_airline/frontends/oda/microfrontends/app-reservation-order`

---

## External dependencies (HTTP)

| Service | Config key URL | Endpoint | When called |
|---|---|---|---|
| Registry vía APIM | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_API_SKYAIRLINE_REGISTRY` | `GET <base+registry>/:id`; receptor confirmado `GET /v1/registry/:id` | Consulta del resultado de compra. La reescritura APIM efectiva no se verificó en runtime. |
| Productos de marca vía APIM | `VUE_APP_API_MANAGEMENT_BASE_URI` | `POST /v1/products/brand` | Resumen de la tarifa; llamada confirmada en `src/services/brandProducts.js`, receptor no revalidado. |
| Comprobante vía APIM | `VUE_APP_API_MANAGEMENT_BASE_URI` | `GET /document-recepits/v1/document/pdf?pnr=<pnr>&lastName=<apellido>` | `getPurchaseReceiptPdf` espera `{ urlPdf: <base64> }`. La grafía `document-recepits` es la del cliente; el backend y la reescritura APIM no se confirmaron. |
| ButterCMS | `@sky/util-butter-cms` | `getPageGlobal("transitions")`, `getPageGlobal("seccion-servicios-non-core")`, `getCollectionGlobal({name:"banner_destination", ...})` | Textos, servicios non-core y banner por destino. |

---

## Feature Flags

| Flag | System | Effect when ON |
|---|---|---|
| `banner_destination_confirmation` | `featureFlagsService` de `@skyairline/util-sale-core` | Consulta `banner_destination` en ButterCMS y habilita el banner para confirmación/pendiente. Error o flag inactivo deshabilitan esa personalización. |

ButterCMS aporta `destination_name` e `image`; la coincidencia usa el destino final de la ida, no el último tramo de todo el viaje. La imagen se valida antes de mostrarla; el tiempo de espera está definido en `DestinationConfirmationBanner.vue:canLoadImage`.

---

## Environment variables

```text
VUE_APP_API_SKYAIRLINE_BASE_URI          # base APIM de registry
VUE_APP_API_SKYAIRLINE_REGISTRY          # segmento de ruta de registry
VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY  # nombre de credencial APIM; valor externo al documento
VUE_APP_API_MANAGEMENT_BASE_URI         # base APIM de marcas y comprobante
VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY # nombre de credencial para marcas
VUE_APP_HOME_URL                        # navegación tras error/pago pendiente
VUE_APP_IS_LOCAL                        # modo de build local
```

Las claves se resuelven en el build y los servicios compartidos; sus valores pueden variar por ambiente. No se fijan URLs o credenciales como contrato vigente.

---

## Main structure

```text
src/
├── main.js                              # bootstrap single-spa, Pinia e i18n
├── store/bookingStore.js                 # consulta y decisión de vista
├── services/registry.js                  # lectura del registro
├── services/destinationBanner.js         # banner_destination de ButterCMS
├── services/purchaseReceipt.js           # solicitud y descarga de PDF
├── components/page/BookingController.vue # entrada y coordinación
├── components/page/ReservationPage.vue   # confirmación y comprobante
├── components/page/PendingPage.vue       # instrucciones y banner pendiente
└── components/organisms/DestinationConfirmationBanner.vue
```

---

## Main flow

1. El root monta `@skyairline/purchase-confirmation-mfe`; `BookingController` obtiene el último segmento de URL como `registryId` y reinicia el store.
2. Ejecuta en paralelo consulta del feature flag, diccionario de transición y consulta/reintentos de registry.
3. El store decide entre confirmación, instrucciones de pago pendiente, redirección y error a partir del registro y el shared payment store.
4. Si el flag de banner está activo, consulta ButterCMS usando el último destino de los segmentos de **ida** (`itineraryParts[0]`) y locale; `br` se normaliza a `pt`.
5. Las vistas de confirmación y pendiente reciben la configuración del banner. Un error de CMS o una imagen ausente no bloquea el flujo de reserva.
6. La confirmación muestra itinerario, pasajeros, extras, encuesta y analytics. El botón de comprobante solicita el PDF solo con PNR/apellido y configuración disponible.

```mermaid
sequenceDiagram
    participant ROOT as Root config
    participant UI as app-reservation-order
    participant REG as Registry
    participant CMS as ButterCMS
    participant API as APIM document-recepits
    ROOT->>UI: Montar booking con registryId
    UI->>REG: GET /v1/registry/:id con reintentos
    REG-->>UI: Registro y estados
    UI->>CMS: Transiciones y banner_destination si el flag está activo
    alt Reserva mostrable
        UI->>UI: Renderizar reserva, analytics y encuesta
        opt Descargar comprobante
            UI->>API: GET /v1/document/pdf?pnr&lastName
            API-->>UI: urlPdf con PDF base64
            UI->>UI: Descargar PNR.pdf
        end
    else Pago pendiente
        UI->>UI: Mostrar steps o navegar al proveedor
    else Falla final
        UI->>UI: Mostrar error o redirigir
    end
```

---

## Local setup

```bash
npm install
npm run serve:local
npm run build-qa
npm run lint
```

The app is intended to run inside a single-spa root-config. For standalone local mode, use `npm run serve:standalone`.

---

## Special notes

### Tiempos y configuración

Los límites de polling son **constantes del código consultado**, no valores de config server: `bookingStore.js:initBookingProcess` fija `maxRetries = 25` y `sleep(4000)`; `handleRetryRegistry` fija `maxRetry = 5`, usa `retry <= maxRetry` y `sleep(30000)`, permitiendo hasta seis ciclos exteriores. Son límites de implementación, no un SLA; deben reconsultarse al cambiar ese código.

El flag se evalúa al montar; el CMS se consulta después de esa evaluación y del flujo de carga. Los valores efectivos del flag y CMS pueden cambiar fuera de este repositorio. Una pestaña ya abierta no prueba que se haya reevaluado una nueva configuración.

### Responsabilidades

| Capability | Code path | What it does |
|------------|-----------|--------------|
| Bootstrap as single-spa MFE | `src/main.js` | Registers Vue, i18n and Pinia; injects `isRootCorpo` when the root-config passes `rootConfigName: corporate`. |
| Poll purchase registry | `src/store/bookingStore.js` | Consulta `GET /v1/registry/:id` en ciclos acotados; ver los límites definidos en código en Special notes. |
| Show successful booking | `src/components/page/ReservationPage.vue` | Renders PNR, contact email, itinerary, passenger/services summary, interline alert, non-core services carousel and survey trigger. |
| Show pending payment | `src/components/page/PendingPage.vue` + `src/utils/pendingStepsFormatter.js` | Converts backend `steps` or payment metadata into user-facing cash / online banking instructions and optionally opens the provider redirection URL. |
| Show error fallback | `src/components/page/ErrorPage.vue` | Sends user back to the home URL or root-config route depending on public/corporate context. |
| Analytics after purchase | `src/utils/handlePurchase.js` | Sends purchase and identify events only when the analytics shared flag is still present and the registry already has reference codes. |
| Banner por destino | `src/components/page/BookingController.vue`, `src/services/destinationBanner.js`, `src/components/organisms/DestinationConfirmationBanner.vue` | Resuelve la imagen desde ButterCMS para el destino final de la ida y la muestra en confirmación o pago pendiente. |
| Descarga de comprobante | `src/services/purchaseReceipt.js`, `ReservationPage.vue:handleDownloadReceipt` | Solicita el PDF por PNR/apellido y descarga el contenido base64 como archivo local. |

### Decisiones de vista

| View | Condition | Behavior |
|---|---|---|
| `loading` | Inicio y ciclos de consulta/reintento | Muestra las transiciones de ButterCMS. |
| `reservation` | Registro `ACTIVE`, primer reference code con tipo/valor y último estado `fulfillmentStatus`; también `paymentStatus/PAID` para canales corporativos | Renderiza la reserva. El estado visual de cumplimiento puede mostrar una advertencia/fallo; mostrar esta vista no prueba emisión exitosa. |
| `pending` | `updateTimeLimitStatus/COMPLETED` para no corporativo, o `paymentStatus` | Usa steps del registro o metadata. Puede navegar a `util-payment-management-store.$paymentType.url`; retail `PAID` continúa reintentando antes del último intento. |
| `error` / redirección | Falla final o estado sin salida válida | Muestra error o usa `purchaseFailedUrl`; los errores de consulta retornan al ciclo exterior. |

`isCorporateRegistry` reconoce `corpo`, `corporate` y `stateportal`. En esos canales el polling espera fulfillment; un `updateTimeLimitStatus/COMPLETED` por sí solo no finaliza la espera.

### Contratos compartidos del navegador

| Contract | Provider | Usage |
|----------|----------|-------|
| `@skyairline/util-payment-management-store` | shared utility MFE | Reads payment type, update-payment metadata, `redirection_url`, `steps`, `url`, and `purchaseFailedUrl`; clears payment type after failure redirect. |
| `@skyairline/util-business-store` | corporate utility store | Detects corporate/stateportal user to render the loader with corpo mode. |
| `@skyairline/utils-marking-google-analytics` | analytics utility | Uses `IS_PURCHASE_EXECUTED_FLAG` from localStorage to avoid duplicate purchase events. |
| `@skyairline/util-survey` | survey utility | Creates `INITIAL_SALE_SUCCESS` survey with PNR, departure date and channel when reservation data is complete. |


### Datos esperados de registry

The UI expects the registry payload, or nested `content.registry` / `content.payment`, to include:

- `status`
- `registryStatus.lastStatusName` and `registryStatus.lastStatusValue`
- `referenceCodes[]`, especially a `PNR`
- `itineraryParts[]`, `passengers[]`, `contact.emails[]`
- `additionalServices.ancillaryOperations` and `additionalServices.seatOperations`
- `paymentDetails.paymentsDetails[0].reference`
- optional `steps` under registry, metadata, payment or content for pending payment rendering
- optional `redirection_url` / `redirectionUrl` / `url` for asynchronous payment provider continuation

### Root y límites de evidencia

`initial-sale/src/web-apps-layout.html` y `root-public-market/src/microfrontend-layout.html` montan el mismo import `@skyairline/purchase-confirmation-mfe` bajo `booking`. La URL servida/import map efectiva y los valores de `VUE_APP_*` dependen del build/root del ambiente; no se verificó el despliegue.

La consulta de registry no importa ni ejecuta `removeRegistryId`. Los eventos `button-click` y `alert-close` del banner son eventos de componentes Vue; no son publicaciones RabbitMQ ni eventos de negocio globales.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|---|---|---|---|
| Medium | Headers de registry fijan `pointOfSale` y `homeMarket` a `CL`. Su efecto en otros mercados requiere validar APIM/backend. | `src/services/registry.js:getRegistry` | Correlacionar el mercado de ruta con el contrato del receptor antes de cambiar esos headers. |
| Medium | El parseo de `initialSaleEventContext` puede fallar por contenido inválido de storage. | `src/components/molecules/TransactionLoader.vue` | Validar el fallo concreto de carga y corregir el parseo si se reproduce. |
| Low | La vista conserva `console.log(registry.value)`. | `src/components/page/ReservationPage.vue` | Revisar la política de logs del navegador. |
