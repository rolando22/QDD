# corporate-booking-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **reservas corporativas**. Consulta, cancela y actualiza el estado de las reservas del canal B2B, y verifica si una empresa ya compró (has-buy). Es la gestión de reservas del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `v1/booking`)
- **Upstream**: `corporate-booking-subscriber-ms` (registra desde eventos)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-bookings` / `get-booking-by-params` | Consulta de reservas |
| `cancel-reservation` / `update-status-booking` | Cancela/actualiza |
| `has-buy` | ¿La empresa ya compró? |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/booking` | Consultar reservas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Reservas del canal **B2B**; par con `corporate-booking-subscriber-ms` (registro por eventos). Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
