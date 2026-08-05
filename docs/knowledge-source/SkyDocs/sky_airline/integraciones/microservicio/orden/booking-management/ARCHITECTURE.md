# booking-management
> Versión: 3.1.0 | Última actualización: 23-04-2026

Procesa y confirma reservas en Sabre. Recibe del flujo de venta inicial el registro con el pago aprobado, valida los datos del pasajero, itinerario y asientos, ejecuta la compra en Sabre, y publica el resultado de vuelta. Es el único punto de integración con el sistema de reservas de la aerolínea para el flujo de venta inicial.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `initial-sale-registry-management` (RabbitMQ `booking-payment.commit`), y APIs internas (HTTP)
- **Llamo a**: `search-flight`, `select-flight`, `passenger-details`, `seat-details`, `total-details`, `reservation-capture`, `initial-sale-registry-management` (HTTP); `sky-purchase-sabre` para ejecutar la compra en Sabre
- **Downstream de mí**: `initial-sale-registry-management` (vía RabbitMQ `initialSale-fulfillment.success` / `initialSale-fulfillment.failed`)
- **Downstream de mí también**: `reservation-order` (vía RabbitMQ `reservation-order` / `created.order.failure` — solo en fallo general)

---

## Stack

- Runtime: Node.js 20 + NestJS 9.4.0
- Base de datos: MongoDB 8.9.5 — `shopping-cart-ms-bd-qa`
- Mensajería: @golevelup/nestjs-rabbitmq 3.7.0 (config vía ConfigService)
- Auth: @skyairline/lib-auth 3.1.1
- Feature Flags: unleash-client 4.0.2

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateBookingInteractor` | POST /v1/booking | Inicia el proceso de validación y booking (responde 202 Accepted — proceso async) |
| `CommitBookingInteractor` | RabbitMQ `booking-payment.commit` + POST /v1/booking/commit | Ejecuta la confirmación en Sabre una vez validados itineraryParts y passengers. Publica el resultado vía RabbitMQ. |

---

## HTTP API

**Base path**: `/v1/booking`
**Auth**: `AuthCloudGuard` (comentado en algunos endpoints — ver nota).

| Método | Endpoint | Auth | Descripción | Respuesta |
|--------|----------|------|-------------|-----------|
| `POST` | `/v1/booking` | AuthCloudGuard (comentado) | Iniciar proceso de booking desde datos de registry | 202 Accepted |
| `POST` | `/v1/booking/commit` | AuthCloudGuard | Confirmar booking tras validación | 202 Accepted |

> **Nota**: El `@Scopes('create:booking')` en POST / está comentado — el endpoint es efectivamente público mientras no se reactive.

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `booking-payment-queue` | `booking-payment-exch` (topic) | `booking-payment.commit` | `{ _id, status, itineraryParts[], passengers[], contact, additionalServices?, purchaseDetails, homeMarket, channel, currency, pointOfSale, referenceCodes[], useCase: 'COMMIT' }` | `BookingCommitMessageConsumer` |
| `booking-payment-dlx-queue` | `booking-payment-dlx-exch` (topic) | `booking-payment.failed` | mismo payload | DLX — análisis manual |

> Config keys: `RABBIT_MQ.BOOKING_PAYMENT.*` → valores en `configuration-qa-k8s/booking-management.yml`

**Validación crítica en consumer**: `itineraryParts` y `passengers` se validan estrictamente. Si fallan → NACK (mensaje va al DLX). Campos no críticos se procesan con warnings para evitar loop infinito de retry.

### Publica

| Exchange | Routing Key | Payload shape | Cuándo |
|----------|-------------|---------------|--------|
| `initialSale-fulfillment-exch` (topic) | `initialSale-fulfillment.success` | `{ registryId, purchase: { success, message, gatewayResponse: { pnr, payments, priceBreakdown, messagesSabre, travelPartsAdditionalDetails, timeToTicket, pseudoCity } }, referenceCodes[], useCase }` | Booking confirmado en Sabre |
| `initialSale-fulfillment-exch` (topic) | `initialSale-fulfillment.failed` | `{ registryId, error: { code, message }, useCase }` | Booking rechazado por Sabre |
| `reservation-order` | `created.order.failure` | `{ data: { registryId, error, ... } }` | Fallo general (no recuperable) |

> Config keys: `RABBIT_MQ.BOOKING_FULFILLMENT.*`, `RABBIT_MQ.RESERVATION_ORDER.*`

**Retry**: máx 3 intentos, 1s delay. DLX configurado en todos los consumers.

---

## Base de datos MongoDB

| Colección | Descripción |
|-----------|-------------|
| (usa `shopping-cart-ms-bd-qa` — colecciones propias no identificadas en código) | Persiste estado de bookings en proceso |

> Este servicio usa principalmente la BD para estado transitorio del booking. El estado final vive en `initial-sale-registry-management` (collection `initial-sale-registry`).

---

## Dependencias externas (HTTP)

| Servicio | Config key | URL en QA | Cuándo |
|----------|------------|-----------|--------|
| `search-flight` | `CLIENTS.SEARCH_FLIGHT.URL` | `http://search-flight-ms-auto-deploy.search-flight-ms.svc.cluster.local:3000` | Validar disponibilidad de vuelos |
| `select-flight` | `CLIENTS.SELECT_FLIGHT.URL` | `http://select-flight-ms-auto-deploy.select-flight-ms.svc.cluster.local:3000` | Validar vuelo seleccionado |
| `passenger-details` | `CLIENTS.PASSENGER_DETAILS.URL` | `http://add-passenger-detail-ms-auto-deploy.add-passenger-detail-ms.svc.cluster.local:3000` | Validar datos del pasajero |
| `seat-details` | `CLIENTS.SEAT_DETAILS.URL` | `http://services-seat-detail-ms-auto-deploy.services-seat-detail-ms.svc.cluster.local:3000` | Validar selección de asientos |
| `service-details` | `CLIENTS.SERVICE_DETAILS.URL` | `http://services-detail-ms-auto-deploy.services-detail-ms.svc.cluster.local:3000` | Validar ancillaries |
| `total-details` | `CLIENTS.TOTAL_DETAILS.URL` | `http://total-detail-ms-auto-deploy.total-detail-ms.svc.cluster.local:3000` | Validar totales |
| `sky-purchase-sabre` | `CLIENTS.PURCHASE.URL` | `http://sky-purchase-sabre-ms-auto-deploy.sky-purchase-sabre-ms.svc.cluster.local:3000` | **Ejecutar compra en Sabre** (`/sabre/purchase`, `/sabre/purchase/bnpl`) |
| `reservation-capture` | `CLIENTS.CAPTURE.URL` | `http://reservation-capture-ms-auto-deploy.reservation-capture-ms.svc.cluster.local:3000` | Capturar confirmación de reserva |
| `initial-sale-registry` | `CLIENTS.INITIAL_SALE.URL` | `http://initial-sale-registry-management-auto-deploy.initial-sale-registry-management.svc.cluster.local:3000` | Consultar datos del registry para re-cotización |
| `booking-publisher-ms` | `CLIENTS.BOOKING_PUBLISHER.URL` | `http://bookings-manangment-publisher-ms-auto-deploy.bookings-manangment-publisher-ms.svc.cluster.local:3000` | Notificar resultado del booking (path HTTP legacy) |

