# registry-management-subscriber-ms
> Versión: 2.2.0 | Última actualización: 07-07-2026

Microservicio **suscriptor** del dominio orden. Escucha eventos de RabbitMQ
relacionados con la gestión de reservas y el asentamiento de órdenes de wallet,
y actualiza el registro de venta (registry) en consecuencia llamando a
`initial-sale-registry-management`. Es el puente que sincroniza el estado del
registry con lo que ocurre en booking y en el wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (me publican): `BookingManagement` / `bookingManagement`, `wallet-order-settled`
- **Llamo a**: `initial-sale-registry-management` (HTTP)
- **Downstream**: actualiza el registry; puede re-publicar mensajes (`publishMessage`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — comparte cluster `shopping-cart-ms-bd-qa`
- Mensajería: RabbitMQ (config declarativa de exchanges/queues en `rabbitmq/config`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/home` | Healthcheck / home |
| `POST` | `/v1/home` | (home controller) |

> La superficie HTTP es mínima: el servicio es fundamentalmente un **consumer** de eventos.

---

## RabbitMQ

Consume (exchanges configurados en `rabbitmq/config/rabbitmq.config.ts`, valores reales en el YAML):

| Exchange | Propósito |
|----------|-----------|
| `BookingManagement` / `bookingManagement` | Eventos de gestión de reservas → actualiza registry |
| `wallet-order-settled` | Orden de wallet asentada → actualiza registry |

> Topología dinámica: mapea una lista de `{ EXCHANGE, QUEUE, ROUTING_KEY }` a subscribers. `RabbitmqService.publishMessage(exchange, routingKey, message)` permite re-publicar.

---

## Base de datos MongoDB

DB QA: `shopping-cart-ms-bd-qa` (cluster compartido con shopping-cart / registry).

---

## Dependencias externas (HTTP)

| Servicio | Cliente | URL en QA | Uso |
|----------|---------|-----------|-----|
| `initial-sale-registry-management` | `initial-sale-registry-management.client` | `http://initial-sale-registry-management-auto-deploy...:3000` | Actualiza el registry ante los eventos consumidos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BKG as booking-management
    participant WAL as wallet (order settled)
    participant BUS as RabbitMQ
    participant SUB as registry-management-subscriber-ms
    participant REG as initial-sale-registry-management

    BKG->>BUS: publish BookingManagement.*
    WAL->>BUS: publish wallet-order-settled.*
    BUS->>SUB: consume evento
    SUB->>REG: actualiza el registry (HTTP)
    REG-->>SUB: ok
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/registry-management-subscriber-ms.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Baja | Cliente de scaffolding `jsonplaceholder.client.ts` en el código | `infraestructure/*` | Eliminar |
