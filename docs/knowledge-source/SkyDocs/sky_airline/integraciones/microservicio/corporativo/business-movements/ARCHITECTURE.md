# business-movements
> Versión: 2.0.0 | Última actualización: 30-04-2026

Registra movimientos de compra corporativa cuando Wallet informa una orden pagada y entrega una vista consultable para el portal corporativo. Enriquece cada movimiento con datos del pagador desde `business-users`, guarda errores de procesamiento por 14 días y restringe la consulta por empresa/sucursal según el rol del usuario.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: portal corporativo por HTTP `GET /movements`.
- **Upstream mío**: `sky-ms-wallet` y publicadores de pagos/órdenes que emiten en RabbitMQ `wallet-order-settled` con routing keys corporativas.
- **Llamo a**: `business-users` por HTTP para obtener datos del pagador y las sucursales visibles por usuario.
- **Downstream de mí**: MongoDB `business_movements_qa_db.movements` y `business_movements_qa_db.movement-error-messages`.

---


---

## Stack

- Runtime: Node.js 22 + NestJS 10.4.15
- Base de datos: MongoDB/Mongoose 8.9.5, colecciones `movements` y `movement-error-messages`
- Mensajería: `@golevelup/nestjs-rabbitmq` 5.7.0
- HTTP: `@nestjs/axios` 3.1.3
- Auth: `@skyairline/lib-auth` 4.1.2 + Passport JWT
- Config: `@skyairline/lib-microservice-core` 3.3.0 + `ConfigurationScheduleModule`
- Puerto local: `3000` en `.env.local`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `RegisterMovementInteractor` | RabbitMQ `wallet-order-settled` | Valida el mensaje de pago, obtiene el perfil del pagador en `business-users`, extrae la etapa desde `paymentDetails[0].reference` y persiste el movimiento pagado. |
| `GetMovementsInteractor` | `GET /movements` | Consulta movimientos por empresa; para roles operativos limita la respuesta a sucursales del usuario consultando `business-users`. |

---

## HTTP API

**Base path**: `/movements`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `GET` | `/movements` | `AuthGuard('jwt')`; scope `read:movements`; roles declarados `BUSINESS_ADMIN`, `ADMIN`, `PAYER`, `BUYER` | Devuelve movimientos paginados/filtrados por empresa del header `business`. Acepta `search`, `page`, `limit`, `paginate` y `filters` como query params. |

Filtros y ordenamiento implementados:

- Búsqueda global por `pnr`.
- Rango `filters.datePaid` con formato `yyyy-MM-dd`.
- Orden por `payor`, `datePaid`, `pnr`, `date_paid`, `stage`, `status`, `amount` o `fop`.
- Para `BUYER`, `PAYER` y `ADMIN`, agrega filtro por sucursales devueltas por `GET /user/branchoffices/main-data`.

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `CORP-BusinessMovement` | `wallet-order-settled` | `corporate-is`, `payment_link-is`, `corporate-mmb`, `payment_link-mmb`, `corporate-mf`, `payment_link-mf` | `{ messageId, publisher, event, published, data: { pnr, paymentDetails[] } }` | `MovementSubscriber.movementRegister()` |

Payload esperado de `paymentDetails[0]`:

```text
{
  fop,
  amount,
  currency,
  datePaid,
  reference,
  metadata: {
    corporate_info: {
      businessId,
      branchOfficeId,
      extraInfo: { payorId, businessLine? }
    }
  }
}
```

Notas:

- `allowNonJsonMessages: true`; si llega texto u otro tipo no objeto, el mensaje se registra en `movement-error-messages` con razón `NOT_JSON`.
- No publica eventos. Los errores de validación o procesamiento quedan persistidos en MongoDB, no enviados a DLX propio visible en código.
- El YAML QA contiene `rabbit-mq.uri`, pero `RabbitConfiguration` construye la URI desde variables `RABBITMQ_PROTOCOL`, `RABBITMQ_HOSTNAME`, `RABBITMQ_USERNAME`, `RABBITMQ_PASSWORD` y `RABBITMQ_VHOST`.

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|------------------|
| `movements` | `pnr`, `business_id`, `branch_office_id`, `amount`, `currency`, `stage`, `fop`, `status`, `date_paid`, `payor`, `created_at`, `updated_at` | `PAID`, `UNPAID`; el flujo actual crea movimientos con `PAID`. |
| `movement-error-messages` | `message`, `reason`, `description`, `timestamp` | `NOT_JSON`, `INVALID_MESSAGE`, `PROCESSING_ERROR`, `UNKNOWN_ERROR`, `JSON_PARSE_ERROR`. |

