# business-reports-subscriber
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de reportes/movimientos B2B**. Consume los movimientos publicados (incl. cancelaciones/full-refund del portal estatal) y los registra para la reportería. Es el 'lado consumer' de los movimientos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `stateportal-cancelation` y movimientos

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `register-movement` / `register-full-refund-movement` | Registra movimientos |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de movimientos B2B; par con `business-reports-publisher`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
