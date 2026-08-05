# shopping-cart-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor del carrito de compra**. Reacciona al evento de pago de
la orden para completar el fulfillment del carrito: consulta el shopping cart,
aplica beneficios externos y cumple la orden. Es el "lado consumer" que cierra la
compra tras el pago.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): evento de pago de orden (`on-payment-order`)
- **Llamo a**: `shopping-cart-ms`, `fulfill` (fulfillment), `external-benefits`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer) — sin controllers HTTP
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `on-payment-order` | Al pagar la orden: consulta el carrito, aplica beneficios y cumple la orden |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `shopping-cart-ms` | `shopping-cart-ms.client` | Datos del carrito |
| Fulfillment | `fulfill.client` | Cumple la orden |
| External benefits | `external-benefits.client` | Beneficios externos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (pago de orden)
    participant SUB as shopping-cart-subscriber-ms
    participant SC as shopping-cart-ms
    participant FF as fulfill

    BUS->>SUB: on-payment-order
    SUB->>SC: consulta el carrito
    SUB->>FF: cumple la orden (fulfillment)
    Note over SUB: aplica external-benefits
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Suscriptor puro (sin HTTP); completa la compra tras el pago (fulfillment). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
