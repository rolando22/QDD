# wallet-logs-ms
> Versión: 2.0.1 | Última actualización: 07-07-2026

Microservicio de **logs y trazabilidad del wallet**. Centraliza el registro de la
actividad del wallet: pagos, payment links, devoluciones, payroll de
compensaciones, gift cards, fulfillment y movimientos de Travel Bank. Guarda los
eventos para auditoría y consulta, y genera exportables (XLS de gift cards). Es la
bitácora transversal del dominio wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: casi todos los MS del wallet (registran sus eventos vía HTTP `*/logs`, `*/create`)
- **Auth interna**: Microsoft (login.microsoftonline.com)
- **Persisto**: los logs en Mongo (`wallet-logs-qa`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `wallet-logs-qa`
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt` (+ Microsoft Entra)
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-payment` / `query-payment-logs` | Registra/consulta logs de pago |
| `create-payment-link` | Log de payment link |
| `create-refund` / `refund-compensation-payroll` | Logs de devolución / payroll de compensación |
| `create-travelbank` / `get-account-from-log` | Logs de Travel Bank |
| `create-giftcard` / `query-giftcard` / `xls-giftcard` | Logs de gift cards + export XLS |
| `create-fulfillment` | Log de fulfillment |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/payment-link` | `POST /logs` |
| `/travelbank` | `POST v1/create` |
| `/refund` | `POST /logs`, `POST /payroll` |
| (giftcard) | logs y export de gift cards |

---

## Base de datos MongoDB

DB QA: `wallet-logs-qa` — logs de pagos, devoluciones, gift cards, travel bank, payment links y fulfillment.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MS as MS del wallet (skycash/refund/giftcard/...)
    participant LG as wallet-logs-ms
    participant DB as MongoDB (wallet-logs-qa)
    participant BO as Backoffice

    MS->>LG: POST */logs (registra evento)
    LG->>DB: persiste el log
    BO->>LG: query-payment-logs / query-giftcard
    LG->>DB: consulta
    BO->>LG: xls-giftcard (export)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-logs-ms.yml`

---

## Notas especiales

- Es la **bitácora central** del wallet: muchos MS del dominio le reportan sus eventos para auditoría y soporte.
- Genera exportables XLS para reporterío de gift cards.
