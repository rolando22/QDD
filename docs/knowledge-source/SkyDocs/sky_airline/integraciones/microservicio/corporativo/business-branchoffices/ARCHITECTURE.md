# business-branchoffices
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **sucursales del canal B2B** (branch offices). Gestiona el CRUD de sucursales de las empresas: alta interna, consulta (main-data, por ids), actualización. Es la fuente de datos de sucursales del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `business-management`, `business-login`, portal (HTTP `branchoffices`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `internal-create-branchoffice` / `update-branchoffice` | Alta/actualización |
| `get-branchoffices` / `get-branchoffices-by-ids` | Consulta |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Sucursales del **B2B** (datos); par con `business-branchoffices-publisher`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
