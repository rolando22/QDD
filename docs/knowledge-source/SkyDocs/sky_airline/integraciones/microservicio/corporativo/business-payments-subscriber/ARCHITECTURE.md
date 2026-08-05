# business-payments-subscriber
> Version: 2.0.0 | Ultima actualizacion: 09-05-2026

Registra en `business-payments` los pagos corporativos que ya fueron liquidados por Wallet. Su trabajo principal es escuchar eventos de pago, filtrar los canales validos para corporativo/State Portal, reenviar el detalle al servicio de pagos corporativos y guardar en Mongo los mensajes que no pudo procesar.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Upstream mio**: `payment-management-publisher-ms` y otros publicadores que emiten pagos aprobados en RabbitMQ `wallet-order-settled`.
- **Me llaman**: RabbitMQ queue `business-payments-subscriber` desde exchange `wallet-order-settled`.
- **Llamo a**: `business-payments` por HTTP `POST /payment`.
- **Persisto**: errores de parseo, validacion o procesamiento en MongoDB por 14 dias.

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- Mensajeria: `@golevelup/nestjs-rabbitmq` 3.7.0
- Base de datos: MongoDB Atlas via Mongoose 8.7.0
- HTTP: `@nestjs/axios` + `axios-retry`
- Config: `@skyairline/lib-microservice-core`
- Puerto local: `PORT` desde ambiente

---

## Use Cases

| Interactor | Trigger | Descripcion |
|-----------|---------|-------------|
| `RegisterPaymentInteractor.rpcHandler` | RabbitMQ `wallet-order-settled` -> queue `business-payments-subscriber` | Valida que el mensaje sea JSON, cumpla DTO, pertenezca a un canal permitido y tenga al menos un `paymentDetail`; luego registra el pago en `business-payments`. |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `business-payments-subscriber` | `wallet-order-settled` | No declarado en decorator | `{ messageId, publisher, event, published, data: { registryId, channel, paymentType?, paymentDetails[] } }` | `RegisterPaymentInteractor.rpcHandler()` |

**Configuracion QA**: `rabbit-mq.uri` apunta a `amqp-qa.skyairline.com/development` con usuario `BusinessPayments-Subscriber`.

---

## Base de datos MongoDB

| Coleccion | Campos principales | Retencion |
|-----------|-------------------|-----------|
| Modelo `ErrorMessagePayment` (coleccion default de Mongoose, no declarada explicitamente) | `message`, `reason`, `description`, `timestamp` | TTL de 14 dias por indice `expires: '14d'` en `timestamp`. |

`reason` puede ser `NOT_JSON`, `INVALID_MESSAGE`, `PROCESSING_ERROR`, `UNKNOWN_ERROR`, `JSON_PARSE_ERROR`, `BAD_CHANNEL` o `PAYMENT_TYPE`.

---

## Dependencias externas HTTP

| Servicio | Config key URL | URL en QA | Cuando lo llama |
|----------|----------------|-----------|-----------------|
| `business-payments` | `clients.business-payments.uri` | `https://business-payments-qa.skyairline.com` | Despues de validar un evento de pago corporativo; llama `POST /payment` con `data` del mensaje Rabbit. |

Headers usados contra `business-payments`: `x-api-key` y `authorization` desde `clients.business-payments`.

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
clients.business-payments.uri
clients.business-payments.endpoints.create-payment
config.register-payment-interactor.allowed-channels
clients.retry-count
clients.retry-time
```

En QA, `allowed-channels` es `CORPORATE,STATEPORTAL,PUBLICMARKET`; el test unitario historico solo cubre `CORPORATE,STATEPORTAL`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PUB as payment-management-publisher-ms / Wallet
    participant MQ as RabbitMQ wallet-order-settled
    participant SUB as business-payments-subscriber
    participant BP as business-payments
    participant DB as Mongo ErrorMessagePayment

    PUB-->>MQ: pago aprobado { registryId, channel, paymentDetails[] }
    MQ-->>SUB: queue business-payments-subscriber
    SUB->>SUB: valida tipo JSON y DTO
    alt canal no permitido o mensaje invalido
        SUB->>DB: guarda error con reason
    else pago valido con paymentDetails
        SUB->>BP: POST /payment
        alt business-payments falla
            SUB->>DB: guarda PROCESSING_ERROR
        end
    end
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `<workspace>/configuration-qa-k8s/business-payments-subscriber.yml` y `.env.local`.

---

## Notas especiales

- El subscriber no declara `routingKey`; el binding efectivo depende de la configuracion de RabbitMQ/golevelup y debe validarse en ambiente si se requiere acotar eventos por etapa.
- `REGISTER_PAYMENT_INTERACTOR_PROHIBIT_PAYMENT_TYPES` se carga desde config pero no se usa en el interactor; la validacion real solo verifica `paymentDetails.length > 0`.
- El README del repo es plantilla de GitLab y no describe el servicio.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | Secretos operativos de RabbitMQ, MongoDB y `business-payments` quedan expuestos en YAML QA y `.env.local`. | `configuration-qa-k8s/business-payments-subscriber.yml`, `.env.local` | Mover secretos a secret manager/K8s secrets y dejar solo referencias. |
| Media | El subscriber no declara routing key y puede quedar demasiado amplio para `wallet-order-settled`. | `src/microservice/application-core/mq-procesor/uses-cases/register-payment.interactor.ts` | Confirmar binding real; declarar routing keys corporativas si el servicio no debe consumir pagos retail. |
| Media | `not-allowed-payment-types` se configura pero no se aplica. | `src/microservice/app.module.ts`, `register-payment.interactor.ts` | Implementar la validacion o eliminar la config para evitar una falsa garantia operativa. |
| Baja | Se loguea el payload completo en errores de canal o JSON invalido. | `register-payment.interactor.ts` | Sanitizar datos sensibles antes de loguear o persistir mensajes fallidos. |
