# business-bookings
> Versión: 1.15.0 | Última actualización: 29-04-2026

Servicio corporativo que registra y consulta reservas de empresas. Conserva la foto operacional de una reserva corporativa, permite ver reservas por sucursal/rol, soporta reservas BNPL, y gestiona la anulación 24h de compras pagadas con línea de crédito.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: front/servicios corporativos con JWT de `business-login`; `business-bookings-subscriber` por HTTP cuando consume eventos de reserva; flujos de venta que publican hacia `business-bookings-subscriber` vía `reservation-order-publisher`.
- **Llamo a**: `business-users`, `business-management`, `business-payments`, `corporate-publisher-ms`, `servicios-ticket-management-bl`, `wallet-credit-line-bl`.
- **Downstream de mí**: MongoDB `business-management-qa-bd.bookings`; tickets Salesforce por `servicios-ticket-management-bl`; devolución de cupo en `wallet-credit-line-bl`.
- **Upstream mío**: `business-login` emite el JWT corporativo con `business[]` y roles; `business-bookings-subscriber` traduce eventos RabbitMQ a HTTP contra este servicio.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4
- Arquitectura: Clean Architecture Sky (`application-core`, `infraestructure`, `user-interface`)
- Base de datos: MongoDB Atlas vía Mongoose 8.7, colección `bookings`
- Auth: `@skyairline/lib-auth` scopes + Passport JWT + guard local de roles corporativos
- HTTP: `@nestjs/axios` con timeout QA 30000 ms y retry configurado por lib/core
- Config server: `@skyairline/lib-microservice-core`, app name `business-bookings`
- Puerto local: `3000` en `start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|------------|---------|-------------|
| `CreateOrUpdateBookingInteractor` | `POST /booking` | Recibe una orden corporativa, extrae PNR, pasajero principal, comprador, branch office y método de pago principal; crea o actualiza la reserva. |
| `UpdateBookingInteractor` | `PUT /booking` | Actualiza una reserva existente por PNR alrededor de la fecha de compra; refresca estado, ruta, branch office, comprador y crédito. |
| `GetBookingsInteractor` | `GET /bookings` | Lista reservas filtrando por sucursales permitidas, rol del usuario, estado pagado/no pagado y filtros de tabla. |
| `CreateBookingBnplInteractor` | `POST /bookings/bnpl` | Crea reserva BNPL pendiente/reservada, busca datos del comprador en `business-users` y calcula `timeLimit`. |
| `UpdateBookingBnplInteractor` | `PATCH /bookings/bnpl` | Actualiza `timeLimit` de una reserva BNPL existente por `departureDate` y PNR. |
| `Refund24hInteractor` | `POST /booking/refund24h` | Valida que la reserva sea línea de crédito pagada hace menos de 24h, crea ticket Salesforce, cancela la reserva y devuelve cupo. |
| `GetPendingBookingsInteractor` | `GET /business/bookings` | Devuelve reservas `reserved/pending` creadas dentro de los últimos N días. |
| `PathUpdateBookingInteractor` | `PATCH /booking` | Actualiza campos puntuales por PNR o ID en una ventana de fecha de +/- 2 días. |

---

## HTTP API

**Base path**: `/`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `GET` | `/bookings` | JWT + scope `read:booking` + roles `BUSINESS-ADMIN`, `ADMIN`, `BUYER`, `PAYER`, `MANAGER-PE`, `DELEGATE-PE` | Lista reservas visibles para una empresa/sucursal; si viene header `business`, se usa como `businessId`. |
| `POST` | `/booking` | Scope `write:booking`; sin `AuthGuard('jwt')` visible en controller | Crea o actualiza una reserva desde una orden de venta corporativa. |
| `PUT` | `/booking` | Scope `write:booking`; sin `AuthGuard('jwt')` visible en controller | Actualiza reserva existente por PNR. |
| `POST` | `/bookings/bnpl` | JWT + scope `write:booking` + roles `BUSINESS-ADMIN`, `ADMIN`, `BUYER`, `PAYER` | Registra una reserva BNPL pendiente/reservada. |
| `PATCH` | `/bookings/bnpl` | Scope `write:booking`; sin `AuthGuard('jwt')` visible en controller | Actualiza el `timeLimit` de BNPL. |
| `POST` | `/booking/refund24h` | JWT + scope `write:booking` + roles `BUSINESS-ADMIN`, `ADMIN`, `MANAGER-PE`, `PAYER`, `DELEGATE-PE` | Crea solicitud de anulación 24h y devuelve cupo de línea de crédito. |
| `GET` | `/business/bookings?date=N` | Scope `read:booking`; sin `AuthGuard('jwt')` visible en controller | Consulta reservas pendientes/reservadas recientes para integraciones internas. |
| `PATCH` | `/booking?pnr=...` o `/booking?id=...` | Scope `update:booking`; sin `AuthGuard('jwt')` visible en controller | Actualización parcial por PNR o ID; exige exactamente uno de los dos parámetros. |

---

## RabbitMQ / Subscribers

Este repo no contiene subscriber RabbitMQ/Kafka ni decorators `@MessagePattern`/`@EventPattern`. El YAML `business-bookings-subscriber.yml` pertenece a un despliegue separado llamado `business-bookings-subscriber`.

Ese subscriber tiene:

| Config | Valor QA | Rol |
|--------|----------|-----|
| RabbitMQ URI | `amqps://BusinessBookings-Subscriber:...@amqp-qa.skyairline.com/development` | Consume eventos de reservas desde el bus. |
| Cliente `business-bookings` | `http://business-bookings-auto-deploy.business-bookings.svc.cluster.local:3000` | Llama `POST/PATCH /booking` y `PATCH /bookings/bnpl`. |
| Cliente `corporate-audit-ms` | `http://corporate-audit-ms-auto-deploy.corporate-audit-ms.svc.cluster.local:3000/v1` | Publica auditoría de resultado. |

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|--------------------|------------------|
| `bookings` | `state`, `status`, `pnr`, `portal`, `from`, `to`, `departureDate`, `branchOfficeId`, `hes`, `primaryPassenger`, `idOrder`, `payment_id`, `amount`, `currency`, `buyer`, `timeLimit`, `credit_line`, `paid_at`, `registry_id`, `business_promotion_id`, `created_at`, `updated_at` | Derivados de config: paid states `paid/cancelled/PAID/unpaid/UNPAID/CANCELLED`, unpaid states `pending/expired/unpaid/UNPAID/PENDING/EXPIRED`; status paid `emitted/finished/CONFIRMED/CANCELLED/refund`, unpaid `reserved/cancelled/expired/booked`. |
| `bookingerrors` | `data`, `description`, `timestamp` | TTL 14 días; registra inconsistencias al crear reservas. |

