# register-exchange-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **registro de cambios de vuelo (exchange)**. Gestiona el registro
y balance de un cambio de itinerario: calcula la diferencia (balance/no-balance),
registra el pago del cambio, y persiste los ítems del cambio (asientos, ancillaries).
Reacciona al pago (`wallet-order-settled`) para confirmar el cambio. Es el hilo de
datos del flujo de cambio de vuelo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-exchange` y flujos de cambio (HTTP `register`, `register/payment`)
- **Upstream mío** (RabbitMQ): `register-exchange` (`confirmed`), `wallet-order-settled`
- **Llamo a**: exchange-process (`exchange-process.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `register_seats`, `register_ancillaries`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `register-change` | Registra el cambio de vuelo |
| `exchange-balance` / `exchange-not-balance` | Calcula la diferencia tarifaria (con/sin balance) |
| `register-payment` / `confirm-pay` / `confirm-even` | Registra/confirma el pago del cambio |
| `register-seats` | Registra los asientos del cambio |

---

## HTTP API

**Base path**: `/register`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/register` | Consulta el registro del cambio |
| `GET`  | `/register/payment` | Consulta el pago del cambio |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `register-exchange` | `confirmed` | `exchange-balance` |
| `wallet-order-settled` | — | confirma el pago del cambio |

---

## Base de datos MongoDB

Colecciones `register_seats`, `register_ancillaries` — ítems del cambio.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MX as mmb-exchange
    participant RE as register-exchange-bl
    participant BUS as RabbitMQ

    MX->>RE: registra el cambio (balance/no-balance)
    BUS->>RE: wallet-order-settled (pago del cambio)
    RE->>RE: confirm-pay + register-seats/ancillaries
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Hilo de datos del **cambio de vuelo**: par con `mmb-exchange` (UI). Consume `wallet-order-settled` para confirmar el pago de la diferencia. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).
