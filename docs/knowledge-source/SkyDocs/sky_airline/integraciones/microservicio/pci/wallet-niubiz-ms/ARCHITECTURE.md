# wallet-niubiz-ms
> Versión: 1.5.0 | Última actualización: 07-07-2026

Microservicio de **integración con Niubiz** (VisaNet, el adquirente de tarjetas
dominante en Perú). Genera el token de sesión de pago, liquida (settle) la orden
y procesa devoluciones contra el API de Niubiz. Aísla al wallet de esta pasarela
local peruana. Dominio PCI.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `niubiz/*`), `wallet-refund-bl` (refund)
- **Llamo a**: Niubiz (`niubiz.client`)
- **Server QA**: `https://wallet-niubiz-ms-qa.skyairline.com/`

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
| `create-token-niubiz` | `POST niubiz/token` | Genera token de sesión de pago |
| `settle-order-niubiz` | `POST niubiz/settle/order` | Liquida la orden |
| `refund-niubiz` | `POST niubiz/refund-payment` | Devolución |

---

## HTTP API

**Base path**: `/niubiz`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/niubiz/token` | Token de sesión de pago |
| `POST` | `/niubiz/settle/order` | Liquidar orden |
| `POST` | `/niubiz/refund-payment` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Config | Uso |
|----------|---------|--------|-----|
| Niubiz (VisaNet) | `niubiz.client` | merchantId por config | Token, settle, refund |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet (Perú)
    participant NB as wallet-niubiz-ms
    participant N as Niubiz (VisaNet)

    CO->>NB: POST /niubiz/token
    NB->>N: genera sesión de pago
    N-->>CO: token → formulario de pago
    CO->>NB: POST /niubiz/settle/order
    NB->>N: confirma el pago
    Note over NB,N: wallet-refund-bl → POST /niubiz/refund-payment
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-niubiz-ms.yml`

---

## Notas especiales

- Pasarela **local de Perú**; parte del conjunto de gateways por país (Webpay/CL, Rede/BR, SafetyPay, MercadoPago).
