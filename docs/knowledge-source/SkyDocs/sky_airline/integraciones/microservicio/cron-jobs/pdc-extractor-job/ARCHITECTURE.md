# pdc-extractor-job
> Versión: Python/Flask | Última actualización: 14-07-2026

Job **extractor de datos de PDC** (planificación de tripulaciones / crew) de Sky. Lee el sistema PDC desde una base **MSSQL**, normaliza las entidades de crew y operación (tripulantes, posiciones, información de crew, legs, estaciones, timezones, direcciones), las persiste en **MongoDB** y **publica eventos por RabbitMQ** (created/modified por entidad) para que el resto del ecosistema se mantenga sincronizado con el maestro de tripulaciones. Cada extractor corre como worker en segundo plano, disparado por endpoints Flask protegidos por auth-cloud.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Fuente (upstream)**: **MSSQL** del sistema PDC (`PDC_DATABASE_*`).
- **Persistencia**: **MongoDB** (`PDC_MONGODB_URI`).
- **Yo publico (RabbitMQ)**: un par de exchanges (created/modified) por cada entidad extraída — ver tabla.
- **Auth**: auth-cloud (`AUTCLOUD_URI`, decorador `@auth_decorator('read:crews-info')`).
- **Consumidores**: servicios operacionales/SkyOps que necesitan el maestro de crew (ver `EVENTOS.md`).

---

---

## Stack

- Runtime: **Python 3 + Flask** (`main.py`), workers en threads (daemon)
- Fuente: **MSSQL** (`core/database.py`) — sistema PDC
- Persistencia: **MongoDB** (`core/mongodb.py`, pymongo)
- Mensajería: **RabbitMQ** (`core/publisher.py`) — exchanges por entidad
- Local: docker-compose (Redis + RabbitMQ + app)

---

## HTTP API (Flask — dispara extractores)

| Endpoint | Descripción |
|----------|-------------|
| `GET /` · `/live` · `/ready` | Health (chequea conexión Mongo) |
| `GET /flightcrewinfo` | Lanza worker de flight crew info |
| `GET /flightcrewinfoclear` | Limpia la colección de flight crew info |
| `GET /crewinfo` | Lanza worker de crew info |
| `GET /...` | (un endpoint por dominio: crew_member, crew_pos, legs, station, timezone, address) |

> Endpoints protegidos con `@auth_decorator('read:crews-info')`. Responden `202` y ejecutan el extractor en background.

---

## RabbitMQ (Publica)

Pares de exchanges **created / modified** por entidad (`PDC_RABBITMQ_EXCHANGE_*`):

| Entidad | Exchanges |
|---------|-----------|
| Crew member | `..._CREWMEMBER_CREATED` / `_MODIFIED` |
| Crew position | `..._CREWPOS_CREATED` / `_MODIFIED` |
| Crew info | `..._CREWINFO_CREATED` (+ modified) |
| Flight crew info | `..._FLIGHTCREWINFO_CREATED` / `_MODIFIED` |
| Leg | `..._LEG_CREATED` / `_MODIFIED` |
| Station | `..._STATION_CREATED` / `_MODIFIED` |
| Timezone | `..._TIMEZONE_CREATED` / `_MODIFIED` |
| Address | `..._ADDRESS_CREATED` / `_MODIFIED` |

---

## Dominios extraídos (`domain/`)

`crew_member`, `crew_member_demand`, `crew_pos_position`, `crew_info`, `flight_crew_info`, `legs`, `legs_demand`, `station`, `address`, `timezone` — cada uno con su `service` (worker de extracción/sync).

---

## Variables de entorno (relevantes)

```
PDC_DATABASE_HOST/PORT/NAME/USER/PASSWORD   # fuente MSSQL
PDC_MONGODB_URI / PDC_MONGODB_DB_NAME       # persistencia
PDC_RABBITMQ_URL/HOST/USER/PASSWORD
PDC_RABBITMQ_EXCHANGE_*_CREATED / _MODIFIED # publicación por entidad
AUTCLOUD_URI                                # auth-cloud
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OP as Operador/CI
    participant JOB as pdc-extractor-job (Flask)
    participant SQL as MSSQL (PDC)
    participant DB as MongoDB
    participant MQ as RabbitMQ

    OP->>JOB: GET /crewinfo (auth-cloud)
    JOB-->>OP: 202 (worker en background)
    JOB->>SQL: Extrae crew/legs/stations
    JOB->>DB: Upsert entidades (detecta created/modified)
    JOB->>MQ: Publica *_CREATED / *_MODIFIED por entidad
```

---

## Notas especiales

- **Python/Flask** (no Node) — extractor ETL disparado por HTTP, no un cron auto-programado (el scheduling es externo: se golpean los endpoints).
- **Alto valor para `EVENTOS.md`**: publica ~16 exchanges (created/modified × 8 entidades) del maestro de crew — mantener sincronizado el catálogo.
- El `README` marca "Todo: Refine code and separate from main" → deuda técnica conocida en `main.py`.
- Fuente MSSQL del sistema PDC: dependencia externa crítica.
