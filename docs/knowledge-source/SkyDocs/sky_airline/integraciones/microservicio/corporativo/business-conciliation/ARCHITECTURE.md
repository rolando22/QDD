# business-conciliation
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **conciliación de reservas B2B**. Detecta y gestiona las reservas corporativas expiradas (no pagadas), para su conciliación/limpieza. Es una pieza de cuadratura de bookings del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: finanzas/jobs (HTTP `business-bookings/expired`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `expired-bookings` | Reservas expiradas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Conciliación de **reservas expiradas** B2B; complementa a `corporate-conciliation-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
