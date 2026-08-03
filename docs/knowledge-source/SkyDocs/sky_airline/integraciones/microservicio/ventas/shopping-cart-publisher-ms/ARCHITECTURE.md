# shopping-cart-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de eventos del carrito de compra**. Al procesar el
booking del carrito, publica los eventos y coordina datos (userId a Firebase,
pasajeros, monto de desbalance). Es el "lado publisher" de la mensajería del
shopping cart en el flujo de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el flujo de venta/checkout (HTTP `v1/shopping-cart/process-booking/publisher`)
- **Publico** (RabbitMQ): eventos de procesamiento del booking del carrito
- **Downstream**: `shopping-cart-subscriber-ms`, `shopping-cart-notifier-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `process-booking` | Procesa el booking del carrito y publica el evento |
| `update-passengers` | Actualiza pasajeros del carrito |
| `send-userId-firebase` | Envía el userId a Firebase |
| `send-amount-devalance` | Envía el monto de desbalance |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/shopping-cart/process-booking/publisher` | Procesa booking + publica |
| `GET`/`POST` | `/v1/home` | Healthcheck |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout
    participant PUB as shopping-cart-publisher-ms
    participant BUS as RabbitMQ
    participant SUB as shopping-cart-subscriber-ms / notifier

    CO->>PUB: POST /shopping-cart/process-booking/publisher
    PUB->>PUB: process-booking (+ pasajeros, userId, desbalance)
    PUB->>BUS: publica evento del carrito
    BUS->>SUB: procesa / notifica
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

- Trío de mensajería del carrito: `shopping-cart-publisher-ms` (publica) / `-subscriber-ms` (procesa pago) / `-notifier-ms` (notifica). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
