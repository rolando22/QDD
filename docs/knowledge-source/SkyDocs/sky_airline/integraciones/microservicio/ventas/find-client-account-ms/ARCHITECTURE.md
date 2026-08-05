# find-client-account-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **búsqueda de cuenta de cliente**. Busca la cuenta del cliente (incluyendo
perfiles legacy) por criterio, adaptando el formato antiguo al actual. Es un buscador de
cuentas usado por flujos que necesitan resolver la identidad del cliente.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de venta/atención (HTTP `v1/client-account/search`)
- **Adapta**: perfiles legacy (`legacy-profile.adapter`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-client-account` | `GET v1/client-account/search` | Busca la cuenta del cliente (incl. legacy) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/client-account/search` | Buscar cuenta de cliente |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Buscador de cuentas con **adaptación de perfiles legacy**. Complementa a `accounts-ms`/`sky-login-bff`.