Notas:
- `createOrUpdate` busca primero por PNR dentro de una ventana de +/- 2 días sobre `bookDate`; si no encuentra, busca por `payment_id` no nulo/`0`; si tampoco existe, crea.
- Cuando `state=paid` y status es `EMITTED` o `EMD_PENDING`, marca `paid_at` para habilitar la ventana de anulación 24h.

---

## Dependencias externas HTTP

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `business-users` | `client.business-users.uri` | `http://business-users-auto-deploy.business-users.svc.cluster.local:3000` | Obtiene sucursales visibles (`/user/branchoffices/main-data`), datos de usuario (`/user/data`) y perfil (`/profiles`). |
| `business-management` | `client.business-management.uri` | `http://business-management-auto-deploy.business-management.svc.cluster.local:3000` | Obtiene empresa por `branchOfficeId` para armar ticket de refund. |
| `business-payments` | `client.business-payments.uri` | `http://business-payments-auto-deploy.business-payments.svc.cluster.local:3000` | En órdenes WEB no Travel Voucher, busca pago por `registry_id` o `payment_id` para corregir branch office/payor. |
| `corporate-publisher-ms` | `client.corporate-publisher-ms.uri` | `http://corporate-publisher-ms-auto-deploy.corporate-publisher-ms.svc.cluster.local:3000` | Envía auditorías de errores o resultados de llamadas externas. |
| `servicios-ticket-management-bl` | `client.ticket-management.uri` | `http://servicios-ticket-management-bl-auto-deploy.servicios-ticket-management-bl.svc.cluster.local:3000` | Crea ticket Salesforce para anulación 24h. |
| `wallet-credit-line-bl` | `client.wallet-credit-line-bl.uri` | `http://wallet-credit-line-bl-auto-deploy.wallet-credit-line-bl.svc.cluster.local:3000` | Devuelve cupo de línea de crédito con `PUT /v2/corporate/credit-line`. |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Sale as Flujo venta / subscriber
    participant BB as business-bookings
    participant Mongo as MongoDB bookings
    participant BU as business-users
    participant BP as business-payments
    participant BM as business-management
    participant Ticket as servicios-ticket-management-bl
    participant Credit as wallet-credit-line-bl

    Sale->>BB: POST /booking orden corporativa
    BB->>BB: Extrae PNR, pasajero, comprador, branch office y FOP principal
    alt Orden WEB sin Travel Voucher
        BB->>BP: GET /payment por registry_id o payment_id
        BP-->>BB: branch_office_id / payor_id
    end
    BB->>Mongo: upsert por PNR en ventana +/-2 días o payment_id
    BB-->>Sale: booking normalizado

    Sale->>BB: GET /bookings business + filtros
    BB->>BU: GET /user/branchoffices/main-data
    BB->>Mongo: aggregate con branch_office_ids, estado y rol comprador/pagador
    BB-->>Sale: lista paginada

    Sale->>BB: POST /booking/refund24h bookingId
    BB->>Mongo: valida credit_line + paid_at < 24h
    BB->>BU: GET /profiles
    BB->>BM: GET /business por branchOfficeId
    BB->>Ticket: POST /v1/ticket Salesforce
    BB->>Mongo: marca CANCELLED/REFUND
    BB->>Credit: PUT /v2/corporate/credit-line action ADD
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: en QA se cargan desde `configuration-qa-k8s/business-bookings.yml`. El YAML `business-bookings-subscriber.yml` describe el subscriber adyacente, no código presente en este repo.

