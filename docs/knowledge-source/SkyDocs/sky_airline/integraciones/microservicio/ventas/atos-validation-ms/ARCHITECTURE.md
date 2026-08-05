# atos-validation-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **validación ATOS** (retrieve station). Recupera/valida datos de estación (aeropuerto) para el proceso ATOS (validación de rutas/estaciones en la venta). Es un validador de estaciones del flujo de venta.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: venta/validación (HTTP `v1/retrieveStation`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `retrieve-station` | Recupera/valida la estación |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Validación **ATOS** (estaciones). Par con `atos-validation-engine`.
