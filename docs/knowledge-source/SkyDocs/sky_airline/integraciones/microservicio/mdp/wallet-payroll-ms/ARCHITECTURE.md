# wallet-payroll-ms
> Versión: 1.3.0 | Última actualización: 07-07-2026

Microservicio de **nóminas de compensación del wallet** (payroll). Gestiona las
nóminas de pagos de compensación/devolución: consulta y valida las nóminas,
detecta las faltantes (missing payrolls), verifica la recepción por parte de MYRA
(el sistema de pagos bancarios), y crea las nóminas de compensación. Complementa a
`sky-bank-payroll-generation-bl` en el control de las nóminas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de devoluciones / jobs (HTTP `payroll-*`)
- **Upstream mío** (RabbitMQ): consume en la queue `wallet-payroll-ms`
- **Llamo a**: `wallet-skycash-ms`, `configuration-ms`, `notification-ms`
- **Integra**: MYRA (sistema de nóminas/pagos bancarios)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `PayrollNames`, `PayrollsCompensation`, `MissingPayrolls`, `RefundsCashoutCompensation`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-payroll-compensation` / `update-payroll-compensation` / `query-payroll-compensation` | Nóminas de compensación |
| `create-myra-payroll` | Crea nómina en MYRA |
| `myra-reception-checker` | Verifica recepción por MYRA |
| `payroll-checks-validator` | Valida los cheques/pagos de la nómina |
| `get-payroll-names` | Lista de nóminas |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/payroll-names` | `GET /` |
| `/payroll-compensation` | `GET query`, `GET checker` |

---

## RabbitMQ (Consume)

| Queue | Uso |
|-------|-----|
| `wallet-payroll-ms` | Eventos de nómina/compensación |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `PayrollNames` | Catálogo de nóminas |
| `PayrollsCompensation` | Nóminas de compensación |
| `MissingPayrolls` | Nóminas faltantes detectadas |
| `RefundsCashoutCompensation` | Compensaciones de cashout/devolución |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice
    participant WP as wallet-payroll-ms
    participant MYRA as MYRA (pagos)
    participant DB as MongoDB

    BO->>WP: crea nómina de compensación
    WP->>MYRA: create-myra-payroll
    WP->>WP: myra-reception-checker (verifica recepción)
    WP->>DB: registra PayrollsCompensation / MissingPayrolls
    BO->>WP: GET /payroll-compensation/checker
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-payroll-ms.yml`

---

## Notas especiales

- Integra con **MYRA** (sistema de nóminas/pagos bancarios) y detecta nóminas faltantes para conciliación.
- Complementa a `sky-bank-payroll-generation-bl` (generación de archivos) enfocándose en compensaciones y control de recepción.
