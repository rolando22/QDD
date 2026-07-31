# initial-sale-registry-management
> Versión: 2.10.0 | Última actualización: 23-04-2026

Microservicio central del flujo de venta inicial. Crea y mantiene el registro de cada intento de compra: guarda la selección de vuelo, los datos de pasajeros, asientos y ancillaries mientras el usuario avanza en el checkout. Cuando el pago es aprobado, coordina con booking-management para confirmar la reserva en Sabre y cierra el ciclo actualizando el estado final.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: microfrontends del flujo de compra (HTTP), `booking-management` (RabbitMQ `initialSale-fulfillment.success` / `initialSale-fulfillment.failed`)
- **Llamo a**: `seats-availability`, `services-availability`, `incentives-engine`, `total-detail`, `select-flight`, `itinerary-part-detail`, `loyalty`, `wallet-bo`, `notification-ms` (HTTP)
- **Downstream de mí**: `booking-management` (vía RabbitMQ `booking-payment-exch` / `booking-payment.commit`)
- **Upstream mío**: `wallet` / `sky-ms-wallet` (publica pago aprobado → exchange `initialSale-payment-exch`, routing key `initialSale-payment.status`)

---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB 8.9.5 — `shopping-cart-ms-bd-qa`
- Mensajería: @golevelup/nestjs-rabbitmq 3.7.0 (exchanges declarados desde código)
- Auth: @skyairline/lib-auth 3.1.1
- Libs: @skyairline/lib-microservice-core 2.5.0, @skyairline/order-domain-lib

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateRegistryInteractor` | POST /v1/registry/create | Crea el registro inicial con UUID, guarda datos de vuelo, inicia estado BOOKING |
| `UpdatePassengersInteractor` | PATCH /v1/registry/:id/update-passengers | Actualiza la lista de pasajeros del registro |
| `UpdateSeatsInteractor` | PUT /v1/registry/:id/update-seats | Guarda la selección de asientos; valida hash |
| `UpdateAncillariesInteractor` | PUT /v1/registry/:id/update-ancillaries | Guarda ancillaries seleccionados; valida hash |
| `GetRegistryInteractor` | GET /v1/registry/:id | Retorna el registro completo por ID |
| `GetRegistryForPaymentInteractor` | GET /v1/registry/:id/payment | Retorna datos formateados para el procesador de pago |
| `ForgotFFNInteractor` | GET /v1/registry/forgotFFN | Envía email con FFN olvidado vía notification-ms |
| `PaymentApprovedInteractor` | RabbitMQ `initialSale-payment.status` | Actualiza el registro con los detalles de pago y publica a booking-management |
| `BookingCompletedInteractor` | RabbitMQ `initialSale-fulfillment.success` | Actualiza el registro con PNR y datos de Sabre, cambia estado a FULFILLED |
| `UpdateRegistryInteractor` | PATCH /v1/registry/booking-status-failed · /status · /payment-approved · /failure | Actualiza estado del registro en múltiples escenarios |
| `ItineraryRequoteInteractor` | PUT /v1/registry/:id/itineraries-requote | Actualiza precios del itinerario tras re-cotización |
| `UpdateTimeLimitInteractor` | PATCH /v1/registry/update-time-limit | Actualiza el time limit de ticketing |
| `PaymentLinkCronInteractor` | Cron `*/20 * * * *` | Extiende automáticamente el tiempo de pago para registros pendientes |

---

## HTTP API

**Base path**: `/v1/registry`
**Auth**: `AuthCloudGuard` en todos los endpoints.

| Método | Endpoint | Headers extra | Descripción |
|--------|----------|--------------|-------------|
| `POST` | `/create` | `home-market`, `point-of-sale`, `token`, `channel`, `hash-fare` | Crear nuevo registro |
| `PATCH` | `/:id/update-passengers` | `token`, `channel` | Actualizar pasajeros |
| `GET` | `/forgotFFN` | `accept-language` | Enviar FFN olvidado por email |
| `GET` | `/:id` | `home-market` | Obtener registro por ID |
| `PUT` | `/:id/update-seats` | `hash-seat` | Actualizar asientos |
| `PUT` | `/:id/update-ancillaries` | `hash-services`, `hash-ancillaries` | Actualizar ancillaries |
| `PATCH` | `/booking-completed` | — | Recibir booking completado (desde publisher ms) |
| `PATCH` | `/payment-approved` | — | Actualizar pago aprobado (desde publisher ms) |
| `GET` | `/:id/payment` | `home-market` | Datos para procesamiento de pago |
| `PATCH` | `/failure` | — | Marcar registro como fallido |
| `PATCH` | `/status` | — | Actualizar estado del registro |
| `PATCH` | `/booking-status-failed` | — | Estado de registro fallido |
| `PATCH` | `/update-time-limit` | — | Actualizar límite de tiempo |
| `PUT` | `/:id/itineraries-requote` | — | Actualizar precios tras re-cotización |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `initialSale-payment-queue` | `initialSale-payment-exch` (topic) | `initialSale-payment.status` | `{ registryId, paymentType, paymentDetails[{ id, method, fop, datePaid, amount, currency, transactionId, reference, metadata? }], tributaryInformation? }` | `PaymentApprovedConsumer` |
| `initialSale-payment-dlx-queue` | `initialSale-payment-dlx-exch` (topic) | `initialSale-payment.failed` | mismo payload | DLX — análisis manual |
| `initialSale-fulfillment-queue` | `initialSale-fulfillment-exch` (topic) | `initialSale-fulfillment.*` | `{ registryId, purchase?: { success, pnr, payments, priceBreakdown, travelPartsAdditionalDetails, timeToTicket }, error?: { code, message }, referenceCodes[], useCase }` | `FulfillmentConsumer` |
| `initialSale-fulfillment-dlx-queue` | `initialSale-fulfillment-dlx-exch` (topic) | `initialSale-fulfillment.failed` | mismo payload | DLX — análisis manual |
| `initialSale-fulfillment-error-queue` | `initialSale-fulfillment-exch` (topic) | `initialSale-fulfillment.failed` | payload de error | `FulfillmentConsumer` (rama error) |

> Los exchanges son **declarados desde código** (infrastructure-as-code) en `RabbitConfiguration` — no desde CloudAMQP.

### Publica

| Exchange | Routing Key | Payload shape | Cuándo |
|----------|-------------|---------------|--------|
| `booking-payment-exch` (topic) | `booking-payment.commit` | `{ _id, status, itineraryParts[], passengers[], contact, additionalServices?, purchaseDetails, homeMarket, channel, currency, pointOfSale, referenceCodes[], useCase: 'COMMIT' }` | Pago aprobado — dispara booking en Sabre |

**Retry**: máx 3 intentos, 1s delay (`RABBITMQ_RETRY_CONFIG`). DLX configurado en todos los consumers.

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|--------------------|
| `initial-sale-registry` | `_id (ObjectId)`, `registryId (String)`, `status`, `registryStatus[]`, `shoppingFare[]`, `itineraryParts[]`, `typeFlight`, `passengers[]`, `additionalServices`, `contact`, `homeMarket`, `channel`, `currency`, `purchaseDetails`, `paymentDetails[]`, `priceBreakdown`, `timeToTicket`, `expirationDate`, `referenceCodes[]`, `hashSeats`, `hashfare`, `createdAt`, `updatedAt` | `PENDING`, `BOOKING`, `PAYMENT_APPROVED`, `FULFILLMENT`, `COMPLETED`, `FAILED` |
| `fare-class-extension-config` | `bookingClass (String)`, `extensionHours (Number)`, `isActive (Boolean)` | — |

---

## Dependencias externas (HTTP)

| Servicio | Config key | URL en QA | Cuándo |
|----------|------------|-----------|--------|
| `seats-availability` | `CLIENTS.SEATS_AVAILABILITY.URI` | `https://seats-availability-bl-qa.skyairline.com` | Validar asientos (`/update-seats`) |
| `services-availability` | `CLIENTS.SERVICES_AVAILABILITY.URI` | `https://services-availability-bl-qa.skyairline.com` | Validar ancillaries (`/update-ancillaries`) |
| `incentives-engine` | `CLIENTS.SERVICES_INCENTIVES.URI` | `http://incentives-engine-auto-deploy.../incentives` | Calcular incentivos en `/create` |
| `total-detail` | `CLIENTS.TOTAL_DETAILS.URL` | `https://total-detail-ms-qa.skyairline.com` | Calcular totales |
| `select-flight` | `CLIENTS.SELECT_FLIGHT.URL` | `http://select-flight-ms-auto-deploy...` | Obtener datos del vuelo seleccionado |
| `itinerary-part-detail` | `CLIENTS.ITINERARY_PARTS.URL` | `http://itinerary-part-detail-bl-auto-deploy...` | Detalles de tramos |
| `loyalty` | `CLIENTS.SKY_LOYALTY_MS.URI` | `http://sky-loyalty-ms-auto-deploy.../v1/members/ffn` | Lookup/procesar puntos FFN |
| `wallet-bo` | `CLIENTS.WALLET_BO.URI` | `https://sky-ms-wallet-bo-qa.skyairline.com` | Consultar estado de billetera |
| `notification-ms` | `CLIENTS.SKY_NOTIFICATIONS.URI` | `http://notification-ms-auto-deploy.../v1/mail/sendMailHTML` | Enviar email FFN olvidado |
| `sws-integration-update-reservation` | `CLIENTS.SWS_INTEGRATION_UPDATE_RESERVATION.URI` | `http://sws-integration-update-reservation-auto-deploy...` | Actualizar time limit en Sabre |

