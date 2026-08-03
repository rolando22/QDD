# wallet-worldpay-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con Worldpay** (pasarela de pago internacional).
Crea órdenes de pago, tokeniza tarjetas, gestiona el flujo con iframe embebido,
liquida (settle) y consulta estado, además de procesar devoluciones y las
notificaciones de refund del gateway. Aísla al wallet de los detalles del API de
Worldpay.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet/checkout (HTTP `worldpay/*`), Worldpay (webhook de notificación de refund)
- **Llamo a**: Worldpay (HTTP, vía `worldpay.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-payment-worldpay` | `POST worldpay/create/order` | Crea orden de pago |
| `create-payment-worldpay-iframe` | `POST worldpay/create/order-iframe` | Orden con iframe embebido |
| `settle-payment-worldpay-iframe` | `POST worldpay/settle/order-iframe` | Liquida orden (iframe) |
| `tokenize-worldpay` | `POST worldpay/tokenize` | Tokeniza tarjeta |
| `get-status` | `POST worldpay/status` | Estado de la orden |
| `refund` | `POST v1/refund` | Devolución |
| `refund-notification` | `POST v1/refund-notification` | Webhook de notificación de refund |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/worldpay/create/order` | Crear orden |
| `POST` | `/worldpay/create/order-iframe` · `/worldpay/settle/order-iframe` | Orden/liquidación con iframe |
| `POST` | `/worldpay/tokenize` | Tokenizar tarjeta |
| `POST` | `/worldpay/status` | Estado de orden |
| `POST` | `/v1/refund` · `/v1/refund-notification` | Devolución + webhook |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Worldpay | `worldpay.client` | Órdenes, tokenización, settle, status, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant WP as wallet-worldpay-ms
    participant W as Worldpay

    CO->>WP: POST /worldpay/create/order-iframe
    WP->>W: crea orden
    W-->>CO: iframe de pago
    CO->>WP: POST /worldpay/settle/order-iframe
    WP->>W: liquida
    W-->>WP: webhook /v1/refund-notification (si hay refund)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-worldpay-ms.yml`

---

## Notas especiales

- Uno de los varios MS de pasarela del wallet (junto a `wallet-webpay-ms`, `wallet-deuna-il`, `wallet-banco-chile-ms`, mercadopago, paypal).
- El config QA aún referencia `jsonplaceholder.typicode.com` en un endpoint — placeholder por reemplazar.
