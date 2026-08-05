# payout-refund-bl
> Versión: 1.27.0 | Última actualización: 07-07-2026

Motor de **devoluciones y reembolsos** (payouts/refunds) de Sky. Orquesta la
devolución de dinero a los clientes por múltiples vías: reembolso automático a
medio de pago, transferencia bancaria, Travel Bank y travel voucher. Gestiona
reembolsos individuales y masivos, asignación de devoluciones a ejecutivos,
generación de tickets en Salesforce y notificaciones al cliente. Es uno de los
repos más activos y de mayor superficie del dominio MDP.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de devoluciones (HTTP `payout-refund/*`, `user-refund`, `bank-transfer`), jobs/scripts (`payout-scripts/*`)
- **Llamo a**: `order-ms`, `payout-refund-ms`, `payout-management-publisher-ms`, `refund-payment-bl`, `servicios-ticket-management-bl`, `wallet-crud-api` (todos HTTP)
- **Downstream de mí**: notificaciones (`wallet-sky-payout`), tickets (`order-ticket-confirmed`), trace/auditoría, NC electrónica (`dte-requested`)
- **Upstream mío**: quien publique en `payout-refund-exch` / `status-updated`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `devoluciones_ms_qa_db`
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher + subscriber) + `@nestjs/event-emitter`
- Feature Flags: `unleash-client`
- Auth: `@skyairline/lib-auth` (`@Scopes`)
- Puerto contenedor: 3000

---

## Use Cases (30 interactors — selección)

| Interactor | Descripción |
|-----------|-------------|
| `refund-automatic-*` / `process-dev-refund` | Reembolso automático a medio de pago (all-services, from-payout, payment, job) |
| `travel-bank-refund` / `travel-bank-refund-job` | Devolución a Travel Bank |
| `refund-bank-transfer` / `update-bank-transfer` / `bank-transfer-request` | Devolución por transferencia bancaria |
| `refund-travel-voucher` | Devolución como voucher de viaje |
| `assign-refund-users` | Asigna devoluciones a ejecutivos |
| `create-salesforce-ticket` | Abre ticket en Salesforce |
| `payment-notification-email` / `refund-status-change` | Notificaciones al cliente |
| `search-refund` / `find-paginated-refund` / `find-refund-*` | Búsquedas y reportes |
| `script-refund-automated-v2` / `script-update-pending-refunds` | Jobs de automatización |

---

## HTTP API

### `payout-refund`
| Método | Endpoint | Scope | Descripción |
|--------|----------|-------|-------------|
| `POST` | `/payout-refund/refund-automatic` | `write:refund-automatic` | Reembolso automático |
| `POST` | `/payout-refund/refund` | `write:refund-automatic-id` | Reembolso individual |
| `POST` | `/payout-refund/refund-massive` | `write:refund-massive` | Reembolso masivo |
| `POST` | `/payout-refund/refund-job` | — | Disparo por job |
| `GET`  | `/payout-refund/search-refund` | `read:refund-id` | Buscar devolución |
| `GET`  | `/payout-refund/reports` | `read:refund-id` | Reportes |
| `GET`  | `/payout-refund/payments-wallet-refund` | `read:refund-wallet` | Pagos wallet a devolver |
| `PUT`  | `/payout-refund/pending-refund` | — | Actualiza pendientes |
| `PUT`  | `/payout-refund/:idRefund` | `update:refund-id` | Actualiza devolución |
| `POST` | `/payout-refund/travel-bank` | `write:travel-bank-refund` | Devolución a Travel Bank |
| `GET`  | `/payout-refund/banks/:country` | — | Bancos por país |
| `POST` | `/payout-refund/assign-refunds` | `write:assign-refunds` | Asignar devoluciones |

### Otros controllers
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/user-refund` (`read:user-refund`) | Devoluciones del usuario |
| `POST` | `/payout-scripts/refund-automate` | Script de automatización |
| `POST` | `/payout-scripts/update-pending-refunds` | Script de pendientes |
| `PUT`  | `/bank-transfer/transaction-id/:transactionId` | Actualiza transferencia |

---

## RabbitMQ

### Consume
| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `payout-refund-status-updated` | `payout-refund-exch` | `status-updated` | `TraceSubscriber` (auditoría/trace de cambios de estado) |

### Publica
| Exchange (config key) | Valor QA | Cuándo |
|-----------------------|----------|--------|
| `PAYOUT_NOTIFY_EXCHANGE` | `wallet-sky-payout` | Notificar payout aprobado / travel bank |
| `TICKET_NOTIFICATION_PUBLISHER_EXCHANGE` | `order-ticket-confirmed` | Confirmación de ticket de orden |
| `TRACE_PUBLISHER_EXCHANGE` | (trace) | Trazabilidad/auditoría |
| `payout_nc_exchange` | `dte-requested` | Solicitud de nota de crédito (DTE) |

---

## Base de datos MongoDB

DB QA: `devoluciones_ms_qa_db` (persistencia de devoluciones, tablas intermedias y estados de refund).

---

## Dependencias externas (HTTP)

| Servicio | Cuándo lo llama |
|----------|-----------------|
| `order-ms` | Datos de la orden a devolver |
| `payout-refund-ms` | Ejecución del payout |
| `payout-management-publisher-ms` | Publicación de eventos de payout |
| `refund-payment-bl` | Reembolso al medio de pago |
| `servicios-ticket-management-bl` | Gestión de tickets |
| `wallet-crud-api` | Operaciones de wallet |

---

## Feature Flags

| Sistema | Fuente |
|---------|--------|
| Unleash | GitLab Feature Flags (`api_url: https://gitlab.com/api/v4/feature_flags/unleash/56264810`) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice devoluciones
    participant PR as payout-refund-bl
    participant ORD as order-ms
    participant PAY as refund-payment-bl / payout-refund-ms
    participant BUS as RabbitMQ

    BO->>PR: POST /payout-refund/refund-automatic
    PR->>ORD: obtiene datos de la orden
    PR->>PAY: ejecuta reembolso (medio de pago / travel bank)
    PAY-->>PR: resultado
    PR->>BUS: publish wallet-sky-payout (notify) + order-ticket-confirmed
    BUS-->>PR: status-updated (trace)
    PR-->>BO: estado de la devolución
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/payout-refund-bl.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | Varios endpoints sin scope de auth (`@Scopes()` vacío en `refund-job`, `pending-refund`, `bank-transfer`, `banks/:country` comentado) | `user-interface/controllers/*` | Definir scopes explícitos |
| Baja | Interactors duplicados `update-payment-refund-dev` / `update-payment-refund.dev` | `application-core/refund-automatic/uses-cases/` | Consolidar |