---

## Cron Jobs

| Job | Schedule | Descripción |
|-----|----------|-------------|
| Payment link extension | `*/20 * * * *` (cada 20 min) | `PaymentLinkCronInteractor` — extiende automáticamente el tiempo de pago para registros pendientes sin pago confirmado. Extensión default: 3h. Procesa registros con `pending_minutes >= 20`. |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MFE as Microfrontend
    participant REG as initial-sale-registry
    participant WAL as wallet (sky-ms-wallet)
    participant BKG as booking-management
    participant MDB as MongoDB

    MFE->>REG: POST /v1/registry/create
    REG->>MDB: Crear registro (status: BOOKING)
    REG-->>MFE: { registryId }

    MFE->>REG: PATCH /update-passengers
    MFE->>REG: PUT /update-seats
    MFE->>REG: PUT /update-ancillaries
    MFE->>REG: GET /:id/payment (datos para checkout)

    WAL-->>REG: RabbitMQ initialSale-payment.status (pago aprobado)
    REG->>MDB: Actualizar paymentDetails + priceBreakdown
    REG-->>BKG: RabbitMQ booking-payment.commit { registryId, passengers, itineraryParts, useCase: COMMIT }

    alt Booking exitoso en Sabre
        BKG-->>REG: RabbitMQ initialSale-fulfillment.success { registryId, purchase: { pnr, priceBreakdown } }
        REG->>MDB: Actualizar registro con PNR (status: COMPLETED)
    else Booking fallido en Sabre
        BKG-->>REG: RabbitMQ initialSale-fulfillment.failed { registryId, error }
        REG->>MDB: Marcar registro como FAILED
    end
