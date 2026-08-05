# sky-ms-crud-wallet
> Versión: 2.3.0 | Última actualización: 01-05-2026

Servicio de persistencia y configuración operativa para Wallet. Guarda pagos, métodos de pago, links, líneas de crédito, tasas, catálogos, movimientos, reportes y datos auxiliares que usan checkout, backoffice y flujos corporativos. También consume eventos de RabbitMQ para tasas, actualizaciones pendientes y datos bancarios de reembolsos.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `sky-ms-wallet` (persistencia de pagos y configuración), `sky-ms-wallet-bo` (operación/backoffice/reportes), `wallet-credit-line-bl` (líneas y reportes de crédito), flujos de payroll/reembolsos que consultan balances y cuentas bancarias.
- **Llamo a**: `auth-api` para logs y autorización cuando se configuran scopes, `wallet-giftcard-ms`, `wallet-skycash-ms`, `travel-bank-account-management-ms`, `wallet-loyalty-payment-management-ms`, `wallet-crud-config-il`, `notification-ms`.
- **Upstream mío**: RabbitMQ queue `wallet-crud-ms` con eventos `oanda-exchange-extraction`, `walletUpdatePending`, `refundApprovedSernac`, `refundApprovedCompensation`.
- **Downstream de mí**: MongoDB Wallet (`Payment`, `Payment_method`, `Credit_lines`, `Rates`, `Links`, etc.) y servicios externos de rollback/expiración.

---


---

## Stack

- Runtime: Node.js 18 + TypeScript
- HTTP: Express 4.17.1 con routers manuales
- Base de datos: MongoDB vía Mongoose 8.7.0
- Mensajería: `amqplib` directo
- Config: `@skyairline/lib-microservice-core` con recarga cada 30 minutos
- Auth/logging: middleware local `authCloud` contra Auth API
- Puerto local: `5002` en `npm run dev`, fallback runtime `5000`

---

## Use Cases

| Caso | Trigger | Descripción |
|------|---------|-------------|
| CRUD de pagos | `/payment/*` | Crea pagos con `_id` UUID, estado inicial `CREATED`, normaliza payor corporativo, consulta por `_id`, `gateway_id`, `pnr`, filtros/aggregates y actualiza estado, registry o pasajeros. |
| Configuración de aplicaciones | `/application/*` | Administra apps/mercados de Wallet, flags de wallet/refunds/RUC, mensajes de voucher/giftcard, llaves públicas y configuración por rol wallet. |
| Métodos de pago y catálogos | `/payment-method`, `/currency`, `/fop`, `/iva`, `/sale-channel`, `/error-code`, `/exchange`, `/deuna` | Mantiene catálogos consumidos por checkout, backoffice y reglas de pago. |
| Links de pago | `/link/*` | Persiste links, estado, PNR, monto, moneda, stage, redirección y metadatos usados por Payment Link/Backoffice. |
| Crédito corporativo | `/credit-line/*`, `/credit-line-report/*` | Guarda cupos por negocio o sucursal y movimientos/reportes usados por `wallet-credit-line-bl`. |
| Reportes y conciliación | `/query-report`, `/sftp-payment`, `/report-cleo`, `/account-balance` | Persiste solicitudes de reportes, pagos SFTP, reportes Cleo y expone consultas/csv de movimientos. |
| Expiración de pagos | `/job/update-sf-be-payment-status`, `/payment/update-status-job` | Busca pagos viejos `CREATED/PENDING`, cambia estados a expirados y revierte giftcard, SkyCash, TravelBank y loyalty si corresponde. |
| Ingesta de tasas | RabbitMQ `oanda-exchange-extraction` | Convierte mensaje Oanda en documento `Rates`. |
| Actualización pendiente | RabbitMQ `walletUpdatePending` | Ejecuta request HTTP dinámico `{ method, url, payload }` recibido en el evento. |
| Cuentas bancarias de reembolso | RabbitMQ `refundApprovedSernac` / `refundApprovedCompensation` | Upsert de cuenta bancaria por `accountNumber`, `bank` y `userIdentifier`. |

---

## HTTP API

El servicio monta routers Express directamente bajo la raíz del host. Todos los controladores revisados usan `authCloud([])`, que no valida token ni scopes porque el middleware hace `next()` cuando la lista está vacía.

