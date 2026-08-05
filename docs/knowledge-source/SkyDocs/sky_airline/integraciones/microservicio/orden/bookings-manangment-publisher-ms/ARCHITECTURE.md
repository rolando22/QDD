# bookings-manangment-publisher-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **publicador de gestión de bookings** (dominio orden). Recibe la solicitud de booking-management y publica el evento (y su fallo) para el pipeline de booking. Es el 'lado publisher' de booking-management. (Typo `manangment` en el nombre.)

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: booking (HTTP `v1/booking-management`)
- **Publico** (RabbitMQ): booking-management

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `booking-management` / `process-booking` | Procesa/publica |
| `booking-management-failure` | Publica el fallo |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Publisher de booking-management (orden); par con `bookings-manangment-subscriber-ms`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
