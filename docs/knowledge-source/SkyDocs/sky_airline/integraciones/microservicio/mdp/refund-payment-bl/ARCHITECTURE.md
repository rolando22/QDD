# refund-payment-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio que **ejecuta el pago de la devolución** al medio correspondiente.
Devuelve el dinero de forma automática al medio de pago original (MercadoPago,
PayPal, DEUNA...), a Travel Bank, a línea de crédito o como travel voucher,
resolviendo el destino con una factory de gateways. Es el ejecutor del reintegro
en el flujo de devoluciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `payout-refund-bl`, `sky-bank-payroll-generation-bl`, `travel-bank-account-management-ms` (HTTP `refund/*`)
- **Llamo a** (vía `payment-gateway.factory`): `mercadopago-ms`, `paypal-ms`, `deuna`, `credit-line-ms`
- Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`
- HTTP client: axios
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `refund-payment` / `automatic` | `POST refund/automatic` | Reembolso automático al medio de pago |
| `credit-line` | `POST refund/credit-line` | Reembolso a línea de crédito |
| `refund-travelbank-job` / `travelbank-recharge` | `POST refund/travelbank-by-exchange` | Reembolso/recarga a Travel Bank |
| `travel-voucher-refund` | interno | Reembolso como travel voucher |
| `refund-to-payment-gateway` | interno | Enruta al gateway original |

---

## HTTP API

**Base path**: `/refund`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/refund/automatic` | Reembolso automático |
| `POST` | `/refund/credit-line` | A línea de crédito |
| `POST` | `/refund/travelbank-by-exchange` | A Travel Bank |

---

## Dependencias externas (HTTP) — vía `payment-gateway.factory`

| Gateway | Cliente |
|---------|---------|
| MercadoPago | `mercadopago-ms.client` |
| PayPal | `paypal-ms.client` |
| DEUNA | `deuna.client` |
| Línea de crédito | `credit-line-ms.client` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PR as payout-refund-bl
    participant RP as refund-payment-bl
    participant F as payment-gateway.factory
    participant GW as Gateway original / TravelBank / credit-line

    PR->>RP: POST /refund/automatic
    RP->>F: resuelve el destino del reintegro
    F->>GW: ejecuta el reembolso
    GW-->>RP: confirmación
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

- Es el **ejecutor de pago del reintegro**. Distinto de `payout-refund-bl` (orquesta/registra) y `wallet-refund-bl` (hub de refund dentro del wallet): aquí se ejecuta el reembolso al medio. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
