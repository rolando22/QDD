# wallet-fpay-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con Fpay** (billetera/medio de pago de Falabella,
Chile). Crea la orden de pago, la liquida (settle) y procesa devoluciones contra
el API de Fpay. Aísla al wallet de esta pasarela.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `fpay/*`), `wallet-refund-bl` (refund)
- **Llamo a**: Fpay (`fpay.client`)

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
| `create-order-fpay` | `POST fpay/order` | Crea orden de pago |
| `settle-order-fpay` | `POST fpay/settle/order` | Liquida orden |
| `create-refund-fpay` | `POST fpay/refund` | Devolución |

---

## HTTP API

**Base path**: `/fpay`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/fpay/order` | Crear orden |
| `POST` | `/fpay/settle/order` | Liquidar |
| `POST` | `/fpay/refund` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Fpay (Falabella) | `fpay.client` | Órdenes, settle, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet (Chile)
    participant FP as wallet-fpay-ms
    participant F as Fpay

    CO->>FP: POST /fpay/order
    FP->>F: crea orden
    CO->>FP: POST /fpay/settle/order
    FP->>F: liquida
    Note over FP,F: wallet-refund-bl → POST /fpay/refund
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-fpay-ms.yml`

---

## Notas especiales

- Billetera **Fpay (Falabella)**, medio de pago local relevante en Chile.
