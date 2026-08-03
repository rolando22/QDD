# public-market-business
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **empresas y sucursales del Mercado Público**. Administra las
empresas cliente del canal estatal, sus sucursales (branch offices), clusters de
negocio y ejecutivos asignados. Es la fuente de verdad de la estructura organizativa
(empresa → sucursal → ejecutivo) del mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `public-market-login`/`-user-auth`, backoffice corporativo (HTTP `branch-offices`, `business`)
- **Llamo a**: `business-login`, `business-branchoffices`, `corporate-publisher-ms`, `wallet`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `business_clusters`, `pm_branchoffices`, `business_executives`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-branchoffices` / `get-branchoffices-by-businesses` / `get-branchoffices-by-ids` | Consulta de sucursales |
| `create-branchoffice` / `update-branchoffice` / `assign-branch-office` | Gestión de sucursales |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/branch-offices` | `GET`, `POST /:branchOfficeId/fix` |
| `/` (business) | gestión de empresas |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `business_clusters` | Clusters de empresas |
| `pm_branchoffices` | Sucursales del mercado público |
| `business_executives` | Ejecutivos asignados |

---

## Flujo principal

```
1. Login/backoffice → GET /branch-offices (por empresa)
2. get-branchoffices-by-businesses → sucursales + ejecutivos
3. assign-branch-office → asigna sucursal a usuario
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Estructura organizativa (empresa→sucursal→ejecutivo) del canal estatal. Complementa a `business-users`/`business-branchoffices` (B2B general). Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
