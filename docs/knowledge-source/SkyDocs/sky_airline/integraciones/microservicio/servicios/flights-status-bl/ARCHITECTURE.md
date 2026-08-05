# flights-status-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **estado de vuelos** (flight status). Expone el estado de un vuelo
(en horario, demorado, cancelado, aterrizado) a los canales (web/app/atención), incluyendo
el modo charter-off. Consume el estado crudo de `flights-status-ms` y lo enriquece con la
estación. Es el "¿dónde va mi vuelo?" del ecosistema.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: web/app/atención (HTTP `flight/status/v1`, `flight/status/charter-off/v1`)
- **Llamo a**: `flights-status-ms`, `ops-crud-station`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-flight` | Estado del vuelo |
| `get-flight-charter-off` | Estado en modo charter-off |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/flight/status/v1` | Estado de vuelo |
| `GET`  | `/flight/status/charter-off/v1` | Estado (charter-off) |

---

## Flujo principal
```
1. Web/app → GET /flight/status/v1
2. flights-status-ms → estado crudo; ops-crud-station → estación
3. devuelve el estado enriquecido
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Capa BL del estado de vuelos (par con `flights-status-ms`). Conserva scaffold (`jsonplaceholder.client`).
