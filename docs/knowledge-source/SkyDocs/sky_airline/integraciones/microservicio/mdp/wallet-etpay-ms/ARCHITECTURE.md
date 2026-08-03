# wallet-etpay-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con ETPay** (pasarela de pago por transferencia
bancaria en Chile). Crea la orden de pago, la liquida (settle) y consulta su
estado contra el API de ETPay. Aísla al wallet de esta pasarela de transferencia.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `etpay/*`), `wallet-monitor-bl` (health)
- **Llamo a**: ETPay (`etpay.client`)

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
| `create-payment-etpay` | `POST etpay/create/order` | Crea orden de pago (transferencia) |
| `settle-payment-etpay` | `POST etpay/settle/order` | Liquida orden |
| `get-status-etpay` | `POST etpay/status` | Estado de la orden |

---

## HTTP API

**Base path**: `/etpay`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/etpay/create/order` | Crear orden |
| `POST` | `/etpay/settle/order` | Liquidar |
| `POST` | `/etpay/status` | Estado |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| ETPay | `etpay.client` | Órdenes, settle, status |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet (Chile)
    participant ET as wallet-etpay-ms
    participant E as ETPay

    CO->>ET: POST /etpay/create/order
    ET->>E: crea orden de transferencia
    E-->>CO: instrucciones de transferencia
    CO->>ET: POST /etpay/settle/order
    ET->>E: confirma
    ET-->>CO: estado del pago
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-etpay-ms.yml`

---

## Notas especiales

- Pasarela de **transferencia bancaria de Chile**; complementa a Webpay (tarjetas) en ese mercado.
