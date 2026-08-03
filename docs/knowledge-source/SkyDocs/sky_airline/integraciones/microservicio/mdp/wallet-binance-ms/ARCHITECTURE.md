# wallet-binance-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con Binance Pay** (pago con criptomonedas). Crea la
orden de pago, la liquida (settle) y procesa devoluciones contra el API de Binance.
Aísla al wallet de los detalles de esta pasarela cripto.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `binance/*`), `wallet-refund-bl` (refund)
- **Llamo a**: Binance Pay (`binance.client`)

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
| `create-order-binance` | `POST binance/order` | Crea orden de pago cripto |
| `settle-order-binance` | `POST binance/settle` | Liquida orden |
| `refund-order-binance` | `POST binance/refund` | Devolución |

---

## HTTP API

**Base path**: `/binance`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/binance/order` | Crear orden |
| `POST` | `/binance/settle` | Liquidar |
| `POST` | `/binance/refund` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Binance Pay | `binance.client` | Órdenes, settle, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant BN as wallet-binance-ms
    participant B as Binance Pay

    CO->>BN: POST /binance/order
    BN->>B: crea orden (cripto)
    B-->>CO: QR/checkout Binance
    CO->>BN: POST /binance/settle
    BN->>B: confirma
    Note over BN,B: wallet-refund-bl → POST /binance/refund
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-binance-ms.yml`

---

## Notas especiales

- Único medio de pago **cripto** del ecosistema — pago con criptomonedas vía Binance Pay.
