# sky-automatic-transfer-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **transferencias automáticas** (integración con CARDDA, el
servicio de transferencias bancarias). Ejecuta y autoriza transferencias
automáticas (por ejemplo, para devoluciones/payouts a cuenta bancaria), resolviendo
el banco destino y registrando las transacciones. Es el ejecutor de transferencias
del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `wallet-task-scheduling-job` (`authorize-cardda`), payout/devoluciones (HTTP `cardda-transfer`, `jobs/authorize-cardda`)
- **Llamo a**: CARDDA (`cardda.client`), publish-message, automatic-transfer
- **Par**: `sky-automatic-transfer-publisher-ms` / `-subscriber-ms` (mensajería)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `transactions`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `cardda-transfer` | `POST cardda-transfer` | Ejecuta la transferencia vía CARDDA |
| `authorize-cardda` | `PUT jobs/authorize-cardda` | Autoriza la transferencia (job) |
| `get-cardda-bank-id` | interno | Resuelve el id de banco destino |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/cardda-transfer` | Ejecutar transferencia |
| `PUT`  | `/jobs/authorize-cardda` | Autorizar transferencia |

---

## Base de datos MongoDB

Colección `transactions` — transferencias ejecutadas y su estado.

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| CARDDA | `cardda.client` | Transferencias bancarias |
| Automatic transfer | `automatic-transfer.client`, `publish-message.client` | Coordinación/mensajería |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant JOB as wallet-task-scheduling-job
    participant AT as sky-automatic-transfer-ms
    participant C as CARDDA (banco)
    participant DB as MongoDB (transactions)

    JOB->>AT: PUT /jobs/authorize-cardda
    AT->>AT: get-cardda-bank-id
    AT->>C: ejecuta transferencia
    AT->>DB: registra transaction
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Ejecutor de **transferencias automáticas** (CARDDA); usado por devoluciones/payouts. Trío con `sky-automatic-transfer-publisher-ms` (publica) y `-subscriber-ms` (consume).
