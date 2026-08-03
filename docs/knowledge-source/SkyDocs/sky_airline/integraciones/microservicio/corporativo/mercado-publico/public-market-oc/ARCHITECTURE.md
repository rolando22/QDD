# public-market-oc
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **órdenes de compra (OC) del Mercado Público**. Es el orquestador
central del proceso de compra estatal: crea la orden de compra, obtiene la
autorización de pago, confirma la reserva (retail y MMB) y el pago, y audita cada
paso. Coordina bookings, registry, wallet y campos extra del canal. Es el corazón
transaccional del mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `app-public-market-checkout`, webhook de confirmación (HTTP `v1/public-market/*`, `v1/webhook/confirm-reservation`)
- **Llamo a**: `public-market-bookings`, `initial-sale-registry-management`, `wallet`, `public-market-extra-business`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `audits`, `billing_addresses`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-payment-authorization` | Obtiene la autorización de pago |
| `confirm-reservation` / `confirm-mmb-reservation` | Confirma la reserva (retail/MMB) |
| `confirm-payment` | Confirma el pago |
| `get-order-detail` / `get-extra-fields` | Detalle de orden / campos extra |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v1/public-market` | `POST /create-purchase-order` |
| `/v1/webhook` | `POST /confirm-reservation` |

---

## Base de datos MongoDB

Colecciones `audits`, `billing_addresses` — auditoría y direcciones de facturación de las OC.

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `public-market-bookings` | Reserva |
| `initial-sale-registry-management` | Registro de venta |
| `wallet` | Pago |
| `public-market-extra-business` | Campos extra del negocio |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as app-public-market-checkout
    participant OC as public-market-oc
    participant PMB as public-market-bookings
    participant WAL as wallet

    CO->>OC: POST /v1/public-market/create-purchase-order
    OC->>OC: get-payment-authorization
    OC->>WAL: confirma pago
    OC->>PMB: confirma reserva
    OC->>OC: audita (audits)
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

- **Orquestador de la compra estatal** (órdenes de compra). Núcleo del canal mercado público. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