| Recurso | Endpoints principales | Descripción |
|---------|----------------------|-------------|
| `/payment` | `POST /query`, `GET /:id`, `GET /gateway-id/:gateway_id`, `POST /query-one`, `POST /query-aggregate`, `POST /create`, `PUT /update`, `PUT /update/status`, `POST /all`, `GET /pnr/:pnr`, `POST /update-status-job`, `PUT /registry-id/:registry_id`, `POST /refund/query-one`, `POST /update-passengers` | Lectura/escritura del documento de pago y tareas de reconciliación o actualización masiva. |
| `/application` | `POST /query`, `GET /:id`, `GET /:id/wallet`, `GET /public-key/:key`, `POST /create`, `PUT /update` | Configuración de aplicaciones/mercados y llaves públicas. |
| `/payment-method` | `GET /:id`, `GET /`, `POST /create`, `PUT /update`, `POST /query` | Catálogo de métodos y credenciales de gateway almacenadas en Mongo. |
| `/link` | `POST /query`, `POST /get`, `GET /get-by-url`, `POST /create`, `PUT /update` | Links de pago y expiración/consumo. |
| `/credit-line` | `POST /query`, `GET /:id`, `GET /find/params`, `POST /create`, `PUT /update` | Cupo corporativo; `GET /:id` cambia filtro si `isBranchOffice=1`. |
| `/credit-line-report` | `POST /query`, `POST /create` | Movimientos o auditoría de cupo. |
| `/rate` | `POST /query`, `POST /alertRates`, `POST /get`, `POST /getByCurrency`, `POST /create`, `PUT /update`, `GET /all` | Tasas de cambio y alerta de conversiones faltantes. |
| `/exchange`, `/currency`, `/fop`, `/iva`, `/sale-channel`, `/error-code`, `/deuna` | CRUD/query por catálogo | Catálogos de operación Wallet. |
| `/account-balance` | `GET /`, `GET /csv`, `GET /movement` | Consulta movimientos/balances y exportación CSV. |
| `/query-report`, `/sftp-payment`, `/report-cleo`, `/skycash`, `/token`, `/message-event`, `/job` | Endpoints específicos | Reportes, cargas SFTP, payroll Cleo, SkyCash legacy, tokens externos, eventos y jobs manuales. |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key / Event | Payload shape | Handler |
|-------|----------|---------------------|---------------|---------|
| `wallet-crud-ms` | No declara exchange; `assertQueue(queue)` | `event: oanda-exchange-extraction` | `{ event, data: { exchangeRate: { fromCurrency, toCurrency, exchangeDate, exchangePriceBid, exchangePriceAsk, exchangePriceMidpoint } } }` | `createManyRateUseCase` crea un documento `Rates`. |
| `wallet-crud-ms` | No declara exchange; `assertQueue(queue)` | `event: walletUpdatePending` | `{ event, data: { body: { method, url, payload } } }` | `updatePending` ejecuta un `POST` o `PUT` a la URL indicada. |
| `wallet-crud-ms` | No declara exchange; `assertQueue(queue)` | `event: refundApprovedSernac` | `{ event, metadata: { userIdentifier }, data/body: { payorRefund } }` | `createUserBankAccountsUseCase` upsert en `UserBankAccounts`. |
| `wallet-crud-ms` | No declara exchange; `assertQueue(queue)` | `event: refundApprovedCompensation` | Mismo shape que Sernac | `createUserBankAccountsUseCase`. |

