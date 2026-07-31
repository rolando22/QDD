# management-payment-link-subscriber-ms
> Version: 1.1.1 | Ultima actualizacion: 07-05-2026

Escucha eventos RabbitMQ de Payment Link cuando un pago ya fue procesado y los traduce a una llamada HTTP hacia `process-payment-link-bl`. Su rol es pasar el pago aprobado desde el bus corporativo al backend que normaliza reserva, Sabre y orden.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: RabbitMQ entrega mensajes de la queue `wallet-management-payment-link` con routing keys `PAYMENT_LINK-MMB`, `PAYMENT_LINK-IS` y `PAYMENT_LINK-MF`.
- **Llamo a**: `process-payment-link-bl` via HTTP `POST /reservation`.
- **Upstream mio**: `management-payment-link-publisher-ms` publica en `wallet-management-payment-link`; documentacion de Payment Link indica que Wallet dispara ese publisher despues de un pago aprobado.
- **Downstream de mi**: `process-payment-link-bl` continua el flujo hacia Sabre, `reservation-order-subscriber`, `business-payments-subscriber`, `wallet-logs-ms` y `management-payment-link-publisher-ms` segun exito/error.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Mensajeria: `@golevelup/nestjs-rabbitmq` 2.2
- HTTP saliente: `@nestjs/axios` + RxJS `firstValueFrom`
- Base de datos: no usa persistencia local
- Auth: usa API key/token hacia `process-payment-link-bl`; no expone HTTP controllers de negocio
- Config: `@skyairline/lib-microservice-core` + `configuration-qa-k8s/management-payment-link-subscriber-ms.yml`
- Puerto local: `PORT=3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripcion |
|------------|---------|-------------|
| `PaymentLinkReservationInteractor` | RabbitMQ `wallet-management-payment-link` | Extrae `agencyLocation`, `pnr`, metodo, FOP y payment payload; llama `process-payment-link-bl` con el stage derivado del routing key. |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `wallet-management-payment-link` | `''` en decorator local; documentacion funcional lo nombra como `wallet-management-payment-link` | `PAYMENT_LINK-MMB`, `PAYMENT_LINK-IS`, `PAYMENT_LINK-MF` | `EventDTO<PaymentLinkProcessedDTO>` con `messageId`, `publisher`, `event: payment-link-processed`, `published`, `data.paymentDetails[]` | `RabbitMQSubscriber.managePaymentLink()` |

Payload principal:

```ts
{
  messageId: string;
  publisher: string;
  event: "payment-link-processed";
  published: string;
  data: {
    registryId: string;
    pnr?: string;
    channel?: string;
    tributaryInformation?: { country, type, number, company_name };
    paymentDetails: Array<{
      id: string;
      method?: string;
      fop?: string;
      datePaid: string;
      exchangeRate?: number;
      amount: number;
      currency: string;
      transactionId: string;
      reference?: string;
      metadata?: Record<string, any>; // se espera metadata.agencyLocation
    }>;
  };
}
```

**Stages derivados**: `PAYMENT_LINK-MMB -> MMB`, `PAYMENT_LINK-IS -> IS`, `PAYMENT_LINK-MF -> MF`; cualquier otro routing key queda como `UNKNOWN`.

---

## Dependencias externas HTTP

| Servicio | Config key URL | URL QA | Cuando lo llama |
|----------|----------------|--------|-----------------|
| `process-payment-link-bl` | `PROCESS_PAYMENT_LINK_BL_URL` | `http://process-payment-link-bl-auto-deploy.process-payment-link-bl.svc.cluster.local:3000` | `POST /reservation` con stage, agencyLocation, pnr, slug, fop y el payload completo del pago. |

Headers enviados:

```text
Content-Type: application/json
X-API-Key: AUTH_API_KEY
Authorization: Token AUTH_API_TOKEN
```

---

## Variables de entorno

```text
PROCESS_PAYMENT_LINK_BL_URL  # base HTTP de process-payment-link-bl
AUTH_API_KEY                 # API key usada contra process-payment-link-bl
AUTH_API_TOKEN               # token usado contra process-payment-link-bl
RABBIT_URL                   # existe en YAML QA, pero el modulo Rabbit no lo usa actualmente
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as Wallet
    participant PUB as management-payment-link-publisher-ms
    participant RAB as RabbitMQ
    participant SUB as management-payment-link-subscriber-ms
    participant PPL as process-payment-link-bl

    WAL->>PUB: POST /publish/reservation payment-link-processed
    PUB->>RAB: publish wallet-management-payment-link PAYMENT_LINK-IS/MMB/MF
    RAB-->>SUB: entrega evento a queue wallet-management-payment-link
    SUB->>SUB: extrae stage desde routing key
    SUB->>PPL: POST /reservation { stage, agencyLocation, pnr, slug, fop, data }
    PPL-->>SUB: respuesta de procesamiento
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `<workspace>/configuration-qa-k8s/management-payment-link-subscriber-ms.yml`.

---

## Notas especiales

- **Nombre de package inconsistente**: `package.json` declara `management-credit-line-subscriber-ms`, pero remote, bootstrap y YAML usan `management-payment-link-subscriber-ms`.
- **YAML copiado del publisher**: `microservice.name`, `swagger.title`, `description` y `server` dicen `management-payment-link-publisher-ms`, aunque el repo es subscriber.
- **El subscriber no reintenta ni repubica errores**: captura excepciones y las loguea, pero no hay DLQ/retry explicito en el codigo revisado.
- **`metadata.agencyLocation` es requerido de facto**: el interactor accede `payload.paymentDetails[0].metadata.agencyLocation` sin guardas.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | La conexion Rabbit esta hardcodeada con credenciales CloudAMQP y no usa `RABBIT_URL` del config server/YAML QA. | `src/microservice/infraestructure/infraestructure.module.ts` | Cambiar a `configService.get('RABBIT_URL')` y mover secretos a Secret/vault. |
| Alta | Si `paymentDetails` viene vacio o sin `metadata.agencyLocation`, el interactor rompe antes de llamar a `process-payment-link-bl`. | `src/microservice/application-core/payment-link/uses-cases/payment-link-reservation.interactor.ts` | Validar DTO y enviar error controlado/DLQ. |
| Media | El decorator declara `exchange: ''`, mientras la documentacion funcional y el flujo hablan de `wallet-management-payment-link` como exchange. | `src/microservice/user-interface/rabbit-mq/rabbit-mq.subscriber.ts` | Confirmar binding real en RabbitMQ y alinear decorator/configuracion. |
| Media | En errores HTTP se asume `error.response.data`; si Axios falla sin response, el catch puede lanzar otro error. | `src/microservice/infraestructure/microservice-clients/http/process-payment-link-bl.client.ts` | Usar optional chaining y respuesta de error normalizada. |
