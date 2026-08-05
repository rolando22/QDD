# registry-management-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador del registro de venta**. Publica los eventos del ciclo del
registro/orden: creación de orden, creación de booking, actualización de orden (BNPL) y
notificaciones a mercado público y corporativo. Desacopla a `initial-sale-registry-management`
de sus consumidores.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `initial-sale-registry-management`, flujos de venta (HTTP `v1/registry/publisher/*`)
- **Publico** (RabbitMQ): booking, orden, notificaciones (mercado público / corpo)
- **Llamo a**: `initial-sale-registry-management`

---

## Stack

- Runtime: Node.js + NestJS · Mensajería `@golevelup/nestjs-rabbitmq` (publisher) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `publisher-create-order` / `publisher-update-order` | Publica creación/actualización de orden |
| `publisher-create-booking` | Publica creación de booking |
| `publisher-notify-publicmarket` / `publisher-notify-corpo` | Notifica a mercado público / corporativo |

---

## HTTP API

**Base path**: `/v1/registry/publisher`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/create-order` · `/update/bnpl/order` · `/booking-start` | Publica eventos del registro |

---

## Flujo principal

```
1. initial-sale-registry-management → POST /v1/registry/publisher/create-order
2. Publica booking/orden + notifica (publicMarket/corpo)
3. Los consumidores (registry-management-subscriber-ms, public-market-bookings-subscriber) reaccionan
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Publisher del registro de venta; par de `registry-management-subscriber-ms`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
- Conserva scaffold (`jsonplaceholder.client`).