El YAML QA también define `EXCHANGE_UPDATE_PENDING=wallet-walletUpdatePending` y `MQ_QUEUE_UPDATE_PENDING=walletUpdatePending`, pero el bootstrap actual solo llama `initSuscribers()` sobre `MQ_QUEUE_WALLET_CRUD`; el helper de exchange `subscribers-exchange.ts` no está cableado en `app.ts`.

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|------------------|
| `Payment` | `_id`, `order_id`, `registry_id`, `pnr`, `channel`, `amount`, `currency`, `payment_method_id`, `card_number`, `transaction_date`, `status`, `wallet_status`, `gateway_id`, `business_id`, `method`, `application_id`, `metadata`, `payor`, `vouchers`, `refund_status`, `accertify_notified`, `sales_order_id` | Crea por defecto `CREATED`; jobs consultan `CREATED`/`PENDING` y escriben `EXPIRED`/`EXPIRED_PENDING`; `refund_status` default `CREATED`. |
| `Payment_method` | `_id`, `name`, `type`, `logo`, `slug`, `public_key`, `gateway_id`, `base_url`, `private_key`, `access_token_url`, `query_base_url`, `merchant_id`, `merchant_key`, `multi_currencies` | `is_active` boolean. |
| `Application` | `_id`, `wallet_active`, `wallet_v2_active`, `refunds_v2_active`, `ruc_active`, `tributary_active`, `key`, mensajes voucher/giftcard, configuración de métodos | Flags booleanos por app/mercado. |
| `Links` | `_id`, `user`, `full_name`, `pnr`, `home_market`, `email`, `amount`, `currency`, `status`, `link`, `stage`, `channel`, `redirection_url`, `metadata`, `consumption_date`, `transaction_date` | Enum `LinkStatus` en interfaz local. |
| `Credit_lines` | `_id`, `is_active`, `amount`, `consumedAmount`, `currency`, `business.id`, `business.documentNumber`, `business.branch_office` | `is_active` boolean; saldo usado vive en `consumedAmount`. |
| `Credit_lines_report` | `_id`, `client_document`, `client_name`, `transaction_date`, `amount`, `currency`, `type`, `detail`, `userEmail`, `isBranchOffice`, `businessId`, `headers` | Sin enum visible. |
| `Rates` | `_id`, `base_currency`, `quote_currency`, `date`, `bid_value`, `ask_value`, `mid_value` | Sin estado; se ingesta desde Oanda/Rabbit. |
| `UserBankAccounts` | `_id`, `name`, `lastname`, `documentNumber`, `bank`, `accountType`, `accountNumber`, `userIdentifier` | Upsert por cuenta/banco/usuario. |
| `Query_report` | `_id`, `query`, `type`, `status`, `url_file`, `author` | `PENDING`, `DONE`, `FAILED`. |
| Otras colecciones | `Currency`, `Fop`, `Iva`, `Exchanges`, `Error_code`, `SftpPayment`, `Movement`, `Monitor`, `SkyCash`, `Token`, `Message`, `UsersPayrollCleo`, `UsersRefundedCleo`, `BulkCreationTravelVouchers`, `TemplatebulkCreationTravelVouchers`, `DeunaCountry` | Catálogos/reportes auxiliares. |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `auth-api` | derivado por `ENVIRONMENT=DEV` | `https://auth-api-qa.skyairline.com` | Logs (`/auth/logs/*`) y autorización solo si el controller envía scopes no vacíos. |
| `wallet-giftcard-ms` | `GIFTCARD_MS_URL` | `http://wallet-giftcard-ms-auto-deploy.wallet-giftcard-ms.svc.cluster.local:4000` | `PUT /giftcard/rollback` al expirar pagos giftcard/travel-voucher. |
| `wallet-skycash-ms` | `WALLET_SKYCASH_MS_URL` | `https://wallet-skycash-ms-qa.skyairline.com` | `PUT /wallet/movements/expire` para movimientos SkyCash legacy. |
| `travel-bank-account-management-ms` | `TRAVEL_BANK_ACCOUNT_MANAGEMENT_MS` | `http://travel-bank-account-management-ms-auto-deploy.travel-bank-account-management-ms.svc.cluster.local:3000` | `PUT /orders/expire-movements` al expirar pagos TravelBank. |
| `wallet-loyalty-payment-management-ms` | `WALLET_LOYALTY_PAYMENT_MS_URL` | `http://wallet-loyalty-payment-management-ms-auto-deploy.wallet-loyalty-payment-management-ms.svc.cluster.local:3000` | `POST /orders/revert` para rollback de pagos SKP. |
| `wallet-crud-config-il` | `WALLET_CRUD_CONFIG_IL_URL` | `http://wallet-crud-config-il-auto-deploy.wallet-crud-config-il.svc.cluster.local:4000` | `POST /graphql` para variables `RATES_CURRENCIES` y `EMAILS_NOTIFICATION_RATES_CURRENCIES`. |
| `notification-ms` | `NOTIFICATIONS_MS_URL` | `http://notification-ms-auto-deploy.notification-ms.svc.cluster.local:3000` | `POST /v1/mail/sendMailHTML` para alerta de tasas faltantes. |

---

## Variables de entorno relevantes

