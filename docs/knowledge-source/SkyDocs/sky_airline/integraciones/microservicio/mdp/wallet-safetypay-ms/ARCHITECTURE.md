# wallet-safetypay-ms
> Versión: 1.5.5 | Última actualización: 07-07-2026

Microservicio de **integración con SafetyPay** (pasarela de pago en efectivo/
transferencia y **PIX** en Brasil). Crea órdenes de pago, las liquida (settle),
consulta estado, lista bancos por país y soporta el flujo PIX. Aísla al wallet de
los detalles del API de SafetyPay.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet/checkout (HTTP `safetypay/*`)
- **Llamo a**: SafetyPay (HTTP — `safetypay.client`, `safetypay-express.client`)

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
| `create-payment` | `POST safetypay/create/order` | Crea orden de pago |
| `settle-payment` | `POST safetypay/settle/order` | Liquida orden |
| `get-status` | `POST safetypay/status` | Estado de la orden |
| `fetch-payment-methods` | `GET safetypay/banks/:countryCode` | Bancos/métodos por país |
| `create-payment-pix` | `POST safetypay/pix/order` | Orden PIX (Brasil) |
| `settle-payment-pix` | `POST safetypay/pix/settle` | Liquida PIX |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/safetypay/create/order` · `/safetypay/settle/order` | Crear / liquidar orden |
| `POST` | `/safetypay/status` | Estado |
| `GET`  | `/safetypay/banks/:countryCode` | Bancos por país |
| `POST` | `/safetypay/pix/order` · `/safetypay/pix/settle` | Flujo PIX (Brasil) |

---

## Dependencias externas (HTTP)

| Servicio | Config key | Valor QA | Uso |
|----------|-----------|----------|-----|
| SafetyPay | `SAFETYPAY_URL` (`SAFETYPAY_V2: true`) | `https://sandbox-mws.safetypay.com` | Órdenes, settle, status, bancos, PIX |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant SP as wallet-safetypay-ms
    participant S as SafetyPay

    CO->>SP: POST /safetypay/create/order (o /pix/order)
    SP->>S: crea orden (efectivo/transferencia/PIX)
    S-->>CO: instrucciones de pago
    CO->>SP: POST /safetypay/settle/order (o /pix/settle)
    SP->>S: confirma
    SP-->>CO: estado del pago
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-safetypay-ms.yml`

---

## Notas especiales

- Pasarela orientada a pagos **en efectivo/transferencia y PIX** (relevante en Perú y Brasil).
- Soporta v2 del API (`SAFETYPAY_V2`).
