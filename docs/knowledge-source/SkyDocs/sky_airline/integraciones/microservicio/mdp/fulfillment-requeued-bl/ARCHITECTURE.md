# fulfillment-requeued-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **re-encolado de fulfillment**. Reprocesa (re-queue) los fulfillments
fallidos o pendientes: consume el evento y vuelve a encolar la solicitud contra el servicio
de fulfillment, para reintentar la entrega de lo comprado (emisión/servicios). Es el
mecanismo de reintento del fulfillment.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de fulfillment a reintentar
- **Llamo a**: `fullfilment-ms` (`fullfilment-ms.client`)

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `subscriber` | Consume el evento de fulfillment |
| `requeued` | Vuelve a encolar la solicitud (reintento) |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (fulfillment)
    participant RQ as fulfillment-requeued-bl
    participant FF as fullfilment-ms
    BUS->>RQ: fulfillment pendiente/fallido
    RQ->>FF: re-encola (reintento)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Mecanismo de **reintento** del fulfillment (entrega de emisión/servicios). Complementa a `order-ancillaries-bl` (que consume `fulfillment-fulfillmentCompleted`).
