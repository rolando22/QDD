# wallet-compensation-ms
> Versión: 1.6.0 | Última actualización: 07-07-2026

Microservicio de **compensaciones del wallet**. Gestiona la carga masiva de datos
de compensación a usuarios afectados, calcula el monto de compensación, y permite
adjuntar el saldo (attach-cash) y marcarlo como redimido. Reacciona a eventos de
creación de compensación. Es el motor de compensaciones (por ejemplo, resarcimientos
operacionales o regulatorios) del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de compensaciones (`wallet-users-compensation-module`, HTTP `upload-data`, `attach-cash/:rut`, `redeem/:rut`), `sky-login-bff`, `travel-bank-account-management-ms`, `wallet-skycash-ms`
- **Upstream mío** (RabbitMQ): queue `wallet-compensation-ms` (creación de compensación)
- **Llamo a**: `wallet-crud-ms`, `wallet-skycash-ms`, `super-user-profile-ms`, `notification-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `Compensations`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `upload-compensations-data` | Carga masiva de afectados a compensar |
| `create-many-compensations` | Crea compensaciones en lote |
| `calculate-compensation-amount` | Calcula el monto de compensación |
| `attach-compensation-cash` | Adjunta el saldo de compensación al usuario |
| `update-redeem` | Marca la compensación como redimida |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/upload-data` | `POST /` (carga de datos de compensación) |
| `/` | `PUT attach-cash/:rut`, `PUT redeem/:rut` |

---

## RabbitMQ (Consume)

| Queue | Handler |
|-------|---------|
| `wallet-compensation-ms` | `create-compensation.consumer` — crea la compensación ante el evento |

---

## Base de datos MongoDB

Colección `Compensations` — compensaciones por usuario (afectado, monto, estado de redención).

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `wallet-crud-ms` | CRUD del wallet |
| `wallet-skycash-ms` | Adjuntar saldo (SkyCash) |
| `super-user-profile-ms` | Perfil del usuario |
| `notification-ms` | Notificación al usuario |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice compensaciones
    participant WC as wallet-compensation-ms
    participant SC as wallet-skycash-ms
    participant DB as MongoDB (Compensations)

    BO->>WC: POST /upload-data (afectados)
    WC->>WC: calculate-compensation-amount
    WC->>DB: create-many-compensations
    BO->>WC: PUT /attach-cash/:rut
    WC->>SC: adjunta saldo al usuario
    BO->>WC: PUT /redeem/:rut (marca redimido)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-compensation-ms.yml`

---

## Notas especiales

- Frontend asociado: `wallet-users-compensation-module`.
- Comparte concepto con `wallet-sernac-ms` (SERNAC) pero es de propósito general (compensaciones no exclusivamente regulatorias).
