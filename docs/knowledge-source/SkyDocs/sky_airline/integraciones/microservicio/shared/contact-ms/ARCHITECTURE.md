# contact-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **contacto/booking** con scaffold de plantilla. Pensado para gestión de contacto/reservas, conserva el CRUD base (user + booking) de la plantilla `ms-arquitecturabase-nestjs`. Documentado según su estado real.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: shared

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-booking` / `create-booking` | Booking (funcionalidad propia) |
| `register` / `login` / `validate` | Scaffold de plantilla |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- ⚠️ Scaffold de plantilla (mismo patrón que `translate-bl`, etc.); verificar vigencia con el equipo.
