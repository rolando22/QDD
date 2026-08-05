# sky-ms-wallet-bo
> Versión: 2.5.0 | Última actualización: 29-04-2026

Backend de backoffice de Wallet. Recibe las operaciones del portal interno para administrar configuración, reportes, links de pago, Gift Cards, nóminas y conciliaciones, y delega la persistencia/procesamiento a servicios Wallet especializados.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `portal_wallet_back_office` vía APIM `/wallet-bo/*`, `initial-sale-registry-management` para consultas Wallet BO, procesos internos que publican mensajes en la queue `wallet`.
- **Llamo a**: `sky-ms-crud-wallet`/`wallet-ms-crud` (CRUD operativo y reportes), `notification-ms`, `process-payment-link-bl`, `wallet-crud-config-il`, `wallet-pnr-duration-ms`, `wallet-payroll-ms`, `wallet-release-strategy-ms`, `wallet-giftcard-ms`, PSS legacy, S3, Banco Estado SFTP.
- **Consumo de**: RabbitMQ queue `wallet`; procesa `payrollConfirmCompensation` o mensajes de link de pago.
- **Publico a**: RabbitMQ exchange `wallet-boProcessed` con routing key `COMPENSATION`; exchange `wallet-bo-paymentLinkCreated`/`EXCHANGE_NAME_PAYMENT_LINK` aparece configurado para flujo de links.
- **Downstream de mí**: persistencia en Wallet CRUD, envío de mails por `notification-ms`, archivos en S3, conciliación de nómina por RabbitMQ, actualizaciones Gift Card.

---


---

## Stack

- Runtime: Node.js 14-era + TypeScript + Express custom
- API: Express routers manuales bajo `/`
- Mensajería: `amqp-ts`
- Jobs: `cron`
- Archivos: AWS S3 + `xlsx` + `multer`
- Auth v1: Auth Cloud `/auth/authorize`
- Auth v2 parcial: `@skyairline/lib-sky-client` `entraIdMiddleware`
- HTTP clients: `superagent`
- Sockets: `socket.io` emite `setLocalData`
- Puerto local/default: `5000`
- Config server: `@skyairline/lib-microservice-core`, app name `wallet-bo-ms`

---

## Use Cases

| Use case | Trigger | Descripción |
|----------|---------|-------------|
| `CreateApplicationUsecase`, `UpdateApplicationUsecase`, `QueryApplicationUsecase` | `/application/*` | Administra aplicaciones Wallet, flags de wallet activo, microfront y assets. |
| `CreatePaymentMethodUsecase`, `QueryPaymentMethod`, `UpdatePaymentMethodUsecase` | `/payment-method/*` | Administra métodos de pago disponibles para Wallet. |
| `CreateCurrencyUseCase`, `UpdateCurrencyUseCase`, `FindCurrencyUseCase` | `/currency/*` | Administra monedas y reglas asociadas. |
| `CreateFopUseCase`, `UpdateFopUseCase`, `QueryFopUseCase` | `/fop/*` | Administra formas de pago y filtros para backoffice. |
| `CreateChargeLinkUseCase` | `POST /link/charge-link` | Genera link de cargo, lo guarda en Wallet CRUD y envía correo al pagador. |
| `sendBookingLinkUseCase` | `POST /ticket/send-booking/link` | Genera link de pago legacy validando monto/moneda contra PSS y envía mail. |
| `sendBookingLinkV2UseCase` | `POST /ticket/v2/send-booking/link` | Consulta `process-payment-link-bl`, crea payment/link y envía mail base, con bypass de mail si llega `bu`. |
| `ReportPaymentUseCase` | `POST /report/generate` | Construye filtros de pagos, oculta PIN según rol y consulta Wallet CRUD. |
| `ReportAccountBalanceUseCase` | `GET /report/account_balance` | Consulta movimientos/saldos, con modo CSV. |
| `ReportCleoUseCase`, `PayrollCleoUseCase` | `/report/report-cleo`, `/report/payroll-cleo` | Reportes CLEO y payroll desde Wallet CRUD. |
| `ReadSftpFileUseCase` | Job cada 12h y `GET /sftp/generate` | Lee archivo Banco Estado por SFTP y registra pagos. |
| `UploadPayrollCompensationUseCase` | `POST /payroll/compensation` | Recibe Excel de nómina, sube a S3 y crea registros de compensación. |
| `CreateReconciledPayrollUseCase` | RabbitMQ `payrollConfirmCompensation` | Genera Excel conciliado, sube a S3, envía mail y publica `payrollCompensationUpdate`. |
| `UploadBulkMigrationCreationUseCase` | bulk travel voucher | Lee Excel masivo y envía lotes a `wallet-giftcard-ms`. |
| `PublishBulkVouchersUseCase` | `POST /bulk/vouchers` | Descarga archivo bulk y dispara creación/actualización masiva de vouchers. |

