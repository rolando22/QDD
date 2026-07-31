# wallet-credit-line-bl
> Versión: 1.6.0 | Última actualización: 30-04-2026

Administra la lógica de negocio de línea de crédito corporativa sobre los datos guardados en Wallet CRUD. Permite crear cupos, consultar saldos, consumir cupo al crear órdenes, devolver o ajustar consumo, registrar movimientos de auditoría y notificar actualizaciones por RabbitMQ cuando hay refund.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: backoffice/servicios corporativos para alta, consulta y ajustes de línea de crédito; `business-bookings` para devolución de cupo vía `PUT /v2/corporate/credit-line`.
- **Llamo a**: `sky-ms-crud-wallet` por HTTP para leer, crear y actualizar líneas de crédito y movimientos.
- **Llamo a**: `wallet-credit-line-ms` por HTTP para recalcular `consumedAmount` en débitos o disminuciones.
- **Downstream de mí**: RabbitMQ `creditLine-processed` con routing key `creditLine.update` cuando una actualización trae `idRefund`.
- **Storage real**: no tiene schemas/gateways propios; los datos viven detrás de `sky-ms-crud-wallet`.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: `@nestjs/axios` 2.x
- Mensajería: `amqp-ts` 1.8.0 para publicación RabbitMQ manual
- Auth: `@skyairline/lib-auth` 3.1.4 como `APP_GUARD`, más guards locales para token corporativo y SSO
- Config: `@skyairline/lib-microservice-core` 2.5.1 + `ConfigurationScheduleModule`
- Puerto local: `3001` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `GetByIDCreditLineInteractor` | `GET /credit-line/:id` | Busca la línea en `sky-ms-crud-wallet` y devuelve vista de saldo total, disponible, usado, moneda y estado. |
| `QueryCreditLineInteractor` | `POST /credit-line/query` | Proxy de búsqueda de líneas de crédito en Wallet CRUD, transformando filtros de cliente a la estructura esperada por el storage. |
| `CreateCreditLineInteractor` | `POST /credit-line` | Crea una línea con `consumedAmount = 0` y registra movimiento `CREATE`. |
| `CreateOrderCreditLineInteractor` | `POST /credit-line/create/order`, `/credit-line/v2/create/order`, `/credit-line/v2/create/order/sso` | Valida línea activa, moneda y disponibilidad; recalcula consumo, actualiza Wallet CRUD y registra movimiento `CONSUME`. Si falla el movimiento intenta rollback del débito. |
| `UpdateCreditLineInteractor` | `PUT /credit-line`, `PUT /v2/corporate/credit-line` | Ejecuta acciones `ASSIGNMENT`, `ADD`, `SUBSTRACT`, `ENABLE`, `DISABLE` y `REFUND`; actualiza Wallet CRUD, registra movimiento y publica evento si hay refund. |
| `CreateMovementCreditLineInteractor` | Uso interno post-create/order/update | Crea auditoría de movimiento en `credit-line-report/create`, adaptando datos de empresa o sucursal. |
| `QueryCreditLineReportInteractor` | `POST /credit-line-report/query` | Consulta reportes/movimientos de línea de crédito en Wallet CRUD. |

---

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `GET` | `/credit-line/:id?is_branchOffice=0|1` | `AuthCloudGuard` global + scope `read:credit-line-id` | Consulta saldo de empresa o sucursal. |
| `POST` | `/credit-line/query` | `AuthCloudGuard` global + scope `read:credit-lines` | Busca líneas por `_id`, moneda, estado o datos de cliente. |
| `POST` | `/credit-line` | `AuthCloudGuard` global + scope `write:credit-line` | Crea línea de crédito y movimiento `CREATE`. |
| `POST` | `/credit-line/create/order` | `AuthCloudGuard` global + `JwtCorpoAuthGuard`; sin scope específico | Consume cupo con token corporativo usando `businesstoken` o `authorization`. |
| `POST` | `/credit-line/v2/create/order` | `AuthCloudGuard` global + scope `write:create-order` | Consume cupo en flujo v2 sin guard local adicional. |
| `POST` | `/credit-line/v2/create/order/sso` | `AuthCloudGuard` global + `JwtSsoTokenAuthGuard`; scope `write:create-order-sso` | Consume cupo validando token SSO con `JWT_GROUP_PUBLIC_KEY`. |
| `PUT` | `/credit-line` | `AuthCloudGuard` global + scope `update:credit-line` | Ajusta monto/estado/consumo de línea de crédito. |
| `PUT` | `/v2/corporate/credit-line` | `AuthCloudGuard` global + `JwtCorpoAuthGuard` | Endpoint usado por servicios corporativos, por ejemplo `business-bookings`, para devolver o ajustar cupo. |
| `POST` | `/credit-line-report/query` | `AuthCloudGuard` global | Consulta movimientos de línea de crédito. |

---

## RabbitMQ

### Publica

| Exchange | Routing Key | Payload shape | Cuándo |
|----------|-------------|---------------|--------|
| `creditLine-processed` | `creditLine.update` | `{ messageId, publisher: "WALLET-CREDIT-LINE-BL", event: "creditLineEdited", published, data: { ...creditLine, refundId, reconciliedAmount } }` | Solo cuando `UpdateCreditLineInteractor` recibe `idRefund`. |