---

## Notas especiales

- El README es el template inicial de GitLab y no documenta negocio ni setup real.
- `business-bookings-subscriber` aparece como consumidor RabbitMQ externo; para mapear el consumo de eventos hay que analizar ese repo/despliegue por separado si existe localmente.
- `GetBookingsInteractor` restringe resultados por sucursales de `business-users` y, para roles `PAYER`, `BUYER` y `DELEGATE-PE`, agrega filtro por `buyer.id` o `buyer.dni`.
- La anulación 24h solo es válida para reservas `credit_line` con `paid_at` dentro de 0 a 24 horas; después crea ticket y devuelve cupo, no hace refund monetario directo.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `business-bookings.yml` expone Mongo URI con usuario/password, JWT secret y credenciales internas de varios servicios. | `configuration-qa-k8s/business-bookings.yml` | Rotar secretos y moverlos a Secret/ExternalSecret; dejar solo referencias. |
| Alta | Endpoints de escritura (`POST /booking`, `PUT /booking`, `PATCH /bookings/bnpl`, `PATCH /booking`) declaran scopes pero no tienen `@UseGuards(AuthGuard('jwt'))` en el controller. | `src/microservice/user-interface/controllers/booking.controller.ts` | Confirmar si `@skyairline/lib-auth` protege globalmente; si no, agregar guard explícito o guard global verificable. |
| Media | `RolesGuard` solo permite admin sin `business` para roles PE/SKY (`ADMIN-PE`, etc.); no incluye `ADMIN` ni `BUSINESS-ADMIN`, aunque controller los usa en varias rutas. | `src/microservice/application-core/guards/roles.guard.ts` | Validar comportamiento esperado para admins globales/corporativos sin header `business`. |
| Media | El cálculo de `isRefundable` en `BookingGateway` usa `DateTime.fromJSDate(paid_at).diffNow('hours').hours < 24`, que también es verdadero para pagos muy antiguos porque el diff queda negativo. | `src/microservice/infraestructure/persistence/gateways/booking.gateway.ts` | Usar `DateTime.now().diff(DateTime.fromJSDate(paid_at), 'hours').hours` y validar `> 0 && < 24`, como en los interactors. |
| Media | `GetPendingBookingsInteractor` usa `DateTime.now().minus({ days }).endOf('day')`; para N días genera un mínimo al final del día pasado, no al inicio, y puede dejar fuera reservas esperadas. | `src/microservice/application-core/booking/get-pending-bookings.interactor.ts` | Revisar si debe ser `startOf('day')` o una ventana exacta por horas. |
