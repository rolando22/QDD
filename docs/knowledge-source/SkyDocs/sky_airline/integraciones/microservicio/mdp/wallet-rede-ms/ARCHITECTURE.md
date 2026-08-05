# wallet-rede-ms
> Versión: 1.2.0 | Última actualización: 07-07-2026

Microservicio de **integración con Rede** (adquirente de tarjetas de Brasil, del
grupo Itaú). Crea órdenes de pago con tarjeta y procesa devoluciones (refund)
contra el API de Rede. Aísla al wallet de los detalles de esta pasarela local
brasileña.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet/checkout (HTTP `rede/order`), `wallet-refund-bl` (`rede/refund`)
- **Llamo a**: Rede (HTTP — `rede.client`)
- **Server QA**: `https://wallet-rede-ms-qa.skyairline.com/`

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
| `create-order-rede` | `POST rede/order` | Crea orden de pago con tarjeta |
| `refund-payment` | `POST rede/refund` | Devolución del pago |

---

## HTTP API

**Base path**: `/rede`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/rede/order` | Crear orden de pago |
| `POST` | `/rede/refund` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Rede | `rede.client` | Órdenes de pago y devoluciones |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant RE as wallet-rede-ms
    participant R as Rede

    CO->>RE: POST /rede/order (pago con tarjeta)
    RE->>R: crea orden
    R-->>CO: resultado del pago
    Note over RE,R: para devolver → wallet-refund-bl llama POST /rede/refund
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-rede-ms.yml`

---

## Notas especiales

- Pasarela **local de Brasil**; complementa a `wallet-worldpay-ms` (internacional) y las locales de otros países (Webpay/Chile, Niubiz/FPay/SafetyPay).
- `wallet-refund-bl` enruta acá las devoluciones de pagos hechos con Rede.
