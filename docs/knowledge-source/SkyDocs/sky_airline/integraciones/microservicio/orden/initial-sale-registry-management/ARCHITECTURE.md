# initial-sale-registry-management
> Version: 4.2.0 | Last updated: 20-10-2026

Conserva la compra inicial, sus pasajeros, servicios, importes y estados hasta completar o fallar la reserva. También resuelve pago pendiente y coordina la extensión de tiempo, el enlace de cobro y la notificación asociada cuando está habilitada.

---

## Document traceability

- **Generated with**: `sky-document-repository-architecture`
- **Skill version**: `2.2.0`
- **LLM**: `unknown-session-model`
- **Verificación de fuentes**: 20-10-2026; refs remotos leídos sin modificar código de aplicación.

| Fuente | Ref | SHA consultado |
|---|---|---|
| `initial-sale-registry-management` | `main` | [`796547a3ccc4dca683371debae134388312a5337`](https://gitlab.com/sky_airline/integraciones/microservicio/orden/initial-sale-registry-management/-/tree/796547a3ccc4dca683371debae134388312a5337) |
| `booking-management` | `main` | [`0f115892dbe59cf2c9e7010507013f9f30b00164`](https://gitlab.com/sky_airline/integraciones/microservicio/orden/booking-management/-/tree/0f115892dbe59cf2c9e7010507013f9f30b00164) |
| `sws-integration-update-reservation` | `main` | [`0d43eebc644b596778d4156cabde35006acb591d`](https://gitlab.com/sky_airline/integraciones/microservicio/orden/sws-integration-update-reservation/-/tree/0d43eebc644b596778d4156cabde35006acb591d) |
| `sky-ms-wallet-bo` | `main` | [`ede8dddc16df75669c13e0815c1495d61a3fa805`](https://gitlab.com/sky_airline/integraciones/microservicio/mdp/sky-ms-wallet-bo/-/tree/ede8dddc16df75669c13e0815c1495d61a3fa805) |
| `app-reservation-order` | `main` | [`07afca7d28e3e9285ad8cef8ae08f69a579ff920`](https://gitlab.com/sky_airline/frontends/oda/microfrontends/app-reservation-order/-/tree/07afca7d28e3e9285ad8cef8ae08f69a579ff920) |
| `configuration-qa-k8s` | `master` | [`f20c2b1d1b42c2e02fe1be6a767864cc79766da7`](https://gitlab.com/sky_airline/integraciones/configuracion/configuration-qa-k8s/-/tree/f20c2b1d1b42c2e02fe1be6a767864cc79766da7) |

---

## Evidence basis

- **Direct source**: `src/microservice/user-interface/controllers/registry.controller.ts` y `registry-v2.controller.ts` — superficie HTTP real.
- **Direct source**: `infraestructure/rabbitmq/constants/rabbitmq.constants.ts`, servicios de suscripción/publicación y consumers — exchange, routing, envelope, rechazo y efectos inmediatos.
- **Direct source**: `application-core/registry/payment-link-cron/interactors/payment-link-cron.interactor.ts`, `payment-pending/interactors/payment-pending.interactor.ts`, `common/helpers/time-limit.helper.ts` y `rpp-channel.helper.ts` — elegibilidad, tiempos y coherencia del enlace.
- **Direct source**: `infraestructure/persistence/schemas/registry.schema.ts`, `fare-class-extension-config.schema.ts` y gateways — colecciones y claim atómico.
- **QA runtime/config**: `configuration-qa-k8s/initial-sale-registry-management.yml`, mapeado en `src/microservice/app.module.ts` — claves de clientes, cron y flags; valores operativos sujetos a configuración.
- **Cross-repo evidence**: `booking-management` consumer de commit/publicador de fulfillment, controller SWS, ruta Wallet BO y cliente registry de `app-reservation-order` — contratos inmediatos verificados en ambos extremos donde se indica.

---

## Position in the system

- **Called by**: purchase microfrontends and backends through HTTP; `app-reservation-order/src/services/registry.js` confirma la lectura del registro; otros callers no se revalidaron.
- **Upstream from me**: Wallet publishes settled-payment and deferred-TTL events to `wallet-order-settled`; `booking-management` publishes `initialSale-fulfillment.success` or `.failed`.
- **Downstream from me**: `booking-management` consumes `booking-payment-exch/booking-payment.commit` to execute booking work.
- **I call**: seat/service availability, incentives, brands, itinerary/flight pricing services, Wallet BO, SWS update-reservation, loyalty, notifications, Aero Path Ways, Register Communication BL, and the registry publisher façade over HTTP.

---

## Stack

- Runtime: Node.js 22 + NestJS 10.4.22
- Database: MongoDB / Mongoose 8.23.1 — collections `initial-sale-registry` and `fare-class-extension-config`
- Messaging: `@golevelup/nestjs-rabbitmq` 5.7.0
- Auth: `@skyairline/lib-auth` 4.4.1 through global `AuthCloudGuard`
- Scheduling: `@nestjs/schedule` 4.1.2

---

## Use Cases

| Interactor | Trigger | Description |
|---|---|---|
| `CreateRegistryInteractor` | `POST /v1/registry/create` | Validates and stores the initial sale. It validates fare totals from the server-side credential snapshot when no promocode applies, and re-quotes through Select Flight/Total Details when promocodes apply. |
| `UpdatePassengersInteractor` | `PATCH /v1/registry/:id/update-passengers`, `PATCH /v2/registry/:id/update-passengers` | Validates passenger count and updates passengers/contact. |
| `UpdateSeatsInteractor` | `PUT /v1/registry/:id/update-seats` | Validates and persists seat operations and totals. |
| `UpdateAncillariesInteractor` | `PUT /v1/registry/:id/update-ancillaries` | Validates and persists ancillary operations and totals. |
| `GetRegistryInteractor` | `GET /v1/registry/:id` | Retorna el registro filtrado y configura la cookie de pago pendiente cuando aplica. |
| `GetRegistryForPaymentInteractor` | `GET /v1/registry/:id/payment` | Formats the registry for a payment consumer. |
| `PaymentPendingInteractor` | `GET /v1/registry/payment-pending` | Resolves the active, expired, paid, completed, or ineligible RPP state. An active response returns `paymentDeadline` and only reuses or creates a link whose embedded deadline matches it. |
| `PaymentApprovedInteractor` | RabbitMQ settled payment or `PATCH /payment-approved` | Persists payment details, marks it paid, and publishes the booking commit. |
| `BookingCompletedInteractor` | RabbitMQ fulfillment or `PATCH /booking-completed` | Persists booking result. It adds `PAYMENT_PENDING` only when the flag is enabled, the channel is RPP-eligible, and the first departure date is after creation in its declared GMT offset; for Platinum FFN adjustments it prefers positive Sabre `paymentBalanceDue` over a locally recalculated total. |
| `UpdateRegistryInteractor` / `ItineraryRequoteInteractor` | status/failure/requote routes | Updates state, failure information, or recalculated itinerary prices. |
| `UpdateTimeLimitInteractor` | RabbitMQ deferred TTL or `PATCH /update-time-limit` | Updates SABRE TTL, then registry state/time and eligible channel notification. |
| `PaymentLinkCronInteractor` | Expresión C desde `PAYMENT_LINK_CRON_FREQUENCY` | Claims eligible RPP records and performs TTL/link/notification flow. |
| `ForgotFFNInteractor` | `GET /v1/registry/forgotFFN` | Looks up an FFN and sends it by email. |

---

## HTTP API

**Base paths**: `/v1/registry`, `/v2/registry`. `AuthCloudGuard` is registered globally; `v1/:id/update-passengers` additionally uses `TurnstileGuard`.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/v1/registry/create` | AuthCloudGuard | Creates the registry from the purchase selection. |
| `GET` | `/v1/registry/forgotFFN` | AuthCloudGuard | Sends a recovered FFN to an email. |
| `GET` | `/v1/registry/payment-pending` | AuthCloudGuard | Resolves pending payment and checkout link using the `registryId` cookie. |
| `GET` | `/v1/registry/:id` | AuthCloudGuard | Retrieves a filtered registry and may set the pending-payment cookie. |
| `GET` | `/v1/registry/:id/payment` | AuthCloudGuard | Retrieves payment-ready data. |
| `PATCH` | `/v1/registry/:id/update-passengers` | AuthCloudGuard + TurnstileGuard | Updates passengers/contact with Turnstile validation. |
| `PATCH` | `/v2/registry/:id/update-passengers` | AuthCloudGuard | Updates passengers/contact without the local Turnstile guard; source states WAF/APIM owns that validation. |
| `PUT` | `/v1/registry/:id/update-seats` | AuthCloudGuard | Updates seats. |
| `PUT` | `/v1/registry/:id/update-ancillaries` | AuthCloudGuard | Updates ancillaries. |
| `PUT` | `/v1/registry/:id/itineraries-requote` | AuthCloudGuard | Persists a re-quoted itinerary and prices. |
| `PATCH` | `/v1/registry/booking-completed`, `/payment-approved` | AuthCloudGuard | HTTP compatibility entry points for booking/payment updates. |
| `PATCH` | `/v1/registry/failure`, `/status`, `/booking-status-failed`, `/update-time-limit` | AuthCloudGuard | Applies failure, status, or time-limit updates. |

---

## RabbitMQ

### Consumes

| Queue | Exchange | Routing key | Payload shape | Handler and business effect |
|---|---|---|---|---|
| `initialSale-payment-queue` | `wallet-order-settled` | `retail-is`, `corporate-is`, `stateportal-is`, `stateporta-deferred-capture-is`, `corporate-deferred-capture-is`, `publicmarket-deferred-capture-is`, `retail-deferred-capture-is`, `payment_link-is` | `{ data: { registryId, channel, paymentType, paymentDetails, ... } }` o payload directo, normalizado por `transformPayload` | `PaymentApprovedConsumer` normalizes payment details; `PaymentApprovedInteractor` persists paid status and emits booking commit. |
| `registryManager.updateTimeLimit` | `wallet-order-settled` | `retail-deferred-is`, `corporate-deferred-is`, `publicmarket-deferred-is` | `{ registryId, pnr, paymentType }` (directo o envelope `data`) | `UpdateTimeLimitInteractor` updates SABRE TTL before changing the registry. |
| `initialSale-fulfillment-queue` | `initialSale-fulfillment-exch` | `initialSale-fulfillment.*` | `{ registryId, purchase, useCase, ... }` para éxito o `{ registryId, error, ... }` para fallo | `FulfillmentConsumer` completes or fails the registry based on `purchase` or `error`. |

Las suscripciones son durables y declaran `initialSale-dlx-exch` con routing keys de fallo. Un `Nack(false)` rechaza sin requeue; la existencia operativa del DLX/bindings necesita evidencia del broker. Los límites del retry del publicador vienen de `RABBITMQ_RETRY_CONFIG.MAX_RETRIES` y `.RETRY_DELAY_MS` en `rabbitmq.constants.ts`; son constantes de código, no config del ambiente.

### Publishes

| Exchange | Routing key | Payload shape | When |
|---|---|---|---|
| `booking-payment-exch` | `booking-payment.commit` | Updated registry plus `useCase: COMMIT` | After a settled payment is stored and the registry is not already in fulfillment. |

### Real Rabbit flow

| Direction | Neighbor | Evidence | Confidence |
|---|---|---|---|
| Wallet → registry | `wallet-order-settled` payment/deferred keys | Binding confirmado en `payment-approved.service.ts` y `wallet-time-limit.service.ts`; productor original no revalidado. | Medium |
| registry → booking-management | `booking-payment-exch/booking-payment.commit` | Publisher here plus `booking-management` direct `RabbitSubscribe`. | High |
| booking-management → registry | `initialSale-fulfillment-exch/initialSale-fulfillment.success\|failed` | Consumer here plus `booking-management` direct publisher. | High |

El consumidor de pagos acepta un envelope `data` o payload directo. Para `payment_link-is` con canal `CORPORATE` y sin `registryId`, retorna sin aplicar la compra al registry. Los consumers de pago/fulfillment conservan validaciones tolerantes según el caso; un mensaje aceptado o un publish exitoso no prueban el efecto de negocio final.

---

## MongoDB database

| Collection | Main fields | Relevant states |
|---|---|---|
| `initial-sale-registry` | itinerary, passengers, contact, purchase/payment details, price breakdown, PNR reference, status history, `timeToTicket`, `expirationDate`, cached payment-link response, checkout link | payment `PAID` / `PAYMENT_PENDING`; fulfillment `COMPLETED` / `FAILED`; payment-link `PENDING` / `COMPLETED` / `FAILED`; pending payment `EXPIRED` |
| `fare-class-extension-config` | `bookingClass`, `extensionHours`, `isActive` | Active configuration controls RPP extension hours. |

`claimNextPendingPaymentRegistry` atomically marks one eligible retail/app/web record as payment-link pending, excluding completed fulfillment, completed link, completed asynchronous time-limit updates, SafetyPay, and BIN-campaign records.

La antigüedad requerida para el claim es **N minutos** desde `PAYMENT_LINK_PENDING_MINUTES`; no se fija aquí un tiempo operativo. `findByBookingClass` selecciona la configuración activa de extensión por clase; `extensionHours` tiene precedencia sobre la extensión general de config server.

---

## External dependencies (HTTP)

| Service | QA configuration keys | When called |
|---|---|---|
| SWS update reservation | `clients.sws_integration_update_reservation.{uri,endpoint}` | Confirms a SABRE TTL update. |
| Wallet BO | `clients.wallet_bo.{uri,endpoint}` | Creates a payment link whose deadline must match the local payment window; amount is total or BNPL balance due. |
| Register Communication BL | `clients.register_communication_bl.{uri,endpoint,journey_name}` | Activates the Marketing Cloud journey after a successful cron link flow and flag. |
| Aero Path Ways | `clients.aero_path_ways.{uri,endpoint}` | Supplies airport labels for cron payment-link payloads. |
| Incentives Engine | `clients.services_incentives.{uri,endpoint,endpoint_promotion}` | Resolves corporate promocodes and BIN campaign promotions. |
| Brands / itinerary / select-flight / total-details / search-flight | corresponding `clients.*` keys | Builds registry products and validates/requotes fare data. |
| Seats and services availability | `clients.seats_availability.*`, `clients.services_availability.*` | Validates seat and ancillary changes. |
| Loyalty and Sky Notifications | `clients.sky_loyalty_ms.*`, `clients.sky_notifications.*` | Recovers and emails FFN. |
| Initial-sale-registry publisher façade | `clients.initial_sale_registry_publisher.*` | Sends order and channel-notification compatibility calls. |

Las claves se mapean a `CLIENTS.*` en `app.module.ts`. Las rutas/configuraciones de clientes representan destinos declarados, no prueba de disponibilidad o despliegue del receptor. Los contratos SWS y Wallet BO se verificaron en sus rutas receptoras.

---

## Feature Flags

| Flag | System | Effect when ON |
|---|---|---|
| `feature_flags.enable_payment_pending_on_booking_completed` → `FEATURE_FLAGS.ENABLE_PAYMENT_PENDING_ON_BOOKING_COMPLETED` | Config server / `FeatureFlagService` | Agrega `PAYMENT_PENDING` después de booking CREATE solo para canal RPP elegible y salida posterior a la creación según su GMT offset. |
| `feature_flags.enable_payment_link_notification_via_marketing_cloud` → `FEATURE_FLAGS.ENABLE_PAYMENT_LINK_NOTIFICATION_VIA_MARKETING_CLOUD` | Config server / `FeatureFlagService` | Solicita el link a Wallet BO con `bu=marketing` y dispara el journey configurado tras éxito del enlace. |

El servicio compara cada flag con `true`. Su valor efectivo depende del config server cargado; el YAML versionado no demuestra la configuración de un pod existente.

---

## Cron Jobs

| Job | Schedule | Description |
|---|---|---|
| `set-payment-link-status-cron` (`PaymentLinkCronInteractor`) | Expresión cron **C** desde `payment_cron_job_configuration.frequency_cron_job` → `PAYMENT_LINK_CRON_FREQUENCY` | Selecciona registros con antigüedad **N minutos** configurable, reclama y procesa secuencialmente cada registro, confirma TTL en SWS, persiste expiración, crea/reutiliza enlace y opcionalmente activa journey. |

### Procedencia y precedencia de tiempos

| Parámetro | Fuente externa | Consumidor / precedencia |
|---|---|---|
| Frecuencia **C** | `configuration-qa-k8s/initial-sale-registry-management.yml:payment_cron_job_configuration.frequency_cron_job` | `app.module.ts` → `PAYMENT_LINK_CRON_FREQUENCY` → `onModuleInit`; si falta, usa `DEFAULT_CRON_FREQUENCY`. |
| Antigüedad **N minutos** | `payment_cron_job_configuration.pending_minutes` | `PAYMENT_LINK_PENDING_MINUTES` → `claimNextPendingPaymentRegistry`; si falta, usa `DEFAULT_PENDING_MINUTES`. El umbral de elegibilidad no es el SLA completo. |
| Extensión **H horas** | Documento activo `fare-class-extension-config.extensionHours` por `bookingClass` | `resolveExtensionHours`; precede a la configuración general. |
| Extensión general **H** | `payment_cron_job_configuration.default_extension_time` | `PAYMENT_LINK_EXTENSION_HOURS`; si no hay clase/config aplicable, usa este valor y después `DEFAULT_EXTENSION_HOURS`. |
| Ventana de pago | `common/helpers/time-limit.helper.ts:PAYMENT_WINDOW_MARGIN_MINUTES` | Constante de negocio en código: deadline = expiración de reserva menos 30 minutos, truncado a segundos. **No proviene del cron ni de config server.** |
| Zona de formato SABRE | `time-limit.helper.ts:SABRE_TIME_ZONE` | Constante `America/Chicago`; formatea el instante para SABRE preservando la expiración UTC. |

Los valores de cron, antigüedad y extensión pueden cambiar por ambiente/configuración. Consultar sus fuentes para el valor vigente; este documento describe su origen y no fija una frecuencia o duración operativa. El cron se registra en `onModuleInit`; no se observó un mecanismo de reprogramación dinámica de un proceso ya iniciado.

---

## Main flow

```mermaid
sequenceDiagram
    participant W as Wallet
    participant R as initial-sale-registry-management
    participant M as MongoDB
    participant B as booking-management
    participant S as SWS update-reservation
    participant WB as Wallet BO
    participant MC as Register Communication BL
    alt Pago confirmado
        W->>R: wallet-order-settled / settled-payment key
        R->>M: Persistir pago y estado PAID
        R->>B: booking-payment.commit
        B->>R: initialSale-fulfillment.success o .failed
        R->>M: Persistir cumplimiento o fallo
    else Booking CREATE elegible para RPP con flag activo
        B->>R: Resultado de booking CREATE
        R->>M: BOOKING COMPLETED y PAYMENT_PENDING
        Note over R: Cron C y antigüedad N desde config
        R->>M: Reclamar registro elegible
        R->>S: Actualizar TTL SABRE
        S-->>R: Éxito requerido
        R->>M: Persistir timeToTicket y expirationDate
        R->>WB: Crear o reutilizar link con paymentDeadline coincidente
        WB-->>R: Enlace exitoso
        opt Flag de Marketing Cloud activo
            R-->>MC: Activar journey asíncrono
        end
        R->>M: PAYMENT_LINK COMPLETED
    end
```

El éxito de SWS precede a persistir la nueva expiración y crear/reutilizar el enlace. `getPaymentDeadline` calcula la ventana de pago usando la constante de negocio documentada en Cron Jobs. Cron y pago pendiente comprueban la coincidencia de ese deadline; el envío del journey es asíncrono y su entrega no tiene confirmación persistida en esta secuencia.

---

## Local setup

```bash
npm install
npm run start:dev
npm test
npx tsc --noEmit
```

Runtime configuration: `configuration-qa-k8s/initial-sale-registry-management.yml`.

---

## Special notes

- Los exchanges y routing keys de las suscripciones/publicaciones documentadas se toman de `rabbitmq.constants.ts`; las claves homónimas del YAML no sustituyen esas constantes del código.
- Mantiene Clean Architecture: `user-interface` → `application-core` ← `infraestructure`; los interactors dependen de contratos de gateways/clientes.
- RPP elegible: `web`, `app`, `retail`, definido por `common/helpers/rpp-channel.helper.ts`. Corporativo/Stateportal siguen otros caminos.
- La frontera anterior a crear/reutilizar el enlace es el éxito de `SwsIntegrationUpdateReservationClient.updateTimeLimit`: si falla, el cron no persiste esa nueva expiración ni solicita el enlace ni activa el journey.
- El link se puede reutilizar únicamente si su último segmento `/reservation/<epoch-seconds>` coincide con `paymentDeadline`; cron y `PaymentPendingInteractor` aplican la misma comparación.
- `GET /v1/registry/:id` y `GET /v1/registry/payment-pending` participan en la cookie `registryId`; `app.module.ts` aplica middleware CORS/cookies a esas rutas.
- La notificación de Marketing Cloud se dispara de forma asíncrona. `PAYMENT_LINK/COMPLETED` no demuestra entrega del mensaje al pasajero; no se encontró un callback de confirmación persistido en esta secuencia.
- El receptor de Wallet BO se verificó en `sky-ms-wallet-bo/routes/ticket/index.ts` y su controlador; SWS en `sws-integration-update-reservation/src/microservice/user-interface/controllers/reservation-time-limit.controller.ts`. El publicador original de Wallet y el servicio receptor de journey no se revalidaron en esta actualización.
- **Inferencia / faltante**: topología viva del broker, mapeos APIM, imágenes/config de pods, ejecución de cron y comportamiento QA/Stage requieren evidencia runtime independiente. Los SHAs describen código remoto, no un despliegue.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|---|---|---|---|
| High | Wallet BO returns a mock successful payment link when URL/endpoint configuration is absent. | `wallet-bo.client.ts:WalletBoClient.createPaymentLink` | Fail closed outside an explicit local/test mode. |
| Medium | `PaymentLinkFulfillmentInteractor` exists but is not registered in `ApplicationCoreModule`; no active trigger was found. | `payment-link-fulfillment/interactors/...` and `application-core.module.ts` | Register it with a proven trigger or remove the unreachable path. |
| Medium | Payment/fulfillment consumers log validation failures and can proceed for non-strict cases. | `payment-approved.consumer.ts`, `fulfillment.consumer.ts` | Define and enforce a versioned payload contract before side effects. |
