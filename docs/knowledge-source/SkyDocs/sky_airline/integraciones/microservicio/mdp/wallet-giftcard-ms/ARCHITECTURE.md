# wallet-giftcard-ms
> Versión: 2.1.0 | Última actualización: 07-07-2026

Microservicio de **gift cards y vouchers** del wallet de Sky. Administra el
catálogo (tipos, montos, porcentajes, costos, motivos) y el ciclo de vida de las
gift cards y travel vouchers: creación, validación, consumo, rollback,
regularización, reenvío, expiración y migración masiva. Consume eventos de
aprobación/emisión y notifica al cliente. Es el motor de saldo tipo gift card
dentro del ecosistema wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (consumo/validación de gift cards), backoffice (catálogo, migración)
- **Llamo a**: `notification-ms`, `wallet-crud-ms`, `wallet-crud-config-il` (configuración), `wallet-strategy-ms`, `logs-ms`
- **Upstream mío** (RabbitMQ): `wallet-gifcardApproved` (aprobación de gift card)
- **Publico**: `giftcard-giftcardCreated`, `giftcard-giftcardResend`, `giftcard-giftcardFailed`, `giftcard-giftcardAccertify`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `WALLET_DEV` (QA), colección `GiftcardAmount` (entre otras)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer + publisher)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (47 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Gift card (ciclo de vida) | `create-giftcard`, `validate-giftcard`, `consume-giftcard`, `rollback-consumed-giftcards`, `update-giftcard(-status)`, `resend-giftcard`, `check-giftcard`, `find-*-giftcard`, `find-giftcard-payment-for-regularize`, `expire-giftcards-job` |
| Vouchers | `create-many-vouchers`, `update-many-status-vouchers`, `update-many-due-date-vouchers`, `create-bulk-migration-vouchers`, `find-vouchers-migration-giftcard`, `check-travel-voucher` |
| Catálogo | `*-giftcardType`, `*-giftcardAmount`, `*-giftcardPercentage`, `*-giftcardCost`, `*-giftcardReason` (create/find/find-all/find-paginated/update) |
| Órdenes / otros | `settle-order`, `alert` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/giftcardAmount` | `POST create`, `POST find`, `POST find-all`, `POST query`, `PUT update` |
| `/giftcardType` | `POST create`, `POST find`, `POST query`, `PUT update`, `GET all` |
| `/vouchers` | `POST many`, `POST bulk/migration`, `POST bulk/migration/search` |
| `/wallet` | `POST settle` |

> Patrón de catálogo: la mayoría de recursos exponen `create` / `find` / `query` / `update` vía POST/PUT (sub-recursos también para Percentage, Cost, Reason).

---

## RabbitMQ

### Consume
| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `wallet-giftcard-ms` | `wallet-gifcardApproved` | (default) | `giftcard-approved.message` → activa la gift card aprobada |

### Publica
| Exchange | Cuándo |
|----------|--------|
| `giftcard-giftcardCreated` | Gift card creada |
| `giftcard-giftcardResend` | Reenvío de gift card |
| `giftcard-giftcardFailed` | Fallo en emisión |
| `giftcard-giftcardAccertify` | Feedback de emisión Accertify (`accertifyEmissionFeedback`) |

---

## Base de datos MongoDB

DB QA: `WALLET_DEV` — colecciones de gift cards, vouchers y catálogo (`GiftcardAmount`, tipos, costos, porcentajes, motivos).

---

## Dependencias externas (HTTP)

| Servicio | Config key | Uso |
|----------|-----------|-----|
| `notification-ms` | `MS_NOTIFICATIONS_URL` | Envío de gift card por email |
| `wallet-crud-config-il` | `MS_CONFIGURATION_URL` | Configuración del wallet |
| `wallet-crud-ms` | (client) | CRUD del wallet |
| `wallet-strategy-ms` | (client) | Estrategia de pago |
| `logs-ms` | (client) | Logging |

---

## Flujo principal (emisión + consumo)

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (wallet-gifcardApproved)
    participant GC as wallet-giftcard-ms
    participant NOT as notification-ms
    participant CO as Checkout

    BUS->>GC: giftcard aprobada (consume)
    GC->>GC: create-giftcard / activa
    GC->>NOT: envía gift card por email
    GC->>BUS: publish giftcard-giftcardCreated
    CO->>GC: POST validate + consume (en compra)
    GC-->>CO: saldo aplicado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-giftcard-ms.yml`

---

## Notas especiales

- Integración con **Accertify** para el feedback de emisión de gift cards (`accertifyEmissionFeedback`).
- Incluye jobs: `expire-giftcards-job` (expiración) y migración masiva de vouchers→giftcard.
- El nombre del exchange upstream tiene un typo: `wallet-gifcardApproved` (falta la "t" de "gift").
