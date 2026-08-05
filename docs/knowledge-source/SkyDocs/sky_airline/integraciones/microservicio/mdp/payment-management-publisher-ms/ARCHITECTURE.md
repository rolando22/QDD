# payment-management-publisher-ms
> Version: 2.0.0 | Ultima actualizacion: 09-05-2026

Publica eventos de pago en RabbitMQ a pedido de Wallet y otros callers HTTP. No calcula la ruta del evento ni interpreta el negocio del pago: recibe `exchange`, `routingKey`, `eventName` y `data`, agrega metadata estandar de evento y lo publica tal cual.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `sky-ms-wallet` y `public-market-payment` via HTTP `POST /publish/payment-process` para emitir pagos liquidados; otros callers pueden usarlo si tienen credenciales del `AuthCloudGuard`.
- **Publico a**: RabbitMQ en el exchange y routing key enviados por el caller. En Wallet QA el exchange esperado es `wallet-order-settled`.
- **Downstream de mi**: `business-payments-subscriber`, `business-movements`, `registry-management-subscriber-ms`, `reservation-order-subscriber` y otros consumidores ligados a los routing keys publicados.

---


---

## Stack

- Runtime: Node.js + NestJS 10
- Mensajeria: `@golevelup/nestjs-rabbitmq` 5.7
- HTTP API: NestJS controller + `AuthCloudGuard` global
- Config: `@skyairline/lib-microservice-core`
- Base de datos: no usa Mongo en el flujo actual aunque mantiene dependencias en `package.json`
- Puerto local: `PORT` desde ambiente

---

## Use Cases

| Interactor | Trigger | Descripcion |
|-----------|---------|-------------|
| `PublishCreatePaymentProcessInteractor.execute` | `POST /publish/payment-process` | Construye un evento con `messageId`, `publisher`, `event`, `published` y `data`; publica en RabbitMQ usando el `exchange` y `routingKey` del request. |

---

## HTTP API

**Base path**: sin prefijo de controller

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `POST` | `/publish/payment-process` | `AuthCloudGuard` global | Publica un evento de proceso de pago en RabbitMQ. Devuelve `200` con el evento publicado o lanza `HttpException` con el error del interactor. |

**Request principal**

```json
{
  "exchange": "wallet-order-settled",
  "routingKey": "corporate-is",
  "eventName": "paymentApproved",
  "data": {
    "registryId": "66aa94aa1be18062d0a9bbd3",
    "paymentType": "BNPL",
    "paymentDetails": []
  }
}
```

---

## RabbitMQ

### Publica

| Exchange | Routing Key | Payload shape | Cuando |
|----------|-------------|---------------|--------|
| Controlado por `body.exchange`; en Wallet QA suele ser `wallet-order-settled` | Controlado por `body.routingKey`; ejemplos reales: `corporate-is`, `payment_link-is`, `purchase-bnpl`, `retail-deferred-is` | `{ messageId, publisher: 'payment-management-publisher-ms', event, published, data }` | Cada vez que el caller invoca `POST /publish/payment-process`. |

No consume eventos RabbitMQ.

---

## Dependencias externas HTTP

No llama servicios HTTP externos. Su unica dependencia de salida es RabbitMQ.

---

## Callers confirmados

| Caller | Config / codigo | Contrato |
|--------|-----------------|----------|
| `sky-ms-wallet` | `application/services/payment-management-publisher/requests/payment-process.ts` | Hace `POST ${MANAGEMENT_PUBLISHER_MS_URL}/publish/payment-process`, usa `EXCHANGE_ORDER_SETTLED` y decide `eventName` entre `paymentApproved`, `paymentOrderBNPL` y `updateTimeLit`. |
| `public-market-payment` | `configuration-qa-k8s/public-market-payment-qa.yml` | Tiene `PAYMENT_MANAGEMENT_PUBLISHER_MS_URL` y `EXCHANGE_ORDER_SETTLED`; usa `ROUTING_KEY_SETTLED_ORDER_BNPL` para BNPL. |

---

## Variables de entorno y config relevante

```bash
RABBITMQ_PROTOCOL
RABBITMQ_VHOST
RABBITMQ_HOSTNAME
RABBITMQ_USERNAME
RABBITMQ_PASSWORD
RABBIT_URL
httpClient.timeout
httpClient.maxRedirects
```

En QA, el YAML declara `RABBIT_URL`, pero el codigo construye la URI desde variables `RABBITMQ_*`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Wallet as sky-ms-wallet / caller HTTP
    participant PUB as payment-management-publisher-ms
    participant MQ as RabbitMQ
    participant BPS as business-payments-subscriber
    participant ROS as reservation-order-subscriber
    participant BM as business-movements

    Wallet->>PUB: POST /publish/payment-process { exchange, routingKey, eventName, data }
    PUB->>PUB: genera bcrypt hash como messageId
    PUB-->>MQ: publish(exchange, routingKey, { publisher, event, published, data })
    MQ-->>BPS: eventos corporativos / payment_link
    MQ-->>BM: movimientos corporativos
    MQ-->>ROS: solo si existe binding del routing key publicado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `<workspace>/configuration-qa-k8s/payment-management-publisher-ms.yml` y `.env.local`.

---

## Notas especiales

- El servicio no valida que `exchange` o `routingKey` pertenezcan a una lista permitida; el caller decide el destino del evento.
- El timeout HTTP configurado en QA es `0`, por lo que el servidor no aplica un timeout funcional desde esa config.
- `Scopes` se importa en el controller pero no se usa; solo queda el `AuthCloudGuard` global.
- El README solo contiene el titulo del repo.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | Exchange y routing key son controlados por el body del request. | `src/microservice/application-core/payment-process/dto/payment-process.dto.ts`, `publish-create-payment-process.interactor.ts` | Validar una allowlist por canal/flujo para evitar publicaciones accidentales o maliciosas. |
| Alta | Secretos RabbitMQ aparecen en YAML QA y `.env.local`; ademas YAML usa `RABBIT_URL` pero el codigo usa `RABBITMQ_*`. | `configuration-qa-k8s/payment-management-publisher-ms.yml`, `.env.local`, `rabbit.configuration.ts` | Unificar la fuente de config y mover secretos a K8s secrets. |
| Media | El evento completo se loguea antes de publicar, incluyendo `paymentDetails` y metadata. | `publish-create-payment-process.interactor.ts` | Sanitizar datos de pago/PII antes de loguear. |
| Media | `messageId` se genera con bcrypt sobre fecha local, caro e innecesario para un identificador de evento. | `publish-create-payment-process.interactor.ts` | Usar UUID/ULID si solo se necesita unicidad/trazabilidad. |
