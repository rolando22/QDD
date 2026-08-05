# corporate-business-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **empresas del canal corporativo**. Busca/crea empresas, resuelve emails por sucursal, consulta el crédito disponible y verifica compras. Es la fuente de verdad de la entidad empresa en el B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal/servicios corporativos (HTTP `v1/state/entity`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `search-business` / `create-business` | Busca/crea empresa |
| `get-emails-by-branchoffices` | Emails por sucursal |
| `get-credit` / `has-buy` | Crédito / compras |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/state/entity/list` | Lista de empresas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Entidad **empresa** del B2B; complementa a `business-users`/`public-market-business`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
