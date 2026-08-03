# wallet-task-scheduling-job
> Versión: 1.10.0 | Última actualización: 07-07-2026

**Job programador (cron) del wallet.** Agrupa un conjunto de tareas periódicas que
mantienen el wallet sano y al día: reprocesa devoluciones automáticas, actualiza el
estado de pagos (async y con Salesforce/backend), autoriza cargos (CARDDA), expira
gift cards, revisa nóminas (payroll), alerta cashouts SERNAC pendientes y variación
de tasas, y limpia cuentas. Es el "reloj" que dispara mantenimiento sobre los MS del
wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron, `@nestjs/schedule`): sin HTTP de negocio
- **Llamo a**: `wallet-payroll-ms`, `wallet-crud-ms`, `wallet-giftcards-ms`, `wallet-skycash-ms`, `sky-automatic-transfer-ms`, `payout-refund-bl`, `sky-login-bff`

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Cron Jobs (interactors)

| Interactor | Schedule (aprox) | Descripción |
|-----------|------------------|-------------|
| `refund-automate` | periódico | Reprocesa devoluciones automáticas |
| `refund-travelbank-exchange` | periódico | Devoluciones a Travel Bank por cambio |
| `update-status-async-payment` | `EVERY_*` | Actualiza estado de pagos asíncronos |
| `update-payment-status-sf-be` | `EVERY_*` | Sincroniza estado de pago con Salesforce/backend |
| `authorize-cardda` | periódico | Autoriza cargos CARDDA |
| `expire-giftcards` | periódico | Expira gift cards vencidas |
| `payroll-checker` | periódico | Revisa nóminas pendientes |
| `alert-cashout-pending-sernac` | `MONDAY_TO_FRIDAY_AT_*` | Alerta cashouts SERNAC pendientes |
| `alert-rates-currencies` | periódico | Alerta variación de tasas de cambio |
| `remove-accounts` | periódico | Limpieza de cuentas |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `wallet-payroll-ms` | Revisión de nóminas |
| `wallet-crud-ms` | CRUD del wallet |
| `wallet-giftcards-ms` | Expiración de gift cards |
| `wallet-skycash-ms` | Movimientos SkyCash |
| `sky-automatic-transfer-ms` | Transferencias automáticas |
| `payout-refund-bl` | Devoluciones |
| `sky-login-bff` | Cuentas (remove-accounts) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler (@nestjs/schedule)
    participant TS as wallet-task-scheduling-job
    participant MS as MS del wallet (payroll/crud/giftcard/skycash/...)

    CRON->>TS: dispara tarea (según schedule)
    TS->>MS: ejecuta (refund-automate / expire-giftcards / payroll-checker / alerts)
    MS-->>TS: resultado
    Note over TS: alertas SERNAC/tasas → notificación
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-task-scheduling-job.yml`

---

## Notas especiales

- **Orquestador temporal del wallet**: no tiene lógica propia de negocio, sólo dispara periódicamente a los MS. Un fallo acá deja tareas de mantenimiento sin correr (gift cards sin expirar, pagos sin actualizar).
