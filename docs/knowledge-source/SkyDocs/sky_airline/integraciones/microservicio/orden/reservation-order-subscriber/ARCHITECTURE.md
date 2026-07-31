# reservation-order-subscriber
> Version: 1.4.0 | Ultima actualizacion: 09-05-2026

Puente RabbitMQ -> HTTP para mantener la orden de reserva sincronizada con eventos de venta, pago, check-in, exchange, loyalty y fallos de fulfillment. Escucha routing keys configuradas en RabbitMQ, identifica el caso de uso por `exchange + routingKey + queue` y reenvia `message.data` al endpoint correspondiente de `reservation-order` o `reservation-order-creation`.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Upstream mio**: `management-payment-link-publisher-ms`, flujos de registro/checkout, check-in, loyalty y refund que publican eventos en RabbitMQ.
- **Me llaman**: RabbitMQ queue `reservation-order` principalmente en exchange `reservation-order`; tambien consume desde `wallet-order-settled`, `register-exchange` y `order-completed` segun config.
- **Llamo a**: `reservation-order-creation` para creacion/fallos/link de orden, y `reservation-order` para updates comunes, BNPL, exchange, check-in, documentos, loyalty, contact center y refund.

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- Mensajeria: `amqplib` directo, sin `@RabbitSubscribe`
- HTTP: `@nestjs/axios`
- Auth HTTP local: `@skyairline/lib-auth` `AuthCloudGuard` global para controllers
- Config: `@skyairline/lib-microservice-core`
- Base de datos: dependencias/schemas Mongoose presentes, pero no conectadas por el modulo runtime actual
- Puerto local: `PORT` desde ambiente

---

## Use Cases

| Use case | Trigger RabbitMQ | Destino HTTP |
|----------|------------------|--------------|
| `CREATE_ORDER` | `reservation-order` / `created.order.test` | `reservation-order-creation` `POST /v1/reservation-order` |
| `CREATE_ORDER_CC` | `reservation-order` / `created.order.contact` | `reservation-order` `POST /v1/order/cc` |
| `CREATE_ORDER_FAILURE` | `reservation-order` / `created.order.failure` | `reservation-order-creation` `POST /v1/reservation-order/unfulfillment` |
| `CREATE_ORDER_LINK_FAILURE` | `reservation-order` / `created.order.link.failure` | `reservation-order-creation` `POST /v1/reservation-order/link-pse` |
| `CREATE_ORDER_LINK` | `reservation-order` / `created.order.link` | `reservation-order-creation` `POST /v1/reservation-order/link` |
| `UPDATE_ORDER_BNPL` | `reservation-order` / `update.bnpl.order.test` | `reservation-order` `PATCH /v1/order/update/bnpl` |
| `UPDATE_ORDER_EXCHANGE` | `register-exchange` / `completedOrder` | `reservation-order` `PUT /v1/order/common` |
| `UPDATE_ORDER_EXCHANGE_ANCILLARIES` | `reservation-order` / `exchange.order.ancillaries` | `reservation-order` `PUT /v1/order/ancillaries` |
| `UPDATE_ORDER_CHECKIN` | `reservation-order` / `checkin.order.update` | `reservation-order` `PUT /v1/order/check-in` |
| `UPDATE_ORDER_ADD_DOC` | `reservation-order` / `check-in.add-docs` | `reservation-order` `PUT /v1/order/documents` |
| `UPDATE_CUSTOM_ORDER` | `reservation-order` / `order.update` | `reservation-order` `PUT /v1/order/common` |
| `UPDATE_ORDER_LOYALTY` | `reservation-order` / `reservation-order-loyalty` | `reservation-order` `PUT /v1/order/loyalty` |
| `REFUND_ORDER_SUBS` | `order-completed` / `success` | `reservation-order` `PUT /v1/order/common` |

---

## HTTP API

**Base path**: `/v1/home`

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `GET` | `/v1/home` | `AuthCloudGuard` global | Endpoint tecnico de prueba; responde `hola mundo`. |
| `POST` | `/v1/home` | `AuthCloudGuard` global | Eco del body recibido; no participa en el flujo de negocio. |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `reservation-order` | `reservation-order` | `created.order.test` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `CREATE_ORDER` |
| `reservation-order` | `reservation-order` | `created.order.contact` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `CREATE_ORDER_CC` |
| `reservation-order` | `reservation-order` | `created.order.failure` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `CREATE_ORDER_FAILURE` |
| `reservation-order` | `reservation-order` | `created.order.link.failure` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `CREATE_ORDER_LINK_FAILURE` |
| `reservation-order` | `reservation-order` | `created.order.link` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `CREATE_ORDER_LINK` |
| `reservation-order` | `reservation-order` | `update.bnpl.order.test` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_BNPL` |
| `reservation-order` | `register-exchange` | `completedOrder` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_EXCHANGE` |
| `test-reservation-order` | `reservation-order` | `exchange.order.ancillaries` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_EXCHANGE_ANCILLARIES` |
| `reservation-order` | `reservation-order` | `checkin.order.update` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_CHECKIN` |
| `reservation-order` | `reservation-order` | `check-in.add-docs` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_ADD_DOC` |
| `reservation-order` | `reservation-order` | `order.update` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_CUSTOM_ORDER` |
| `reservation-order` | `reservation-order` | `reservation-order-loyalty` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `UPDATE_ORDER_LOYALTY` |
| `reservation-order` | `order-completed` | `success` | `{ messageId, publisher, event, published, data }` | `RabbitMQService.consumeMessage()` -> `REFUND_ORDER_SUBS` |

