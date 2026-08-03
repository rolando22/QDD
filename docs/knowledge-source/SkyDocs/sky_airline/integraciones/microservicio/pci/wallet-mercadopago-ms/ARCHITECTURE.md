# wallet-mercadopago-ms
> Versión: 1.5.1 | Última actualización: 07-07-2026

Microservicio de **integración con MercadoPago** (pasarela dominante en LATAM).
Crea órdenes de pago (tarjeta, wallet MercadoPago, pago offline), tokeniza y
administra tarjetas, liquida (settle), consulta estado y procesa devoluciones.
Aísla al wallet de los detalles del API de MercadoPago. Dominio PCI.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `mercadopago/*`), `wallet-refund-bl` (refund), `wallet-tokenized-bl` (tokenización)
- **Llamo a**: MercadoPago (`MERCADO_PAGO_CLIENT_URL: https://api.mercadopago.com`)
- **Server QA**: `https://wallet-mercadopago-ms-qa.skyairline.com/`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Dominio: PCI
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-payment` | `POST mercadopago/create/order` | Orden de pago con tarjeta |
| `create-wallet` | `POST mercadopago/create/order/wallet` | Pago con wallet MercadoPago |
| `create-payment-off` | `POST mercadopago/create/order/payment-off` | Pago offline (efectivo/cupón) |
| `settle-payment` | `POST mercadopago/settle/order` | Liquida orden |
| `get-status` | `POST mercadopago/status` | Estado de la orden |
| `refund` | `POST mercadopago/refund` | Devolución |
| `tokenize-cards` | `POST mercadopago/tokenize-card` | Tokeniza tarjeta |
| `delete-card` | `DELETE mercadopago/cards` | Elimina tarjeta |

---

## HTTP API

**Base path**: `/mercadopago`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/create/order` · `/create/order/wallet` · `/create/order/payment-off` | Crear orden (tarjeta / wallet / offline) |
| `POST` | `/settle/order` · `/status` · `/refund` | Liquidar / estado / devolución |
| `POST` | `/tokenize-card` · `DELETE /cards` | Gestión de tarjetas |

---

## Dependencias externas (HTTP)

| Servicio | Config key | Valor QA | Uso |
|----------|-----------|----------|-----|
| MercadoPago | `MERCADO_PAGO_CLIENT_URL` | `https://api.mercadopago.com` | Órdenes, tokenización, settle, status, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant MP as wallet-mercadopago-ms
    participant M as MercadoPago

    CO->>MP: POST /mercadopago/create/order
    MP->>M: crea pago (api.mercadopago.com)
    M-->>CO: resultado
    CO->>MP: POST /mercadopago/settle/order
    MP->>M: confirma
    Note over MP,M: wallet-refund-bl → POST /mercadopago/refund para devolver
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-mercadopago-ms.yml`

---

## Notas especiales

- Soporta pago con **tarjeta, wallet MercadoPago y offline** (efectivo/cupón).
- Backend de tokenización de `wallet-tokenized-bl` (uno de los gateways de su factory).