```

---

## Setup local

```bash
npm install
npm run start:dev      # puerto 3000
npm test               # @suites/unit (NO Jest directo)
npx tsc --noEmit
```

Variables: ver `configuration-qa-k8s/initial-sale-registry-management.yml`

---

## Notas especiales

- **Exchanges declarados desde código**: `RabbitConfiguration` declara todos los exchanges en `infraestructure/configuration/rabbit.configuration.ts`. Los valores son constantes en `rabbitmq.constants.ts` (NO vienen de ConfigService).
- **FulfillmentConsumer discrimina por contenido**: si el mensaje tiene `purchase` → success path; si tiene `error` → failed path. Un mismo consumer maneja ambos routing keys (`initialSale-fulfillment.*`).
- **Clean Architecture**: `user-interface` → `application-core` ← `infraestructure`. Los interactors no conocen RabbitMQ ni MongoDB directamente.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Detalle |
|-----------|----------|-----------|---------|
| Media | Discrepancia YAML vs código para el exchange de pago | `rabbitmq.constants.ts` + `configuration-qa-k8s/initial-sale-registry-management.yml` | El YAML declara `initial_sale_payment.exchange: 'wallet-order-settled'` y `routing_key: 'retail-is'`, pero el código usa `RABBITMQ_EXCHANGES.INITIAL_SALE_PAYMENT = 'initialSale-payment-exch'` con routing key `'initialSale-payment.status'`. El código es lo que corre en producción. Verificar si el YAML es obsoleto o corresponde a un ambiente diferente. |