---

## HTTP API

**Base path runtime desde APIM**: normalmente `/wallet-bo`, montado internamente desde `/`.

| Área | Endpoints principales | Auth | Descripción |
|------|----------------------|------|-------------|
| Aplicaciones | `GET /application/:id`, `POST /application/query`, `POST /application/create`, `POST /application/upload`, `PUT /application/update` | Auth Cloud scopes y v2 Entra ID | CRUD de aplicaciones y assets. |
| Métodos de pago | `POST /payment-method/query`, `POST /payment-method/create`, `PUT /payment-method/update`, `GET /payment-method`, `GET /payment-method/:id` | Auth Cloud scopes y v2 Entra ID | Consulta/alta/edición de medios de pago. |
| Monedas, rates, exchanges | `/currency/*`, `/rate/*`, `/exchange/*` | Mixto: scopes, v2 parcial y algunos `authCloud([])` | Catálogos financieros y multicurrency. |
| FOP, IVA, sale channel, error code | `/fop/*`, `/iva/*`, `/sale-channel/*`, `/error-code/*` | Mixto | Catálogos operativos del portal. |
| Reportes | `POST /report/generate`, `GET /report/account_balance`, `POST /report/indicators`, `POST /report/multicurrency`, `POST /report/fraud`, `POST /report/rates`, `POST /report/exchanges`, `POST /report/abandonments`, `GET /report/report-cleo`, `GET /report/payroll-cleo` | Auth Cloud; v2 solo para algunos endpoints | Reportería de pagos, fraude, abandono, CLEO, nómina y saldos. |
| Links | `POST /link/report`, `POST /link/charge-link` | v1 `authCloud([])`; v2 solo `/link/report` | Reporte y creación de links de cargo manuales. |
| Ticket/PSS | `GET /ticket/get-pnr-wallet`, `POST /ticket/send-booking/link`, `POST /ticket/v2/send-booking/link` | `authCloud([])` | PNR y links de pago de reserva. |
| SFTP y payroll | `GET /sftp/generate`, `POST /sftp/report`, `POST /payroll/compensation`, `GET /payroll/payroll-names`, `GET /payroll/query` | SFTP con scopes; payroll sin middleware visible en rutas | Carga y conciliación de nóminas/pagos. |
| Gift Card / bulk | `/bulk-creation/*`, `/template-bulk-creation/travel-voucher`, `POST /bulk/vouchers` | Parcial | Operación masiva de Travel Vouchers/Gift Cards. |
| Monitor / Sky Cash | `GET /monitor/query`, `POST /skycash/find-all`, `POST /skycash/regularize` | Mixto | Estado actual de métodos y operaciones Sky Cash. |
| Health | `/healthcheck`, `/ready`, `/health`, `/live` | sin auth | Valida jobs y health de Wallet CRUD. |

---

## RabbitMQ

### Consume

| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `wallet` (`LINK_QUEUE_NAME`) | No declarado explícitamente en el consumidor | No usa binding/routing key en código; consume directo de queue | `{ event, data, ... }` | `AmqpConsumerUseCase.getCreatedMessage()` |

Comportamiento:
- Si `messageContent.event === "payrollConfirmCompensation"`, genera Excel conciliado, lo sube a S3, envía mail y publica actualización.
- Para otros mensajes, ejecuta `CreateLinkUseCase` y registra link en Wallet CRUD.
- El consumidor usa `{ noAck: true }`, por lo que no hay retry/ack manual si falla el procesamiento.

### Publica

| Exchange | Routing Key | Payload shape | Cuándo |
|----------|-------------|---------------|--------|
| `wallet-boProcessed` (`EXCHANGE_WALLET_BO`) | `COMPENSATION` | `{ messageId, event: "payrollCompensationUpdate", data: { payrollsCompensationId, resultFileUrl } }` | Después de generar y subir el Excel conciliado de nómina. |
| Configurado: `wallet-bo-paymentLinkCreated` (`EXCHANGE_NAME_PAYMENT_LINK`) | No resuelto en la lectura principal | Link/payment event | La variable existe para flujo de link, pero el publisher concreto no quedó como flujo principal visible. |

