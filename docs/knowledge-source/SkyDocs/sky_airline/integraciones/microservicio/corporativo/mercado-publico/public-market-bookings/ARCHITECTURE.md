# public-market-bookings
> Versión: 1.3.2 | Última actualización: 07-07-2026

Servicio de **reservas del Mercado Público** (canal corporativo/licitaciones
estatales de Sky). Gestiona las bookings del mercado público: creación y
actualización, consulta por registry/PNR/HES, compras "buy now pay later" (BNPL),
devoluciones dentro de 24h y reservas pendientes. Reacciona a eventos de cambio
(exchange) para actualizar el balance de la reserva.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends del mercado público (`app-business-travels`, `public-market-*`) — HTTP `bookings/*`, `booking`
- **Upstream mío** (RabbitMQ): `register-exchange` / `completed` (evento de cambio → actualiza balance)
- **Deploy hermano**: `public-market-bookings-subscriber` (vhost `corporate`) — audita y coordina con `corporate-audit-ms`, `sws-update-reservation`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `pm_bookings`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Auth: `@skyairline/lib-auth`, `@nestjs/passport`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases (9 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `get-booking` / `get-bookings` / `get-pending-bookings` | Consulta de reservas |
| `create-or-update-booking` / `update-booking` / `path-update-booking` | Crear/actualizar reserva |
| `create-booking-bnpl` / `update-booking-bnpl` | Reservas Buy Now Pay Later |
| `refund-24h` | Devolución dentro de 24h |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/bookings` | Listar reservas |
| `GET`  | `/bookings/:registryId` · `/bookings/pnr/:pnr` · `/bookings/hes/:hes` | Buscar por registry / PNR / HES |
| `POST` | `/booking` · `PUT /booking` | Crear / actualizar reserva |
| `POST` | `/bookings/bnpl` | Reserva Buy Now Pay Later |
| `POST` | `/booking/refund24h` | Devolución dentro de 24h |
| `GET`  | `/business/bookings` | Reservas del canal business |

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `exchange-event` | `register-exchange` | `completed` | `exchange-balance` — actualiza el balance de la reserva ante un cambio |

---

## Base de datos MongoDB

DB QA: `public_market_management_qa_db` (compartida con el canal) — colección `pm_bookings`.

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `corporate-audit-ms` | Auditoría (vía subscriber) |
| `sws-update-reservation` | Actualización de la reserva en Sabre (vía subscriber) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Frontend Mercado Público
    participant PMB as public-market-bookings
    participant DB as MongoDB (pm_bookings)
    participant BUS as RabbitMQ (register-exchange)

    FE->>PMB: POST /booking (crea reserva)
    PMB->>DB: guarda pm_booking
    FE->>PMB: POST /bookings/bnpl (buy now pay later)
    BUS->>PMB: register-exchange/completed (cambio)
    PMB->>DB: actualiza balance de la reserva
    FE->>PMB: GET /bookings/pnr/:pnr
    PMB-->>FE: reserva
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/public-market-bookings*.yml`
