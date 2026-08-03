# business-bookings-subscriber
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de reservas B2B**. Consume los eventos del registro (`registry-management-IS`) para registrar/actualizar la reserva corporativa, incluyendo el time-limit BNPL y las reservas del portal estatal. Es el consumer de reservas del B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `registry-management-IS`
- **Llamo a**: `business-bookings`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `register-reservation` / `update-reservation` | Registra/actualiza |
| `update-bnpl-timelimit` / `update-stateportal-reservation` | BNPL / estatal |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de reservas B2B; par con `business-bookings`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