```text
MONGODB_URL                                      # Mongo principal de Wallet CRUD
APP_LOGGING_KEY / AUTH_API_KEY / AUTH_API_TOKEN # auth-api/logging
URL_RABBIT                                      # conexión RabbitMQ
MQ_QUEUE_WALLET_CRUD                            # wallet-crud-ms
EVENTS.RATE_EXTRACTOR_EVENT_NAME                # oanda-exchange-extraction
EVENTS.UPDATE_PENDING_EVENT_NAME                # walletUpdatePending
EVENTS.USER_BANK_ACCOUNT_SERNAC_EVENT_NAME      # refundApprovedSernac
EVENTS.USER_BANK_ACCOUNT_COMPENSATION_EVENT_NAME # refundApprovedCompensation
GIFTCARD_MS_URL / GIFTCARD_API_KEY / GIFTCARD_API_TOKEN
TRAVEL_BANK_ACCOUNT_MANAGEMENT_MS / TRAVEL_BANK_API_KEY / TRAVEL_BANK_API_TOKEN
WALLET_SKYCASH_MS_URL
WALLET_LOYALTY_PAYMENT_MS_URL
WALLET_CRUD_CONFIG_IL_URL
RATES_CURRENCIES_NAME
EMAILS_NOTIFICATION_RATES_NAME
NOTIFICATIONS_MS_URL
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as sky-ms-wallet
    participant CRUD as sky-ms-crud-wallet
    participant DB as Mongo Wallet
    participant BO as sky-ms-wallet-bo
    participant CL as wallet-credit-line-bl
    participant EXT as Servicios externos

    WAL->>CRUD: POST /payment/create
    CRUD->>DB: Inserta Payment status CREATED
    WAL->>CRUD: PUT /payment/update o PUT /payment/registry-id/:registry_id
    CRUD->>DB: Actualiza estado, PNR, metadata Sabre o pasajeros
    BO->>CRUD: GET/POST reportes, links, payment-method, query-report
    CRUD->>DB: Consulta y persiste operación Backoffice
    CL->>CRUD: /credit-line/* y /credit-line-report/*
    CRUD->>DB: Lee/actualiza cupo corporativo
    BO->>CRUD: POST /job/update-sf-be-payment-status
    CRUD->>DB: Busca pagos CREATED/PENDING expirables
    CRUD->>EXT: Rollback giftcard, SkyCash, TravelBank, loyalty
    CRUD->>DB: Marca EXPIRED o EXPIRED_PENDING
```

### Flujo Rabbit de tasas y reembolsos

```mermaid
sequenceDiagram
    participant RAB as RabbitMQ wallet-crud-ms
    participant CRUD as sky-ms-crud-wallet
    participant DB as Mongo Wallet
    participant LOG as auth-api logs

    RAB-->>CRUD: event oanda-exchange-extraction
    CRUD->>DB: Inserta Rates
    CRUD->>LOG: Log SUCCESS/VALIDATION ERROR
    RAB-->>CRUD: event refundApprovedSernac/Compensation
    CRUD->>DB: Upsert UserBankAccounts
    CRUD->>LOG: Log resultado
```

---

## Setup local

```bash
npm install
npm run dev
npm test
npm run build-ts
```

Variables: ver `configuration-qa-k8s/wallet-crud-ms-qa.yml`. El `README.md` solo contiene título/badge, sin pasos de setup reales.

---

## Notas especiales

- Aunque el paquete se llama `wallet-crud-ms`, el remote y la carpeta local son `sky-ms-crud-wallet`. En documentación cross-repo aparecen también nombres históricos como `ms-crud-wallet`.
- El `package.json.repository.url` todavía apunta a `sky-wallet-api.git`, distinto del remote real `sky-ms-crud-wallet.git`.
- Hay un config separado `wallet-crud-config-il`, desplegado como servicio GraphQL de variables por DB; no es el mismo runtime que este CRUD.
- El detector reporta NestJS por dependencias, pero no hay controllers Nest; la app real es Express con routers manuales y Mongoose models.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | Los controllers usan `authCloud([])`; con lista vacía el middleware salta autorización y ejecuta `next()`. Esto deja rutas de lectura/escritura críticas protegidas solo por red/API gateway si existe. | `controllers/*.ts`, `application/services/auth-cloud/middlewares/auth-cloud.ts:19-21` | Definir scopes reales por recurso o documentar explícitamente que la seguridad se delega a infraestructura. |
| Alta | `updatePending` ejecuta un `POST` o `PUT` contra una URL recibida desde RabbitMQ sin allowlist ni validación de destino. | `application/usecases/update-pending/index.ts:4-8` | Validar origen/destino, limitar hosts internos permitidos y registrar auditoría del request. |
| Media | El consumer principal hace `ack` antes de parsear y ejecutar el handler; si el JSON o caso de uso falla, el mensaje ya fue confirmado. | `controllers/mq-controller.ts:18-28` | Confirmar después de procesar correctamente o usar retry/DLX. |
| Media | El helper de exchange consume con `{ noAck: true }` y además no está cableado desde `app.ts`; los eventos `EXCHANGE_UPDATE_PENDING`/`MQ_QUEUE_UPDATE_PENDING` del YAML parecen configuración huérfana o legacy. | `controllers/amqp-controller.ts:21-62`, `app.ts:10` | Confirmar si sigue en uso; si se reactiva, agregar ack/retry y wiring explícito. |
| Media | En ambiente no productivo se imprime la URL completa de Mongo al conectar, incluyendo credenciales si la config las trae embebidas. | `loaders/mongo.ts:24-31` | Enmascarar usuario/password antes de loguear. |
| Media | El YAML QA contiene llaves Auth API, Giftcard y TravelBank en claro; además comenta URLs Mongo con usuario/password. | `configuration-qa-k8s/wallet-crud-ms-qa.yml` | Migrar secretos a K8s Secrets/Secret Manager y dejar solo referencias. |
