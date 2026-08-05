# charters-sales-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **ventas de vuelos chárter**. Gestiona las ventas de chárter (vuelos contratados): lista y crea chárters, obtiene detalle de vuelo y zona horaria del aeropuerto. Es el backend de `skyin-charters-module`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `skyin-charters-module` (HTTP `v1/list`, create)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-charters-sales` / `create-charter` | Lista/crea chárter |
| `get-flight-details` / `get-airport-tz` | Detalle vuelo / zona horaria |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/list` | Lista de chárters |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de `skyin-charters-module` (ventas chárter).
