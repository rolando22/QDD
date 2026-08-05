# wallet-paypal-ms
> Versión: 1.3.0 | Última actualización: 07-07-2026

Microservicio de **integración con PayPal**. Crea órdenes de pago, las liquida
(settle), soporta el enrolamiento/token de pago recurrente (billing agreements),
consulta estado y procesa devoluciones contra el API de PayPal. Aísla al wallet
de los detalles de esta pasarela internacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `paypal/*`), `wallet-refund-bl` (refund), `wallet-tokenized-bl`
- **Llamo a**: PayPal (`Paypal.client`)
- **Server QA**: `https://wallet-paypal-ms-qa.skyairline.com/`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `Create-payment-paypal` | `POST paypal/create/order` | Crea orden de pago |
| `Settle-payment-paypal` | `GET paypal/settle/order/:id` | Liquida orden |
| `Create-payment-paypal-enroll` | `POST paypal/create/order-enroll` | Enrolamiento (token recurrente) |
| `Settle-payment-paypal-enroll` | `GET paypal/settle/order-enroll` | Liquida enrolamiento |
| `Settle-payment-paypal-token` | `GET paypal/settle/order-token` | Liquida por token |
| `Cancel-paypal-token` | `DELETE paypal/token/cancel` | Cancela token/agreement |
| `Get-status` | `GET paypal/status/:id` | Estado de la orden |
| `Create-refund-paypal` | `POST paypal/v1/refund` | Devolución |

---

## HTTP API

**Base path**: `/paypal`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/create/order` · `/create/order-enroll` | Crear orden / enrolamiento |
| `GET`  | `/settle/order/:id` · `/settle/order-enroll` · `/settle/order-token` | Liquidar |
| `GET`  | `/status/:id` | Estado |
| `POST` | `/v1/refund` | Devolución |
| `DELETE` | `/token/cancel` | Cancelar token |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| PayPal | `Paypal.client` | Órdenes, settle, enrolamiento, status, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant PP as wallet-paypal-ms
    participant P as PayPal

    CO->>PP: POST /paypal/create/order
    PP->>P: crea orden
    P-->>CO: redirect a PayPal (aprobación)
    CO->>PP: GET /paypal/settle/order/:id
    PP->>P: captura el pago
    Note over PP,P: enroll → token recurrente; wallet-refund-bl → /v1/refund
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-paypal-ms.yml`

---

## Notas especiales

- Soporta **pagos recurrentes** (enroll/token/billing agreements) además del pago único.
- Los nombres de archivo de interactors están capitalizados (`Create-...`), inconsistente con el resto del código.
