# user-reservations-ms
> Versión: 1.8.0 | Última actualización: 07-07-2026

Microservicio de **reservas del usuario** (Mis Viajes / My Trips). Consolida y
expone las reservas asociadas a una cuenta: las recupera de Sabre, las persiste,
las asocia al usuario y las lista (completas y en versión "light"). Reacciona a
eventos de pago/orden para mantener actualizada la lista de reservas del cliente.
Es la fuente de "Mis Viajes" del portal/app.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portal/app (HTTP `v3/*`, `v4/*` — listado y detalle de reservas del usuario)
- **Upstream mío** (RabbitMQ): `wallet-order-settled` (`payment_link-mf`, `payment_link-mmb`), `register-exchange` (`completed`)
- **Llamo a**: Sabre (reservas), servicios de bundle, flight-status, affectations

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `reservations`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers + publisher)
- Auth: `@skyairline/lib-auth`, `@nestjs/passport`
- Puerto contenedor: 3000

---

## Use Cases (11 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `sabreOrderReservation` | Recupera la reserva de Sabre y la persiste/asocia |
| `reservation` / `reservationComplete` | Reserva (detalle / completa) |
| `lightReservations` / `getAllLightReservations` | Listado liviano de reservas |
| `bundle` / `flightStatus` / `affectationService` | Enriquecimiento (bundle, estado de vuelo, afectaciones) |
| `skyTokenDecoded` / `tokensDecoded` / `get-api-client` | Auth / clientes |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v3` | `POST reservation`, `POST reservations` |
| `/v4` | `POST complete/reservation` · `reservations/details`, `POST reservations/associate`, `POST reservations/list`, `POST reservation` |

---

## RabbitMQ

### Consume
| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `APP-ReservationExchange` | `wallet-order-settled` | `payment_link-mf`, `payment_link-mmb` | `reservation.subscriber` — asocia la reserva al usuario tras el pago |
| `APP-UserReservations` | `register-exchange` | `completed` | `sabreOrderReservation` — recupera y persiste la reserva |

---

## Base de datos MongoDB

Colección `reservations` — reservas consolidadas del usuario (esquema v1 y `new-reservation`).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PAY as Pago (wallet-order-settled)
    participant BUS as RabbitMQ
    participant UR as user-reservations-ms
    participant SAB as Sabre
    participant FE as Portal / app

    PAY->>BUS: order settled (payment_link-mf/mmb)
    BUS->>UR: APP-ReservationExchange
    UR->>SAB: recupera la reserva
    UR->>UR: persiste + asocia al usuario (reservations)
    FE->>UR: POST /v4/reservations/list (Mis Viajes)
    UR-->>FE: reservas del usuario
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/user-reservations-ms.yml`

---

## Notas especiales

- Es el backend de **"Mis Viajes"**: mantiene la lista de reservas por usuario reaccionando a los pagos completados.
- Ofrece versión **"light"** de las reservas para listados rápidos.