---

## Dependencias externas

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `sky-ms-crud-wallet` / Wallet CRUD | `WALLET_MS_CRUD_URL` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` | Persistencia y consulta de aplicaciones, pagos, links, catálogos, reportes, SFTP, Sky Cash y query reports. |
| `auth-api` | derivada por `ENVIRONMENT=DEV` | `https://auth-api-qa.skyairline.com` | Autoriza scopes de rutas v1 con `/auth/authorize`. |
| `notification-ms` | `SKY_MS_NOTIFICATIONS` | `http://notification-ms-auto-deploy.notification-ms.svc.cluster.local:3000` | Envío de mails HTML y template base. |
| `process-payment-link-bl` | `WALLET_PROCESS_PAYMENT_LINK_BL_URL` | `http://process-payment-link-bl-auto-deploy.process-payment-link-bl.svc.cluster.local:3000` | `sendBookingLinkV2UseCase` consulta reserva Sabre normalizada. |
| `wallet-crud-config-il` | `WALLET_CRUD_CONFIG_IL_URL` | `http://wallet-crud-config-il-auto-deploy.wallet-crud-config-il.svc.cluster.local:4000` | Obtiene `PAYMENT_VALIDITY_TIME` para links legacy. |
| `wallet-pnr-duration-ms` | `WALLET_PNR_DURATION_MS` | `https://wallet-pnr-duration-ms-qa.skyairline.com` | Actualiza time limit de PNR para canal `MYID`. |
| `wallet-payroll-ms` | `WALLET_PAYROLL_MS_URL` | `http://wallet-payroll-ms-auto-deploy.wallet-payroll-ms.svc.cluster.local:3000` | Consulta nombres y compensaciones de payroll. |
| `wallet-release-strategy-ms` | `WALLET_STRATEGY_RELEASE_MS_URL` | `http://wallet-release-strategy-ms-auto-deploy.wallet-release-strategy-ms.svc.cluster.local:3000` | Estrategia de procesamiento bulk vouchers. |
| `wallet-giftcard-ms` | `WALLET_GIFTCARD_MS_URL` | `http://wallet-giftcard-ms-auto-deploy.wallet-giftcard-ms.svc.cluster.local:4000` | Migración y creación masiva de Travel Vouchers/Gift Cards. |
| PSS legacy | `SKY_MS_PSS` | `https://skypssgateway-stage.herokuapp.com` | Recupera PNR para link legacy y limpieza de PNR. |
| S3 | `BUCKET_NAME`, `ACCESS_KEY`, `SECRET_KEY`, `REGION` | `static.wallet/qa`, `us-east-1` | Assets de aplicaciones, reportes Excel y archivos de nómina. |
| Banco Estado SFTP | `BANCO_ESTADO.*` | `ftp.eftgroup.net` | Job de carga de pagos Banco Estado. |
| Entra ID | `ENTRA_ID_JWKS_URI` | Microsoft tenant SKY | Validación de endpoints v2 por `@skyairline/lib-sky-client`. |

---

## Cron Jobs

| Job | Schedule | Descripción |
|-----|----------|-------------|
| `sftp_upload_payment_BE` | `0 0 */12 * * *` | Cada 12 horas lee archivo Banco Estado por SFTP y procesa pagos. |
| `upload_excel_payments_report` | `0 0 */6 * * *` | Cada 6 horas sube reportes Excel de pagos y Gift Card a AWS/S3 mediante endpoints de reports BL. |

---

## Variables de entorno relevantes

