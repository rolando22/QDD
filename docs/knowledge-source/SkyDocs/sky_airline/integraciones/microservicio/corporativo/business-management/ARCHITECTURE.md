# business-management
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **gestión de empresas B2B**. Es la fuente de verdad de las empresas y sus sucursales en el canal corporativo: consulta empresas (por actividad comercial), sucursales por empresa, y datos para SKYIN. Consumido por casi todo el ecosistema B2B/mercado público.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `business-login`, `public-market-*`, `skyin-*`, redirecciones (HTTP `businesses`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-businesses` / `get-business-by-commercial-activity` | Empresas |
| `get-branchoffices-by-businesses` / `get-branchoffices-by-business-skyin` | Sucursales por empresa |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **Fuente de verdad de empresas** del B2B; referenciado por login, mercado público y SKYIN. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
