# public-market-redirection
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **redirecciones del Mercado Público**. Gestiona las URLs/redirecciones
del canal estatal (por ejemplo, el retorno desde la plataforma de compras públicas o
entre pasos del flujo), resolviendo la empresa por id. Es el orquestador de navegación
externa/entre-pasos del canal.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends/flujo del mercado público (HTTP `redirection`)
- **Llamo a**: `business-management`, `corporate-publisher-ms`

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-redirection` / `update-redirection` / `get-redirection` | CRUD de redirecciones |
| `get-business-name-by-id` | Resuelve la empresa por id |

---

## HTTP API

**Base path**: `/redirection` — `POST /`, `GET /`

---

## Flujo principal

```
1. Flujo PM → GET/POST /redirection
2. Resuelve la URL de retorno/siguiente paso (por empresa)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Orquesta la **navegación externa/entre-pasos** del canal estatal. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
