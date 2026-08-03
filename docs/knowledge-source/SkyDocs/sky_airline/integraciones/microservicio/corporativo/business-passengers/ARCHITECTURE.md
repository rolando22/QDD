# business-passengers
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **pasajeros frecuentes del canal B2B**. Gestiona la libreta de pasajeros frecuentes de una empresa (crear/actualizar/borrar en lote/consultar), para agilizar la carga de pasajeros en la compra corporativa.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `frequent-passengers`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-frequent-passengers` / `update-frequent-passenger` / `bulk-delete-frequent-passengers` | Gestión |
| `get-frequent-passengers` | Consulta |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Libreta de **pasajeros frecuentes** B2B. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
