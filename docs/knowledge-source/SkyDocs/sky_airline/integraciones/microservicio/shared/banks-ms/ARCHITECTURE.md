# banks-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **catálogo de bancos**. Devuelve la lista de bancos (para selección en devoluciones/transferencias/conciliación). Es un catálogo pequeño y transversal.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: devoluciones, conciliación, wallet (HTTP `v1/bank`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-banks` | Lista de bancos |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Catálogo transversal de **bancos**; consumido por devoluciones/conciliación.
