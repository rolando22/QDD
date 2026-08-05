# corporate-publisher-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **publicador del canal corporativo (B2B)**. Publica a RabbitMQ los eventos del negocio corporativo: booking, sucursal (branch), email, resultado de MS. Desacopla a los servicios corporativos de sus consumidores (auditoría, notificación, conciliación).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: MS corporativos (HTTP `/publishBooking`, ...)
- **Publico** (RabbitMQ): `corporate-published` (booking/branch/email/ms-result)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `publish-booking` / `publish-branch` / `publish-email` / `publish-event` / `publish-ms-result` | Publica el evento correspondiente |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/publishBooking` | Publica booking corporativo |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **Hub de publicación** del canal corporativo; referenciado por casi todos los `corporate-*` y `public-market-*`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
