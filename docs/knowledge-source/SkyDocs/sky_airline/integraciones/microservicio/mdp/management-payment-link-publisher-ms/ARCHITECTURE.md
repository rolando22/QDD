# management-payment-link-publisher-ms
> Version: 1.1.0 | Ultima actualizacion: 07-05-2026

Recibe una instruccion HTTP para publicar un evento de Payment Link en RabbitMQ. En la cadena de payment link actua como puente simple entre Wallet/process-payment-link y el bus: no decide reglas de negocio ni persiste datos; toma `exchange`, `routingKey` y `data` del body y los publica.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `process-payment-link-bl` via HTTP `POST /publish/reservation` para emitir `reservation-order.created.order.contact`; documentacion funcional tambien indica llamadas de Wallet service para disparar `wallet-management-payment-link` con `PAYMENT_LINK-MMB/IS/MF`.
- **Downstream de mi**: `management-payment-link-subscriber-ms` consume `wallet-management-payment-link` con routing keys `PAYMENT_LINK-MMB`, `PAYMENT_LINK-IS`, `PAYMENT_LINK-MF`; `reservation-order-subscriber` consume `reservation-order.created.order.contact` cuando el caller usa ese exchange/routing key.
- **Upstream mio**: el caller construye el destino Rabbit en el body; el servicio solo agrega `publisher: publish-payment-link-publisher-ms` al payload.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Mensajeria: `@golevelup/nestjs-rabbitmq` 2.2
- Base de datos: no usa persistencia local
- Auth: dependencia `@skyairline/lib-auth` presente; no hay guard activo en el controller revisado
- Config: `@skyairline/lib-microservice-core` + `configuration-qa-k8s/management-payment-link-publisher-ms.yml`
- Puerto local: `PORT=3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripcion |
|------------|---------|-------------|
| `PublishPaymentLinkInteractor` | `POST /publish/reservation` | Publica `payload.data` en RabbitMQ usando `payload.exchange` y `payload.routingKey`; agrega `publisher: publish-payment-link-publisher-ms` y responde `200`/`500` como objeto de negocio. |

---

## HTTP API

**Base path**: `/publish`

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `POST` | `/publish/reservation` | Sin `@UseGuards`; `Scopes` esta importado pero no aplicado | Recibe exchange/routing key/event/data y publica el evento en RabbitMQ. |

Payload esperado:

```ts
{
  exchange: string;
  routingKey: string;
  eventName: string;
  data: {
    registryId: string;
    pnr?: string;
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
      metadata?: Record<string, any>;
    }>;
  };
}
```

---

## RabbitMQ

### Publica

| Exchange | Routing Key | Payload shape | Cuando |
|----------|-------------|---------------|--------|
| Dinamico desde `payload.exchange` | Dinamico desde `payload.routingKey` | `{ publisher: "publish-payment-link-publisher-ms", ...payload.data }` | Siempre que se invoca `POST /publish/reservation`. |
| `wallet-management-payment-link` | `PAYMENT_LINK-MMB`, `PAYMENT_LINK-IS`, `PAYMENT_LINK-MF` | evento `payment-link-processed` con `paymentDetails[]` | Flujo documentado de Wallet hacia Payment Link despues de pago aprobado. |
| `reservation-order` | `created.order.contact` | `{ publisher, data: PaymentLinkProcessedSabreDTO }` | Flujo confirmado en `process-payment-link-bl`, cuando necesita que `reservation-order-subscriber` cree/actualice contacto de orden. |

**Conexion QA**: `RABBIT_URL` apunta al vhost `development` de RabbitMQ corporativo segun `configuration-qa-k8s/management-payment-link-publisher-ms.yml`.

---

## Dependencias externas

| Servicio | Config key URL | URL QA | Cuando lo llama |
|----------|----------------|--------|-----------------|
| RabbitMQ corporativo | `RABBIT_URL` | `amqps://corporate:...@amqp-qa.skyairline.com/development` | Publicacion de todos los eventos. |

No se encontraron clientes HTTP salientes usados por el flujo principal; `PROCESS_PAYMENT_LINK_BL_URL` aparece en YAML QA pero no se consume en el codigo revisado.

---

## Variables de entorno

```text
RABBIT_URL           # broker RabbitMQ
AUTH_API_KEY         # existe en config, no se valida en controller
AUTH_API_TOKEN       # existe en config, no se valida en controller
HTTPCLIENT_TIMEOUT   # cargado para HttpModule
HTTPCLIENT_MAXREDIRECTS
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CALLER as Wallet/process-payment-link-bl
    participant PUB as management-payment-link-publisher-ms
    participant RAB as RabbitMQ
    participant SUB as Subscriber destino

    CALLER->>PUB: POST /publish/reservation { exchange, routingKey, data }
    PUB->>PUB: agrega publisher al payload
    PUB->>RAB: publish(exchange, routingKey, data)
    RAB-->>SUB: entrega segun exchange/routing key
    PUB-->>CALLER: { code: 200, message: Event Pusblished Successfully }
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `<workspace>/configuration-qa-k8s/management-payment-link-publisher-ms.yml`.

---

## Notas especiales

- **Servicio deliberadamente generico**: el body define el exchange y routing key, asi que el contrato real depende del caller. Esto permite reutilizarlo para `wallet-management-payment-link` y `reservation-order`, pero tambien amplia el blast radius.
- **Nombre de publisher inconsistente**: el payload agrega `publish-payment-link-publisher-ms`, mientras el repo/deployment se llama `management-payment-link-publisher-ms`.
- **README template**: no explica el contrato ni las rutas.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El endpoint de publicacion no aplica guard ni valida `AUTH_API_KEY`/`AUTH_API_TOKEN`, aunque esos secretos existen en YAML. | `src/microservice/user-interface/controllers/payment-link-publisher.controller.ts` | Aplicar guard/API-key o documentar la proteccion en ingress si es externa. |
| Alta | El caller controla `exchange` y `routingKey`; un request autorizado podria publicar en rutas no esperadas. | `src/microservice/application-core/payment-link/use-cases/publish-payment-link.interactor.ts` | Restringir a allowlist de exchanges/routing keys esperados por flujo. |
| Media | Se loguea `RABBIT_URL` al iniciar, exponiendo credenciales del broker en logs. | `src/microservice/infraestructure/infraestructure.module.ts` | Remover `console.log(configService.get('RABBIT_URL'))`. |
| Media | YAML QA contiene credenciales Rabbit/API en texto plano. | `<workspace>/configuration-qa-k8s/management-payment-link-publisher-ms.yml` | Mover secretos a Secret/vault y mantener solo referencias. |
