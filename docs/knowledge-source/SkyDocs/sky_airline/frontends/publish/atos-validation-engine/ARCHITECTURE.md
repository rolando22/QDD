# atos-validation-engine
> Versión: (bl/ms) | Última actualización: 07-07-2026

Motor de **validación ATOS** (airports). Expone la validación de aeropuertos/estaciones para el proceso ATOS. Es un servicio pequeño y específico del flujo de validación.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `atos-validation-ms`, venta (HTTP `airports`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/airports` | Validación de aeropuertos |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Motor de validación **ATOS** (aeropuertos); par con `atos-validation-ms`.