**Retry/DLQ**: el codigo soporta DLQ solo cuando `hasDlq` llega como truthy. En QA, los use cases de creacion/fallo/link tienen `hasDlq: false`; para esos mensajes, cualquier error se confirma con `ack` sin retry.

---

## Dependencias externas HTTP

| Servicio | Config key URL | URL en QA | Cuando lo llama |
|----------|----------------|-----------|-----------------|
| `reservation-order` | `clients.reservation_order.url` | `http://reservation-order-auto-deploy.reservation-order.svc.cluster.local:3000` | Updates BNPL, exchange, ancillaries, check-in, documentos, update comun, contact center, loyalty y refund. |
| `reservation-order-creation` | `clients.reservation_order.url_creation` | `http://reservation-order-creation-auto-deploy.reservation-order-creation.svc.cluster.local:3000` | Creacion de orden, unfulfillment, link y link PSE. |
| `initial-sale-registry-management` | Config esperada pero no cargada en `AppModule` | Hardcode `https://initial-sale-registry-management-qa.skyairline.com/feature-venta-6019` | Cliente residual `InitialSaleRegistryManagementClient`; no se observa invocacion desde el flujo Rabbit actual. |

Headers hacia `reservation-order`: `AUTHORIZATION` y `X-API-KEY` desde `clients.reservation_order.headers`.

---

## Base de datos MongoDB

El repo contiene `UserSchema` y `UserGateway`, pero `PersistenceModule` esta vacio y no registra `MongooseModule.forFeature` ni `MongooseModule.forRoot`. En el runtime actual no hay persistencia Mongo activa para el flujo principal.

---

## Variables de entorno y config relevante

```bash
RABBITMQ_PROTOCOL
RABBITMQ_VHOST
RABBITMQ_HOSTNAME
RABBITMQ_USERNAME
RABBITMQ_PASSWORD
MONGODB_PROTOCOL
MONGODB_URI
MONGODB_USER
MONGODB_PASS
rabbitmq.reservation_order.*
clients.reservation_order.url
clients.reservation_order.url_creation
clients.reservation_order.headers.auth
clients.reservation_order.headers.x_api_key
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PUB as Publisher de orden/pago/check-in
    participant MQ as RabbitMQ
    participant SUB as reservation-order-subscriber
    participant ROC as reservation-order-creation
    participant RO as reservation-order

    PUB-->>MQ: evento { messageId, publisher, event, data }
    MQ-->>SUB: queue + exchange + routingKey
    SUB->>SUB: busca useCase por exchange/routingKey/queue
    alt CREATE_ORDER / FAILURE / LINK
        SUB->>ROC: HTTP con message.data
    else updates de orden
        SUB->>RO: HTTP con message.data
    end
    SUB-->>MQ: ack si hubo response o si no hay retry/DLQ
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `<workspace>/configuration-qa-k8s/reservation-order-subscriber.yml` y `.env.local`.

---

## Notas especiales

- El README conserva el nombre historico `registry-management-subscriber-ms` y un remote de ventas; el remote real del checkout apunta a `sky_airline/integraciones/microservicio/orden/reservation-order-subscriber.git`.
- `update_order_exchange_mf` y `update_order_exchange_mmb` existen en YAML QA (`wallet-order-settled` con `payment_link-mf/mmb`), pero no aparecen cargados en `RABBIT_MQ.CONFIG` dentro de `AppModule`; por codigo no se bindean.
- `InitialSaleRegistryManagementClient` tiene URL hardcodeada a una rama/feature QA y endpoint comentado desde ConfigService, pero no se ve usado por `RabbitMQService`.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | Secretos de RabbitMQ y headers internos estan en YAML QA y `.env.local`. | `configuration-qa-k8s/reservation-order-subscriber.yml`, `.env.local` | Mover credenciales a secrets y mantener solo referencias. |
| Alta | Errores sin `hasDlq` se confirman con `ack`, perdiendo mensajes fallidos. | `src/microservice/infraestructure/rabbitmq/services/rabbitmq.service.ts` | Definir retry/DLQ para routing keys criticas o persistir fallos antes del `ack`. |
| Media | Config YAML declara `wallet-order-settled` `payment_link-mf/mmb`, pero `AppModule` no los carga. | `configuration-qa-k8s/reservation-order-subscriber.yml`, `src/microservice/app.module.ts` | Alinear YAML y codigo para que Payment Link MMB/MF actualice orden si corresponde. |
| Media | El cliente a `initial-sale-registry-management` tiene URL hardcodeada de QA/feature y config comentada. | `src/microservice/infraestructure/microservice-clients/http/initial-sale-registry-management/client/initial-sale-registry-management.client.ts` | Eliminarlo si es residual o restaurar ConfigService antes de usarlo. |
| Baja | Controllers `/v1/home` son endpoints de prueba protegidos por guard global, no API funcional. | `src/microservice/user-interface/controllers/home.controller.ts` | Remover o excluir de documentacion publica si no se usan para healthcheck. |