---

## Feature Flags

| Flag | Sistema | Efecto cuando está ON |
|------|---------|----------------------|
| `use_search_select_flight` | Config YAML | Activa validación con search-flight y select-flight antes del booking |
| Unleash flags | Unleash (`https://gitlab.com/.../unleash/48146014`) | Rollout gradual de validaciones de payload y nuevas lógicas de booking |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant REG as initial-sale-registry
    participant BKG as booking-management
    participant SAB as sky-purchase-sabre
    participant QUE as RabbitMQ

    REG-->>QUE: Publica booking-payment.commit { registryId, passengers, itineraryParts }
    QUE-->>BKG: BookingCommitMessageConsumer recibe mensaje

    BKG->>BKG: Validar useCase == 'COMMIT'
    BKG->>BKG: Validar itineraryParts + passengers (críticos)

    BKG->>SAB: POST /sabre/purchase (ejecutar compra)

    alt Compra exitosa
        SAB-->>BKG: { pnr, payments, priceBreakdown, travelPartsAdditionalDetails }
        BKG-->>QUE: Publica initialSale-fulfillment.success { registryId, purchase: { pnr, ... } }
        QUE-->>REG: FulfillmentConsumer — actualiza registro con PNR
    else Error en Sabre
        SAB-->>BKG: Error
        BKG-->>QUE: Publica initialSale-fulfillment.failed { registryId, error }
        BKG-->>QUE: Publica reservation-order created.order.failure (fallo general)
        QUE-->>REG: FulfillmentConsumer — marca registro como FAILED
    end
```

---

## Setup local

```bash
npm install
npm run start:dev      # puerto 3000
npm test               # @suites/unit
npx tsc --noEmit
```

Variables: ver `configuration-qa-k8s/booking-management.yml`

---

## Notas especiales

- **Dos paths de booking**: El consumer RabbitMQ llama a `CommitBookingInteractor`. El endpoint HTTP `POST /v1/booking/commit` también llama al mismo interactor — permite re-procesar manualmente un booking desde herramientas internas.
- **BNPL**: `sky-purchase-sabre` soporta endpoints separados para Buy Now Pay Later (`/sabre/purchase/bnpl`, `/sabre/purchase/bnpl/capture`).
- **Validación con skipMissingProperties**: Los campos no-críticos del payload se procesan aunque fallen validación para evitar loops de retry. Solo `itineraryParts` y `passengers` son bloqueantes.
- **Unleash**: Instancia `develop` — `feature_flags.app_name` en YAML. Para rollout gradual de nuevas validaciones en booking.
