# refund-alert-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **almacenamiento/consulta de alertas de devolución**. Persiste las
alertas de refund y las expone (crear/consultar/actualizar) para el backoffice. Es la
capa de datos del par con `refund-alert-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `refund-alert-bl`, `skyin-refund-control-module` (HTTP `v1/refund/alert`)
- **Persisto**: las alertas en MongoDB

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-alert-refund` | `POST v1/refund/alert` | Crea la alerta |
| `get-alert-refund` | `GET v1/refund/alert` | Consulta alertas |
| `update-refund` | `PUT v1/refund/alert` | Actualiza la alerta |

---

## HTTP API

**Base path**: `/v1/refund/alert`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST`/`GET`/`PUT` | `/v1/refund/alert` | CRUD de alertas de devolución |

---

## Flujo principal

```
1. refund-alert-bl / skyin-refund-control-module → CRUD /v1/refund/alert
2. persiste/consulta las alertas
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

- Capa **MS** (datos) del par con `refund-alert-bl` (productor). Consumido por `skyin-refund-control-module`.
- Conserva scaffold (`jsonplaceholder.client`).
