# fulfillment-rebooking-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **rebooking en fulfillment**. Procesa el re-agendamiento durante el
fulfillment: valida tolerancias, publica/consume eventos y procesa la orden contra el PSS y
pricing. Es la pieza que reacomoda/re-agenda cuando el fulfillment lo requiere.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Mensajería** (RabbitMQ): publica/consume eventos de rebooking
- **Llamo a**: `pss-gateway`, `pricing-ms`, `fullfilment-ms`

---

## Stack
- Node.js + NestJS · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `tolerance-validator` | Valida tolerancias del rebooking |
| `order-processed` | Procesa la orden |
| `publisher` / `subscriber` | Mensajería |

---

## Flujo principal
```
1. Evento de rebooking (RabbitMQ)
2. tolerance-validator → valida
3. pss-gateway + pricing-ms → re-agenda y recotiza
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Rebooking dentro del **fulfillment**; complementa a `fulfillment-requeued-bl` (reintentos) y `order-rebooking-bl`.
