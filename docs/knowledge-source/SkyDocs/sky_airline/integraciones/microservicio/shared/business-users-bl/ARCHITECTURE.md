# business-users-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **usuarios del canal B2B**. Consulta usuarios (por id, comprador, filtros globales) y exporta a Excel. Es la vista de negocio sobre `business-users` para el portal/backoffice corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal/backoffice corporativo (HTTP `v1/excel/users`, consultas de usuario)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-user-by-id` / `get-user-buyer-by-id` / `get-global-users-by-filter` | Consulta de usuarios |
| (Excel) | Export a Excel |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Vista BL de `business-users` (datos); export Excel. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
