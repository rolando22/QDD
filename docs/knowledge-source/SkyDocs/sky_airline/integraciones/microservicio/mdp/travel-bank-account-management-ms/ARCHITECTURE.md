# travel-bank-account-management-ms
> Versión: 1.16.0 | Última actualización: 07-07-2026

Servicio de **gestión de cuentas Travel Bank** (la billetera de saldo/crédito del
pasajero). Administra las cuentas, sus movimientos (recargas, descuentos, cashout,
compensaciones), la redención de gift cards, los retiros (withdrawals) hacia
devoluciones, y la migración de wallets legacy. Es el núcleo contable del Travel
Bank: 28 casos de uso sobre cuentas y movimientos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet / checkout / backoffice (HTTP `account/*`, `movement`, `recharge`, `orders/*`)
- **Llamo a**: `sky-ms-crud-wallet`, `wallet-compensation-ms`, `client-superprofile-ms`, `mfa-handler-ms`, `payout-refund-ms`, `payout-refund-bl`, `wallet-logs-ms`, `sernac-ms` (HTTP) + Sabre (SOAP: recharge/withdrawal)
- **Publica** (vía `tb-management-publisher-ms`): `wallet-account` / `create.refund.case`, notificaciones de retiro por email

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `travel_bank_account_qa_db`
- Mensajería: publica vía `travel-bank-management-publisher-ms` (HTTP → RabbitMQ)
- Integración externa: Sabre (SOAP — recharge/withdrawal)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases (28 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Cuentas | `create-account`, `update-or-create-account`, `find-account`, `find-account-by-user-id`, `find-account-by-email`, `find-account-by-document`, `delete-account`, `delete-account-amount`, `attach-new-document` |
| Movimientos | `travel-bank-movement`, `find-movements-by-account`, `register-payment-movement`, `update-movement`, `update-movement-status`, `update-cashout-movements`, `balance-adjustment` |
| Descuentos / balance | `discount-balance-by-priority-type`, `process-discount-by-priority-tmpl`, `process-credit-code-balance`, `group-credit-codes-tmpls` |
| Órdenes | `create-order`, `settle-order`, `expire-order-movements` |
| Retiros / devoluciones | `withdrawal`, `refund`, `recharge`, `compensation-attach-cash`, `security-code-request` |

---

## HTTP API

### Cuentas y movimientos (base path `/`)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/account` | Crear/actualizar cuenta |
| `GET`  | `/account` · `/account-by-email` · `/account-by-document-number` · `/account-by-external-id` | Búsquedas de cuenta |
| `DELETE` | `/account-by-email` | Borrar cuenta |
| `PUT`  | `/attach-document` | Adjuntar documento a la cuenta |
| `POST` | `/movement` · `/recharge` · `/redeem/giftcard` | Movimientos, recarga, redención giftcard |
| `PATCH`| `/movement` · `/update-movement` · `/account/settle` | Actualizar movimiento / liquidar cuenta |
| `GET`  | `/movements/by-user/:userId` · `/movements/by-email` · `/movements/documents/:document_number` | Consulta de movimientos |

### Órdenes (base path `/orders`)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/orders` | Crear orden |
| `PUT`  | `/orders/settle` | Liquidar orden |

---

## Base de datos MongoDB

DB QA: `travel_bank_account_qa_db`

| Colección | Contenido |
|-----------|-----------|
| `travelBankAccounts` | Cuentas Travel Bank (saldo/crédito por usuario) |
| `travelBankMovements` | Movimientos de la cuenta (recargas, descuentos, cashout) |
| `creditCodeTemplates` | Plantillas de códigos de crédito |
| `walletPendingMigrations` | Cola de migración de wallets legacy |

---

## Dependencias externas

| Servicio | Config key URL | Uso |
|----------|----------------|-----|
| `sky-ms-crud-wallet` | (config `uri`) | CRUD del wallet |
| `wallet-compensation-ms` | `MS_COMPENSATION_URL` | Compensaciones |
| `travel-bank-management-publisher-ms` | `MANAGEMENT_TRAVELBANK_PUBLISHER_MS_URL` | Publica eventos a RabbitMQ |
| `payout-refund-ms` / `payout-refund-bl` | `PAYOUT_REFUND_MS_URL` / `PAYOUT_REFUND_BL_URL` | Devoluciones (withdrawal) |
| `wallet-logs-ms` | (config `uri`) | Logging de wallet |
| `client-superprofile-ms` · `mfa-handler-ms` · `sernac-ms` | (clients) | Perfil, MFA, SERNAC (regulación CL) |
| Sabre (SOAP) | — | Recharge / withdrawal de cuenta |

**Publicación (config):** `EXCHANGE_WITHDRAWAL=wallet-account`, `ROUTING_KEY_WITHDRAWAL=create.refund.case`, `ROUTING_KEY_WITHDRAWAL_EMAIL_SUCCESS=withdrawal-travelbank.withdrawal-travelbank.success`.

---

## Flujo principal (retiro / withdrawal)

```mermaid
sequenceDiagram
    participant BO as Backoffice / wallet
    participant TB as travel-bank-account-management-ms
    participant DB as MongoDB (travelBank*)
    participant PUB as tb-management-publisher-ms
    participant PR as payout-refund-bl

    BO->>TB: POST /movement (withdrawal)
    TB->>DB: registra movimiento y ajusta balance
    TB->>PUB: emit wallet-account / create.refund.case
    PUB->>PR: crea caso de devolución
    TB->>PUB: notify email (withdrawal success)
    TB-->>BO: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/travel-bank-account-management-ms.yml`