Notas:

- `movement-error-messages.timestamp` tiene TTL de 14 días.
- `stage` se deriva con `reference.split('-').pop()`, por lo que depende del formato de referencia enviado por Wallet.
- `currency` se acota a `PTS`, `CLP`, `USD` en utilidades locales.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `business-users` | `clients.business-users.uri` | `https://business-users-qa.skyairline.com` | `GET /profiles/:payorId` al registrar movimiento para completar nombre/apellido del pagador. |
| `business-users` | `clients.business-users.uri` | `https://business-users-qa.skyairline.com` | `GET /user/branchoffices/main-data?businessId=<id>&showAll=true` al consultar movimientos con roles `BUYER`, `PAYER` o `ADMIN`. |

---

## Variables de entorno y configuración relevante

```text
rabbit-mq.uri                                      # URI completa en YAML QA; no es la fuente directa del RabbitConfiguration actual
mongo.uri                                          # conexión MongoDB de business_movements_qa_db
jwt.secret                                         # secreto para token corporativo
clients.retry-time                                 # 3000 en QA
clients.retry-count                                # 3 en QA
clients.http.timeout                               # 30000 en QA
clients.business-users.uri                         # https://business-users-qa.skyairline.com
clients.business-users.endpoints.profile-internal  # /profiles
clients.business-users.endpoints.get-user-branchoffices # /user/branchoffices/main-data
RABBITMQ_PROTOCOL / RABBITMQ_HOSTNAME / RABBITMQ_USERNAME / RABBITMQ_PASSWORD / RABBITMQ_VHOST
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Wallet as sky-ms-wallet / pagos
    participant Rabbit as RabbitMQ wallet-order-settled
    participant BMOV as business-movements
    participant BU as business-users
    participant Mongo as Mongo business_movements
    participant Portal as Portal corporativo

    Wallet-->>Rabbit: wallet-order-settled corporate-is/payment_link-is/etc.
    Rabbit-->>BMOV: CORP-BusinessMovement
    BMOV->>BMOV: Valida RegisterMovementMessageDTO
    BMOV->>BU: GET /profiles/:payorId
    BU-->>BMOV: { firstName, lastName }
    BMOV->>Mongo: insert movements status PAID

    Portal->>BMOV: GET /movements?filters... (token + business)
    BMOV->>BMOV: Lee empresa/rol desde token
    opt Rol BUYER/PAYER/ADMIN
        BMOV->>BU: GET /user/branchoffices/main-data
        BU-->>BMOV: sucursales visibles
    end
    BMOV->>Mongo: aggregate movements por business/sucursales/filtros
    BMOV-->>Portal: movimientos paginados
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `<workspace>/configuration-qa-k8s/business-movements.yml` y `.env.local` para RabbitMQ local.

---

## Notas especiales

- El README local sigue siendo el template de GitLab; no explica el contrato Rabbit ni la consulta de movimientos.
- El cliente `BusinessUsersClient.getUserBranchOffices()` captura errores y devuelve `[]`; ante falla de `business-users`, un usuario con rol operativo puede recibir lista vacía sin distinguir error real de ausencia de sucursales.
- La colección de errores es importante para soporte: los mensajes inválidos no fallan el subscriber hacia afuera, quedan auditados en MongoDB por 14 días.
- El YAML QA y `.env.local` contienen credenciales de RabbitMQ, MongoDB y headers internos en claro.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `GET /movements` declara `@Roles(...)`, pero el controller solo aplica `AuthGuard('jwt')`; `RolesGuard` existe en el repo pero no se usa en el endpoint. | `src/microservice/user-interface/controllers/movements.controller.ts` | Agregar `RolesGuard` si la restricción por rol debe aplicarse a nivel HTTP. |
| Media | `GetMovementsInteractor` usa `INTERNAL_ERROR_GET_MOVEMENTS_INTERACTOR`, pero `AppModule` no carga esa key desde `log-manager.get-movements-interactor`. | `src/microservice/app.module.ts` | Mapear la propiedad faltante para evitar respuestas con mensaje `undefined`. |
| Media | El YAML QA declara `rabbit-mq.uri`, pero la configuración Rabbit activa ignora esa key y usa variables de entorno separadas. | `src/microservice/infraestructure/configuration/rabbit.configuration.ts` | Unificar fuente de configuración o documentar explícitamente el override por env. |
