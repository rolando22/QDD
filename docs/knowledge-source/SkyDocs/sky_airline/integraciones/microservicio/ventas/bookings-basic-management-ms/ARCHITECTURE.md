# bookings-basic-management-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **gestión básica de reservas (booking)** contra el PSS/Sabre. Crea la reserva, actualiza pasajeros, hace override de la reserva y maneja las reservas fallidas. Es el core de creación de booking del flujo de venta.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujo de venta/registry (HTTP `v1/booking`)
- **Par**: `bookings-basic-management-bl` (BL)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-booking` / `update-passengers` / `override-reservation-booking` | Crea/actualiza booking |
| `failed-reservation` | Maneja reserva fallida |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Core de **creación de booking** (PSS/Sabre); par con `bookings-basic-management-bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
