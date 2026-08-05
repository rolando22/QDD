# public-market-bookings-subscriber
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de reservas del Mercado Público**. Consume el evento de
orden/reserva del canal estatal para registrar la reserva, actualizarla y manejar el
time-limit de las compras BNPL, sincronizando con Sabre y el booking corporativo. Es
el "lado consumer" de las reservas estatales.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `reservation-order` / `NotifyOrder.publicMarket`
- **Llamo a**: `business-bookings`, `corporate-publisher-ms`, `sws-update-reservation`

---

## Stack

- Runtime: Node.js + NestJS · Mensajería `@golevelup/nestjs-rabbitmq` (consumer) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `register-reservation` | Registra la reserva estatal |
| `update-reservation` | Actualiza la reserva |
| `update-bnpl-timelimit` | Actualiza el time-limit de compras BNPL |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `reservation-order` | `NotifyOrder.publicMarket` | `register-reservation` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (reservation-order)
    participant SUB as public-market-bookings-subscriber
    participant BB as business-bookings
    participant SWS as sws-update-reservation

    BUS->>SUB: NotifyOrder.publicMarket
    SUB->>BB: registra/actualiza reserva
    SUB->>SWS: actualiza en Sabre (time-limit BNPL)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Suscriptor de reservas estatales; par de `public-market-bookings` (HTTP). Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
