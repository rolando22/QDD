# payout-refund-ms
> Versión: 1.12.0 | Última actualización: 07-07-2026

Microservicio de **persistencia y ejecución de pagos de devolución** (payout/
refund) — la capa de datos detrás de `payout-refund-bl`. Administra los registros
de devolución (dev_refunds), los pagos a ejecutar, las tablas intermedias, la
generación de nóminas de transferencia (payroll) y el catálogo de bancos. Es el
"MS" (data + ejecución) del par BL/MS del dominio devoluciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `payout-refund-bl` (orquestador), scripts/jobs, `travel-bank-account-management-ms`
- **DB compartida**: `devoluciones_ms_qa_db` (misma que `payout-refund-bl`)
- **Contraparte**: `payout-refund-bl` (lógica de negocio); este MS es la capa de datos/ejecución

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `devoluciones_ms_qa_db`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (27 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Dev refunds | `create-dev-refund`, `update-dev-refund`, `update-custom-dev-refund`, `update-many-status-dev-refunds`, `find-refund`, `search-refund`, `find-paginated-dev-refund(-script)` |
| Pagos de refund | `create-payment-refund`, `find-payment-refund`, `update-many-status-payments-refund`, `update-many-payments-refund-by-id`, `find-payments-to-payroll` |
| Payroll (nómina) | `create-payroll-transfer`, `update-payroll-transfer`, `find-payroll-transfer`, `find-paginated-payroll-transfer`, `query-payroll-transfer` |
| Sin emisión | `create-payment-without-issue`, `find-payment-without-issue`, `update-payment-without-issue` |
| Tablas intermedias / bancos | `create/find/update-intermediate-table`, `find-banks` |
| Usuarios | `find-user-refund` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/user-refund` | `GET` — devoluciones del usuario |
| `/dev-banks` | `GET /:country?` — bancos por país |
| `/dev-refund-payments` | `POST`, `PUT`, `PUT /many-by-ids`, `PUT /update-many-status`, `GET`, `GET /payroll` |
| `/dev-payment-without-issues` | pagos sin emisión (CRUD) |

---

## Base de datos MongoDB

DB QA: `devoluciones_ms_qa_db` (prefijos de colección por dominio)

| Colección | Contenido |
|-----------|-----------|
| `dev_refunds` | Registros de devolución |
| `pde_payments` | Pagos de devolución |
| `pse_payments_without_issue` | Pagos sin emisión |
| `npt_payroll_payment_transfers` | Nóminas de transferencia (payroll) |
| `itl_intermediate_table` | Tablas intermedias |
| `usu_users` | Usuarios de devolución |
| `banks` | Catálogo de bancos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BL as payout-refund-bl
    participant MS as payout-refund-ms
    participant DB as MongoDB (devoluciones_ms_qa_db)

    BL->>MS: crea dev_refund + payment
    MS->>DB: persiste dev_refunds / pde_payments
    BL->>MS: GET /dev-refund-payments/payroll (a nómina)
    MS->>DB: find-payments-to-payroll → npt_payroll_payment_transfers
    MS-->>BL: nómina de transferencias
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/payout-refund-ms.yml`

---

## Notas especiales

- Par **BL/MS**: `payout-refund-bl` (negocio/orquestación) + `payout-refund-ms` (datos/ejecución) comparten `devoluciones_ms_qa_db`.
- La generación de **payroll** conecta con `sky-bank-payroll-generation-bl` para los archivos de transferencia bancaria.
