# ink-extractor-job
> Versión: Python/Flask | Última actualización: 14-07-2026

Job **extractor de manifiestos de vuelo desde INK/DCS** de Sky. Consulta la integración **INK** (sistema de reservas/DCS) y extrae los **manifiestos de pasajeros**, el **detalle de legs**, el **seatplan** y los **manifiestos expandidos**, los persiste en **MongoDB (DCS)** y **publica eventos de manifiesto por RabbitMQ** (created/modified/failed) para que el ecosistema operacional (passreader, boarding) se mantenga sincronizado. Es el hermano de `pdc-extractor-job` para el dominio DCS/manifiestos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Fuente (upstream)**: **INK** (`INK_API_INTEGRATION_MS_URL`, X-API-Key) — DCS/reservas. También `DCS_FLIGHT_MS_URL`, `OPS_CRUD_STATION_IL_URL`.
- **Persistencia**: **MongoDB** DCS (`DCS_MONGODB_URI`) — y lee PDC (`PDC_MONGODB_URI`).
- **Yo publico (RabbitMQ)**: exchanges `..._MANIFEST_CREATED` / `_MODIFIED` / `_FAILED`, `..._INKEXTRACTOR`.
- **Consumidores**: servicios de embarque/operaciones (`operaciones_ms`/`crud`, passreader) que necesitan manifiestos.

---

---

## Stack

- Runtime: **Python 3 + Flask** (`main.py`), workers en threads
- Fuente: **INK** (API de integración DCS) — no MSSQL directo (corrige el doc previo)
- Persistencia: **MongoDB** (pymongo)
- Mensajería: **RabbitMQ** (exchanges de manifiesto) + Redis local
- Local: docker-compose (Redis + RabbitMQ + app)

---

## HTTP API (Flask — dispara extractores)

| Endpoint | Descripción |
|----------|-------------|
| `GET /` · `/live` · `/ready` | Health |
| `GET /manifest` | Lanza el worker de extracción de manifiestos (idle→running) |
| `GET /manifestclear` | Limpia la colección de manifiestos |

---

## Dominios extraídos (`domain/`)

`sky_manifest`, `sky_leg_detail`, `sky_leg_seatplan`, `sky_expanded_manifests` — cada uno con su `service` (worker de extracción/sync desde INK).

---

## RabbitMQ (Publica)

| Exchange (config) | Cuándo |
|-------------------|--------|
| `DCS_RABBITMQ_EXCHANGE_MANIFEST_CREATED` | Manifiesto nuevo |
| `DCS_RABBITMQ_EXCHANGE_MANIFEST_MODIFIED` | Manifiesto modificado |
| `DCS_RABBITMQ_EXCHANGE_MANIFEST_FAILED` | Fallo de extracción |
| `DCS_RABBITMQ_EXCHANGE_INKEXTRACTOR` | Eventos del extractor |

---

## Variables de entorno (relevantes)

```
INK_API_INTEGRATION_MS_URL / _X_API_KEY / _AUTHORIZATION   # fuente INK
DCS_FLIGHT_MS_URL ; OPS_CRUD_STATION_IL_URL
DCS_MONGODB_URI / _DB_NAME ; PDC_MONGODB_URI / _DB_NAME
DCS_RABBITMQ_* (host/user/pass/vhost + exchanges MANIFEST_*)
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OP as Operador/scheduler
    participant JOB as ink-extractor-job (Flask)
    participant INK as INK (DCS)
    participant DB as MongoDB (DCS)
    participant MQ as RabbitMQ

    OP->>JOB: GET /manifest
    JOB->>INK: Extrae manifiestos/legs/seatplan
    JOB->>DB: Upsert (detecta created/modified)
    JOB->>MQ: Publica MANIFEST_CREATED / _MODIFIED (o _FAILED)
```

---

## Notas especiales

- **Fuente INK, no MSSQL directo**: consume la API de integración INK (`INK_API_INTEGRATION_MS`), corrige la descripción previa.
- **Alto valor para `EVENTOS.md`**: publica los exchanges MANIFEST — mantener el catálogo sincronizado.
- **Python/Flask**, disparado por HTTP (scheduling externo). Familia de `pdc-extractor-job`.
