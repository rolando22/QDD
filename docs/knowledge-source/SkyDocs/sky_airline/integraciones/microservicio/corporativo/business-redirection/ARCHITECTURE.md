# business-redirection
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **redirecciones del canal B2B**. Gestiona las URLs/redirecciones del portal corporativo (retorno entre pasos/plataformas), resolviendo la empresa por id. Equivalente a `public-market-redirection` en el B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `redirection`)
- **Llamo a**: `business-management`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-redirection` / `update-redirection` / `get-redirection` | CRUD de redirecciones |
| `get-business-name-by-id` | Empresa por id |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Redirecciones del **B2B**; análogo a `public-market-redirection`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
