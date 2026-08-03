# business-job
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Job del canal B2B.** Cron que gestiona el vencimiento de las reservas corporativas (bookings-expired): detecta y procesa las reservas que expiraron sin pago. Automatiza la limpieza/conciliación de bookings B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `bookings-expired` | Procesa reservas expiradas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Job de **reservas expiradas** B2B; complementa a `business-conciliation`.
