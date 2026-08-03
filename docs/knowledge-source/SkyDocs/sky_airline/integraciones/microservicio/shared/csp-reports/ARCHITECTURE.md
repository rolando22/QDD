# csp-reports
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **reportes CSP** con scaffold de plantilla. Pensado para generar reportes (Content Security Policy o similar), conserva el CRUD base de la plantilla + un `create-report`. Documentado según su estado real.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: shared · **Upstream**: exchange `test-ex` (placeholder)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-report` / `user-created` | Reportes (propio) |
| `register` / `get-user` / `create-user` | Scaffold de plantilla |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- ⚠️ Scaffold de plantilla (exchange `test-ex`); verificar vigencia.
