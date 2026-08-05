# order-ancillaries-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **órdenes de servicios adicionales (ancillaries)**. Crea la orden de
ancillaries, la emite en Sabre tras el pago/fulfillment, registra pago y notificación, y
expira las órdenes vencidas. Es el orquestador de la compra de servicios post-selección,
muy event-driven (12 consumers).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujo de venta/MMB (HTTP `/create`, `/emmit`)
- **Upstream mío** (RabbitMQ): `fulfillment-fulfillmentCompleted`, `ancillaries-adding-services`
- **Llamo a**: `miscellaneous-ms`, `notification-ms`, `get-tariff`, `notifications-ancillaries-bl`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ (12 consumers) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases (10 interactors)
| Interactor | Descripción |
|-----------|-------------|
| `create-order` / `emmit-order` / `start-emmit-order` | Crea y emite la orden de ancillaries (Sabre) |
| `register-payment` / `register-order-notified` | Registra pago/notificación |
| `expire-order` | Expira órdenes vencidas |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/create` | Crear orden de ancillaries |
| `POST` | `/emmit` | Emitir orden |

---

## RabbitMQ (Consume)
| Exchange | Handler |
|----------|---------|
| `fulfillment-fulfillmentCompleted` | `register-order-netted.message` |
| `ancillaries-adding-services` | `start-emmit-order.message` |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant VS as Venta / MMB
    participant OA as order-ancillaries-bl
    participant BUS as RabbitMQ
    VS->>OA: POST /create (servicios)
    BUS->>OA: ancillaries-adding-services → start-emmit-order
    OA->>OA: emmit-order (Sabre) + register-payment
    OA->>OA: notifica (notifications-ancillaries-bl)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Orquestador de **órdenes de ancillaries** (crear/emitir/expirar); muy event-driven. Complementa a `registry-ancillaries-bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
