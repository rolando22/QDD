# wallet-webpay-ms
> Versión: 1.6.0 | Última actualización: 07-07-2026

Microservicio de **integración con Webpay (Transbank)** — la pasarela de pago con
tarjetas más usada en Chile. Crea órdenes de pago, las liquida (settle), consulta
estado y procesa devoluciones contra el API de Transbank Webpay, manteniendo
compatibilidad con el flujo antiguo (old) y el actual. Vive en el dominio PCI.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet/checkout (HTTP `webpay/*`, `v1/refund`)
- **Llamo a**: Transbank Webpay (HTTP, vía `webpay.client`)
- **Server QA**: `https://wallet-webpay-ms-qa.skyairline.com/`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Dominio: PCI
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-order-webpay` | `POST webpay/create/order` | Crea orden de pago |
| `create-order-webpay-old-webpay` | `POST webpay/create/order/old` | Flujo antiguo (compat) |
| `settle-order-webpay` | `POST webpay/settle/order` | Liquida orden |
| `get-status-webpay` / `get-status-webpay-old` | `POST webpay/status` / `status-old` | Estado de la orden |
| `refund` | `POST v1/refund` | Devolución |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/webpay/create/order` · `/webpay/create/order/old` | Crear orden (actual / antiguo) |
| `POST` | `/webpay/settle/order` | Liquidar orden |
| `POST` | `/webpay/status` · `/webpay/status-old` | Estado de orden |
| `POST` | `/v1/refund` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Config | Endpoint | Uso |
|----------|--------|----------|-----|
| Transbank Webpay | `webpay.transaction_endpoint` | `/rswebpaytransaction/api/webpay/v1.2/transactions` | Órdenes, settle, status, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant WP as wallet-webpay-ms
    participant TBK as Transbank Webpay

    CO->>WP: POST /webpay/create/order
    WP->>TBK: crea transacción (v1.2)
    TBK-->>CO: redirect a Webpay (pago)
    CO->>WP: POST /webpay/settle/order
    WP->>TBK: confirma/liquida
    WP-->>CO: estado del pago
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-webpay-ms.yml`

---

## Notas especiales

- Mantiene **dos flujos en paralelo** (actual y `old`) — migración en curso del API de Transbank.
- Pasarela local dominante en Chile; complementa a `wallet-worldpay-ms` (internacional).
