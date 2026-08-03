# wallet-loyalty-payment-management-ms
> Versión: 1.6.0 | Última actualización: 07-07-2026

Microservicio de **pagos con loyalty (millas/puntos SKY+)**. Gestiona las órdenes
de pago que se saldan con puntos de fidelización: crea la orden (individual y
business), consulta el saldo/wallet del socio, convierte el balance de la orden a
puntos, revierte y devuelve, y permite la compra de puntos. Es el puente entre el
checkout y el programa de loyalty.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet cuando se paga con puntos (HTTP `orders/*`, `v1/wallets`)
- **Llamo a**: `sky-loyalty` (`sky-loyalty.client`), `qurable-loyalty` (`qurable-loyalty.client`), conversor de moneda loyalty (`lyt-currency-converter.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-order` | `POST orders` · `POST orders/business` | Crea orden pagada con puntos (individual/business) |
| `convert-loyalty-order-balance` | (interno) | Convierte el monto de la orden a puntos |
| `find-member-wallet` | `GET orders/loyalty` · `GET v1/wallets` | Consulta saldo de puntos del socio |
| `revert` | `POST orders/revert` | Revierte la orden |
| `refund-order` | `POST orders/refund` | Devolución de puntos |
| `points-purchase` | `POST orders/pointsPurchase` | Compra de puntos |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/orders` | `POST /`, `POST /business`, `POST /revert`, `GET /loyalty`, `GET /businessLoyalty`, `POST /refund`, `POST /pointsPurchase` |
| `/v1/wallets` | consulta del wallet/saldo del socio |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `sky-loyalty` | `sky-loyalty.client` | Programa de fidelización SKY+ (débito/crédito de puntos) |
| `qurable-loyalty` | `qurable-loyalty.client` | Loyalty (Qurable) |
| Conversor loyalty | `lyt-currency-converter.client` | Conversión monto ↔ puntos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout
    participant LP as wallet-loyalty-payment-management-ms
    participant CONV as lyt-currency-converter
    participant LYT as sky-loyalty

    CO->>LP: POST /orders (pago con puntos)
    LP->>CONV: convierte monto → puntos
    LP->>LYT: debita puntos del socio
    LYT-->>LP: confirmación
    LP-->>CO: orden pagada con loyalty
    Note over LP,LYT: revert/refund devuelven los puntos
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-loyalty-payment-management-ms.yml`

---

## Notas especiales

- Permite pagar (total o parcial) con **millas/puntos SKY+**; integra dos proveedores de loyalty (sky-loyalty y qurable-loyalty).
- Soporta la **compra de puntos** (`pointsPurchase`), no solo su redención.
