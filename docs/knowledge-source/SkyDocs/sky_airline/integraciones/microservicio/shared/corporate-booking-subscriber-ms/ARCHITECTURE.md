# corporate-booking-subscriber-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de reservas corporativas**. Consume los eventos de booking (crear/actualizar/cancelar) y los aplica en `corporate-booking-bl`. Es el consumer que mantiene sincronizadas las reservas B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de booking corporativo
- **Llamo a**: `corporate-booking-bl`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `register-booking` / `update-booking` | Registra/actualiza |
| `booking-amqp-event` / `cancel-booking-amqp-event` / `update-booking-amqp-event` | Router de eventos |

---

## HTTP API
_Suscriptor puro (sin HTTP)._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de reservas B2B; par con `corporate-booking-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
