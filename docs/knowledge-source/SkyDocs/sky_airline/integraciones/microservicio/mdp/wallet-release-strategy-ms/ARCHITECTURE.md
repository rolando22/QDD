# wallet-release-strategy-ms
> Versión: 1.4.0 | Última actualización: 07-07-2026

Microservicio de **estrategia de liberación y aprobación de vouchers/gift cards**.
Define y evalúa las reglas (estrategias) que determinan si una creación masiva de
vouchers requiere aprobación y bajo qué condiciones, y gestiona el flujo de
aprobación. Es el control de gobernanza sobre la emisión de saldo (gift cards/
vouchers) del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de wallet / `wallet-giftcard-ms` (chequeo de estrategia y aprobación)
- **Llamo a**: `wallet-giftcard-ms`, `wallet-bo-ms`, `notifications-ms`, `logs-ms`, `auth-api`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `StrategyRelease`, `VoucherApproval`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-strategy` / `update-strategy` / `query-strategy` | CRUD de estrategias de liberación |
| `check-strategy` / `check-bulk-vouchers-strategy` | Evalúa si aplica aprobación |
| `approve-vouchers` / `make-approvals` | Ejecuta la aprobación |
| `find-vouchers` | Consulta vouchers por lote |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/strategy` | `POST create`, `PUT update`, `GET query` |
| `/vouchers` | `GET :bulkCreationId`, `POST query`, `POST query/all`, `PUT approve`, `POST check-strategy` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `StrategyRelease` | Estrategias de liberación (reglas de aprobación) |
| `VoucherApproval` | Aprobaciones de vouchers por lote |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `wallet-giftcard-ms` | Vouchers/gift cards a aprobar |
| `wallet-bo-ms` | Backoffice del wallet |
| `notifications-ms` | Notificación de aprobaciones |
| `auth-api` | Autorización |
| `logs-ms` | Logging |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant GC as wallet-giftcard-ms
    participant RS as wallet-release-strategy-ms
    participant BO as Backoffice (aprobador)
    participant DB as MongoDB (StrategyRelease/VoucherApproval)

    GC->>RS: POST /vouchers/check-strategy (creación masiva)
    RS->>DB: evalúa StrategyRelease
    alt requiere aprobación
        RS->>DB: crea VoucherApproval (pendiente)
        BO->>RS: PUT /vouchers/approve
        RS->>GC: libera los vouchers aprobados
    else auto-aprobado
        RS->>GC: libera directo
    end
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-release-strategy-ms.yml`

---

## Notas especiales

- Capa de **gobernanza/control** sobre la emisión de gift cards/vouchers: evita emisiones masivas sin aprobación según reglas configurables.
