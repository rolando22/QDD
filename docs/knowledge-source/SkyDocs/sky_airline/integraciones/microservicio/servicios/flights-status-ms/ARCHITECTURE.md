# flights-status-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **estado de vuelo (datos)**. Recupera el estado crudo de un vuelo desde la
fuente operacional (`flight`), sirviendo el dato a `flights-status-bl`. Es la capa de datos
del estado de vuelos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `flights-status-bl` (HTTP `v1/flight/status`)
- **Llamo a**: `flight` (`flight.client`), security

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-flight` | `GET v1/flight/status` | Estado crudo del vuelo |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/flight/status` | Estado del vuelo |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Capa **MS** (datos) del par con `flights-status-bl`. La caché de estado la refresca `flight-status-extractor-ms`.