```bash
WEB_SKY_URL
WEB_PAYMENT_LINK_URL
WALLET_MS_CRUD_URL
WALLET_MS_CRUD_API_KEY
WALLET_MS_CRUD_API_TOKEN
LINK_QUEUE_NAME
EXCHANGE_NAME_PAYMENT_LINK
EXCHANGE_WALLET_BO
URL_RABBIT_CONNECTION
SKY_MS_NOTIFICATIONS
WALLET_CRUD_CONFIG_IL_URL
WALLET_PROCESS_PAYMENT_LINK_BL_URL
WALLET_PNR_DURATION_MS
WALLET_PAYROLL_MS_URL
WALLET_GIFTCARD_MS_URL
WALLET_STRATEGY_RELEASE_MS_URL
JWT_KEY
APPLICATION_ID
GROUP_LINK_DURATION_HOURS
ENTRA_ID_JWKS_URI
BANCO_ESTADO_HOST / USER / PASSWORD / ALGORITHMS
ACCESS_KEY / SECRET_KEY / BUCKET_NAME / REGION
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Portal as portal_wallet_back_office
    participant BO as sky-ms-wallet-bo
    participant Auth as auth-api / Entra ID
    participant CRUD as sky-ms-crud-wallet
    participant Notif as notification-ms
    participant PLink as process-payment-link-bl
    participant Rabbit as RabbitMQ wallet
    participant S3 as AWS S3

    Portal->>BO: POST /wallet-bo/link/charge-link
    BO->>Auth: autoriza token/scopes cuando aplica
    BO->>CRUD: POST /link/create
    BO->>Notif: POST /v1/mail/sendMailHTML
    BO-->>Portal: { status, link }

    Portal->>BO: POST /wallet-bo/ticket/v2/send-booking/link
    BO->>PLink: GET /reservation/:pnr
    BO->>CRUD: POST /payment/create
    BO->>CRUD: POST /link/create
    BO->>Notif: POST /v1/mail/sendWithBase
    BO-->>Portal: link creado

    Rabbit-->>BO: queue wallet {event:"payrollConfirmCompensation", data.rows[]}
    BO->>S3: upload Excel conciliado
    BO->>Notif: mail con resultado
    BO->>Rabbit: exchange wallet-boProcessed routing COMPENSATION
```

---

## Setup local

```bash
npm install
npm run dev          # usa .env.local y nodemon app.ts
npm run build-ts
npm test
```

Variables: en runtime QA se cargan desde `configuration-qa-k8s/wallet-bo-ms.yml`; localmente existen `.env.local`, `.env.qa`, `.env.staging`, `.env.production`.

---

## Notas especiales

- Aunque el `package.json` tiene `repository.url` apuntando a `sky-wallet-api`, el remote local real es `sky_airline/integraciones/microservicio/mdp/sky-ms-wallet-bo`.
- La migración a Entra ID es parcial: existen rutas `/v2/*` para varios dominios, pero muchas rutas v1 siguen con Auth Cloud o `authCloud([])`.
- El servicio no tiene base de datos propia; casi todo persiste en `sky-ms-crud-wallet`.
- `ExpressApp` monta `CorsLoader` antes del handler `app.all("*")`, por lo que las rutas de negocio sí quedan accesibles aunque el archivo parezca registrar el 404 temprano.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `configuration-qa-k8s/wallet-bo-ms.yml` expone credenciales sensibles: AWS access/secret, RabbitMQ, SFTP Banco Estado, tokens Auth/API y JWT key. | `configuration-qa-k8s/wallet-bo-ms.yml` | Rotar y mover a secretos de Kubernetes/secret manager; dejar solo referencias no sensibles en config. |
| Alta | El consumidor RabbitMQ usa `noAck: true`; si falla creación de link o conciliación, el mensaje queda perdido sin retry ni DLQ. | `application/usecases/rabbit-amqp/AmqpConsumerUseCase.ts` | Usar ack manual, retry controlado y DLQ por tipo de evento. |
| Media | Varias rutas críticas usan `authCloud([])` o no declaran middleware visible (`/link/charge-link`, `/ticket/*`, `/payroll/*`, `/skycash/*`). | `routes/*/index.ts` | Revisar si APIM protege todas esas rutas; si no, definir scopes/Entra ID server-side. |
| Media | `SendBookingLinkV2UseCase` omite envío de mail si llega `bu`, lo que permite crear link sin notificación por parámetro de request. | `application/usecases/ticket/send-link-booking-v2-usecase.ts` | Documentar/validar origen permitido del bypass o moverlo a regla de negocio explícita. |
| Media | `PublishBulkVouchersUseCase` retorna éxito antes de terminar el callback que descarga/procesa el archivo; fallas posteriores no se reflejan al caller. | `application/usecases/bulk/publishBulkVouchersUseCase.ts` | Promisificar descarga/procesamiento y retornar estado real o job id persistido. |
| Baja | `calculateExpirationDate()` multiplica `MINUTES_LINK_LIFE` por 3600, tratándolo como horas aunque el nombre dice minutos. | `application/entities/Link.ts` | Renombrar la variable o corregir a segundos por minuto. |
