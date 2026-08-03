# wallet-cleo-ms
> Versión: 1.4.0 | Última actualización: 07-07-2026

Microservicio de **integración con Cleo** (pasarela de pago). Crea la orden de
pago, la liquida (settle) y procesa devoluciones (parciales y totales) contra el
API de Cleo. Aísla al wallet de los detalles de esta pasarela.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `cleo/*`), `wallet-refund-bl` (refund), `wallet-monitor-bl` (health)
- **Llamo a**: Cleo (`cleo.client`), `notification-ms` (emails Cleo)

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
| `create-payment-cleo` | `POST cleo/create/order` | Crea orden de pago |
| `settle-payment-cleo` | `POST cleo/settle/order` | Liquida orden |
| `create-refund-partial-cleo` | `POST cleo/refund/partial` | Devolución parcial |
| `create-refund-total-cleo` | `POST cleo/refund/total` | Devolución total |

---

## HTTP API

**Base path**: `/cleo`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/cleo/create/order` · `/cleo/settle/order` | Crear / liquidar |
| `POST` | `/cleo/refund/partial` · `/cleo/refund/total` | Devolución parcial / total |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Cleo | `cleo.client` | Órdenes, settle, refunds |
| `notification-ms` | `MS_NOTIFICATIONS_URL` | Emails Cleo |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant CL as wallet-cleo-ms
    participant C as Cleo

    CO->>CL: POST /cleo/create/order
    CL->>C: crea orden
    CO->>CL: POST /cleo/settle/order
    CL->>C: liquida
    Note over CL,C: wallet-refund-bl → /cleo/refund/partial|total
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-cleo-ms.yml`

---

## Notas especiales

- Soporta **devolución parcial y total** como endpoints separados.
