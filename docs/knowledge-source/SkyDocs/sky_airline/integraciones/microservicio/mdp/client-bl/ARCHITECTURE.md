# client-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **clientes** (dominio wallet/mdp). Gestiona el CRUD de clientes, sus tipos, y resuelve el cliente para la línea de crédito. Es la capa de negocio de la entidad cliente del wallet.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de wallet/crédito (HTTP `client-type`, cliente)
- **Llamo a**: `client-crud-ms`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-client` / `update-client` / `query-client` / `get-client` | CRUD de cliente |
| `get-client-for-creditline` | Cliente para línea de crédito |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Entidad **cliente** del wallet; par con `client-crud-ms` (datos). Relacionado con `wallet-credit-line-*`.