Notas:

- El exchange se declara con tipo `fanout` si `EXCHANGE_TYPE` no existe en config.
- `publishMessage()` devuelve `false` si falla, pero `UpdateCreditLineInteractor` no espera ni valida ese resultado.
- No consume mensajes RabbitMQ.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `sky-ms-crud-wallet` | `client.crud-wallet.uri` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` | CRUD de líneas y reportes: `credit-line/query`, `credit-line/find/params`, `credit-line/create`, `credit-line/update`, `credit-line-report/query`, `credit-line-report/create`. |
| `sky-ms-crud-wallet` | `client.crud-wallet.uri` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` | Consulta directa `GET /credit-line/:id?isBranchOffice=<0|1>` aunque ese endpoint no esté listado explícitamente en YAML. |
| `wallet-credit-line-ms` | `client.credit-line-ms.uri` | `http://wallet-credit-line-ms-auto-deploy.wallet-credit-line-ms.svc.cluster.local:4000` | `PUT /credit-line/recalculate-available` para recalcular `consumedAmount` en consumo o disminución. |

---

## Variables de entorno y configuración relevante

```text
client.crud-wallet.uri                                   # sky-ms-crud-wallet
client.crud-wallet.endpoints.query                       # credit-line/query
client.crud-wallet.endpoints.find                        # credit-line/find/params
client.crud-wallet.endpoints.create                      # credit-line/create
client.crud-wallet.endpoints.update                      # credit-line/update
client.crud-wallet.endpoints.report                      # credit-line-report/query
client.crud-wallet.endpoints.report-create-movement      # credit-line-report/create
client.credit-line-ms.uri                                # wallet-credit-line-ms
client.credit-line-ms.endpoints.recalculate              # credit-line/recalculate-available
client.rabbit.uri                                        # RabbitMQ wallet/development
client.rabbit.exchange                                   # creditLine-processed
client.rabbit.update-routing-key                         # creditLine.update
JWT_CORPO_SECRET                                         # valida token corporativo
JWT_GROUP_PUBLIC_KEY                                     # valida token SSO de grupos
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Caller as Portal/servicio corporativo
    participant BL as wallet-credit-line-bl
    participant CRUD as sky-ms-crud-wallet
    participant Calc as wallet-credit-line-ms
    participant Rabbit as RabbitMQ creditLine-processed

    Caller->>BL: POST /credit-line/v2/create/order { businessId, amount, currency }
    BL->>CRUD: GET /credit-line/:businessId?isBranchOffice=0|1
    CRUD-->>BL: línea { amount, consumedAmount, currency, is_active }
    BL->>BL: Valida línea activa, moneda y cupo disponible
    BL->>Calc: PUT /credit-line/recalculate-available { amount, creditLine }
    Calc-->>BL: consumedAmount recalculado
    BL->>CRUD: PUT credit-line/update
    BL->>CRUD: POST credit-line-report/create tipo CONSUME
    alt falla crear movimiento
        BL->>CRUD: PUT credit-line/update rollback consumedAmount original
    end
    BL-->>Caller: Credit Line Order created

    Caller->>BL: PUT /v2/corporate/credit-line action REFUND/ADD
    BL->>CRUD: GET línea
    BL->>CRUD: PUT credit-line/update con consumedAmount ajustado
    BL->>CRUD: POST credit-line-report/create tipo REFUND/ADD
    opt idRefund presente
        BL-->>Rabbit: creditLineEdited routing creditLine.update
    end
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `<workspace>/configuration-qa-k8s/wallet-credit-line-bl.yml`.

---

## Notas especiales

- El README local es el starter de NestJS y no describe el dominio de línea de crédito.
- Aunque el repo depende de Mongoose y tiene `PersistenceConfiguration`, `InfraestructureModule` no registra `MongooseModule` ni hay schemas/gateways; la persistencia está delegada a `sky-ms-crud-wallet`.
- `POST /credit-line/v2/create/order` no usa `JwtCorpoAuthGuard` ni `JwtSsoTokenAuthGuard`; queda protegido por `AuthCloudGuard` global y el scope declarado.
- `JwtCorpoAuthGuard` valida que el token tenga la empresa del body (`businessId` o `id`) y solo setea `sessionData.mail` para `/v2/corporate/credit-line`.
- El YAML QA contiene secretos JWT, llave pública SSO y credenciales RabbitMQ en claro.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | La publicación Rabbit de refund no se espera ni se valida; si falla, el endpoint igual responde exitoso después de actualizar Wallet CRUD. | `src/microservice/application-core/credit-line/use-cases/update-credit-line.interactor.ts` | `await` al publish y decidir política de error/retry o registrar fallo persistente. |
| Media | `EventBus` usa fallback `url_rabbit = 'datos'`; si falta configuración puede intentar declarar exchange sobre una conexión inválida. | `src/microservice/infraestructure/microservice-clients/event-bus/index.ts` | Fallar temprano con error de configuración explícito. |
| Media | `client.crud-wallet.endpoints.find` está configurado y existe `getByParamsCreditLine()`, pero no aparece usado por los interactors actuales. | `src/microservice/infraestructure/microservice-clients/http/wallet-crud-api.client.ts` | Eliminar si es legado o documentar el consumidor esperado. |
