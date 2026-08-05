# order-rebooking-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **rebooking de órdenes**. Gestiona el re-agendamiento de una reserva
(cambiar el vuelo manteniendo la orden), creando/actualizando y procesando la orden de
rebooking contra el booking. Complementa a la reacomodación (automática) con el rebooking
(gestionado).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de cambio/rebooking (HTTP `order`, `process-order`)
- **Llamo a**: `booking-bl`, `booking-ms`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-order` / `update-order` | Crea/actualiza la orden de rebooking |
| `process-order` | Procesa el rebooking |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/order` | Crear orden de rebooking |
| (process) | `/process-order` | Procesar |

---

## Flujo principal
```
1. Cambio/rebooking → POST /order
2. process-order → aplica el re-agendamiento (booking-bl/ms)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Rebooking **gestionado** (vs reacomodación automática de `order-reaccommodation-bl`). Conserva scaffold (`jsonplaceholder.client`).
