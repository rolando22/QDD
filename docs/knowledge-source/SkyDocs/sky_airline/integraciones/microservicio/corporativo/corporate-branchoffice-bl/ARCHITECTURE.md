# corporate-branchoffice-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **sucursales corporativas**. Actualiza los datos de las sucursales (branch offices) de las empresas cliente. Es la gestión de sucursales del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal/gestión corporativa (HTTP `v1/branchoffice`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `update-branchoffice` | Actualiza la sucursal |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `PUT` | `/v1/branchoffice` | Actualizar sucursal |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Sucursales del **B2B**; complementa a `business-branchoffices`/`public-market-business`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
