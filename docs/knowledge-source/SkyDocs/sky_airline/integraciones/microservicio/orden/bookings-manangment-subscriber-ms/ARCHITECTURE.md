# bookings-manangment-subscriber-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de gestión de bookings** (dominio orden). Consume los eventos de booking-management y procesa la reserva. Es el 'lado consumer' del pipeline de booking. (Typo `manangment` en el nombre.)

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de `bookings-manangment-publisher-ms`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
_Suscriptor (consume booking-management y procesa la reserva)._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de booking-management (orden); par con `bookings-manangment-publisher-ms`.
