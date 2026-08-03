# wallet-skycash-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **SkyCash** — el saldo/monedero interno del pasajero dentro del
wallet. Administra las cuentas SkyCash, sus movimientos (pagos, recargas,
expiraciones), las órdenes de pago con saldo SkyCash (crear/liquidar, v1 y v2) y
las plantillas de grupo. Es el motor contable del saldo interno del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `sky-cash/*`, `wallet/*`), `wallet-refund-bl`, `wallet-users-ms`
- **Upstream mío** (RabbitMQ): `createMovement` (queue `wallet-account`) — registra movimientos
- **Llamo a**: `compensation-ms`, `configuration-ms`, `super-user-profile-ms`, `wallet-crud-api`, `sernac-ms`, `notification-ms`, AWS S3

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `SkyCash`, `SkyCashAccount`, `Movement`, `SkyCashGroupTemplate`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Almacenamiento: AWS S3
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases (35 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Órdenes | `create-order`, `create-order-v2`, `settle-order`, `settle-order-v2` |
| Movimientos | `register-payment-movement`, `expire-payment-movements`, `refund` |
| Cuentas | `create-account`, `update-account`, `update-many` |
| SkyCash (catálogo) | `create-skyCash`, `update-skycash`, `find-one-skyCash`, `find-all-skyCash`, `find-paginated-skycash` |
| Otros | `upload-file`, `notify-email-by-higher-amount` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/sky-cash` | `POST create`, `POST find`, `POST find-all`, `POST query`, `PUT update` |
| `/wallet` | `POST order/create`, `POST v2/order/create`, `PUT order/settle` |

---

## RabbitMQ (Consume)

| Queue | Routing Key | Handler |
|-------|-------------|---------|
| `wallet-account` | `createMovement` | `wallet-account.consumer` — registra el movimiento en la cuenta SkyCash |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `SkyCashAccount` | Cuentas SkyCash (saldo por usuario) |
| `Movement` | Movimientos de la cuenta |
| `SkyCash` | Catálogo/instrumentos SkyCash |
| `SkyCashGroupTemplate` | Plantillas de grupo |

---

## Dependencias externas (HTTP / almacenamiento)

| Servicio | Uso |
|----------|-----|
| `compensation-ms` | Compensaciones |
| `wallet-crud-api` | CRUD del wallet |
| `configuration-ms` | Configuración |
| `super-user-profile-ms` | Perfil |
| `sernac-ms` | SERNAC |
| `notification-ms` | Notificaciones |
| AWS S3 | Archivos (`aws-s3.client`) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant SC as wallet-skycash-ms
    participant BUS as RabbitMQ (wallet-account)
    participant DB as MongoDB (SkyCashAccount/Movement)

    CO->>SC: POST /wallet/order/create (paga con SkyCash)
    SC->>DB: crea orden + reserva saldo
    CO->>SC: PUT /wallet/order/settle
    BUS->>SC: createMovement (registra movimiento)
    SC->>DB: actualiza SkyCashAccount + Movement
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-skycash-ms.yml`

---

## Notas especiales

- Es el **saldo interno** del wallet (SkyCash); complementa a Travel Bank (`travel-bank-account-management-ms`) y gift cards (`wallet-giftcard-ms`).
- Uno de los MS de wallet más grandes por cantidad de use cases (35).
