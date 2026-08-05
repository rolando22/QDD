# app-refunds
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **devoluciones para la app móvil**. Expone las devoluciones del usuario (`refunds/:userId`) para la app, y reacciona a la confirmación de ticket (`ticket-confirmed`). Es el backend de la vista de devoluciones de `sky-app`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `sky-app` (HTTP `refunds/:userId`)
- **Upstream mío** (RabbitMQ): `ticket-confirmed`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `refund` | Devoluciones del usuario |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de devoluciones de la **app móvil**. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
