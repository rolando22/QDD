# business-reports-publisher
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **publicador de reportes/movimientos B2B**. Publica los movimientos del portal estatal/corporativo (`movement/stateportal`) a RabbitMQ para la reportería y conciliación. Es el 'lado publisher' de los movimientos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal (HTTP `/movement/stateportal/publish`)
- **Publico** (RabbitMQ): movimientos

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `publish-movement` | Publica el movimiento |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Publisher de movimientos B2B; par con `business-reports-subscriber`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
