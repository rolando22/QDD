# ink-sr-extractor-job
> Versión: Python/Flask | Última actualización: 14-07-2026

Variante **SR (reactiva/en tiempo real) del extractor de manifiestos INK/DCS**. A diferencia de `ink-extractor-job` (barrido por worker), éste expone endpoints para **cargar (`POST /manifestload`) y remover (`DELETE /manifestremove`)** manifiestos de forma reactiva, usa **Redis** para estado/deduplicación y **publica eventos de manifiesto por RabbitMQ** (created/modified/failed). Mantiene el manifiesto de vuelo sincronizado ante cambios puntuales.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Fuente**: **INK / DCS** (`DCS_FLIGHT_MS_URL`) — manifiestos.
- **Estado**: **Redis** (`DCS_REDIS_*`) para dedup/estado.
- **Yo publico (RabbitMQ)**: `..._MANIFEST_CREATED` / `_MODIFIED` / `_FAILED`.
- **Consumidores**: servicios de embarque/operaciones (passreader).

---

---

## Stack

- Runtime: **Python 3 + Flask** (`main.py`)
- Fuente: **INK/DCS** (`DCS_FLIGHT_MS_URL`)
- Estado: **Redis** (`DCS_REDIS_*`)
- Mensajería: **RabbitMQ** (exchanges MANIFEST)
- Local: docker-compose (Redis + RabbitMQ + app)

---

## HTTP API (Flask)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/` · `/live` · `/ready` | Health |
| `POST` | `/manifestload` | Cargar/sincronizar un manifiesto (reactivo) |
| `DELETE` | `/manifestremove` | Remover un manifiesto |
| `GET` | `/manifestclear` | Limpiar manifiestos |
| `GET` | `/manifest` | Worker de extracción |

---

## Dominio (`domain/`)

`sky_manifest` — extracción/sync del manifiesto.

---

## RabbitMQ (Publica)

`DCS_RABBITMQ_EXCHANGE_MANIFEST_CREATED` / `_MODIFIED` / `_FAILED`.

---

## Notas especiales

- **Reactivo, no batch**: la diferencia con `ink-extractor-job` es que expone **load/remove** puntual con **Redis** para estado; en vez de sólo el worker de barrido.
- **Alto valor para `EVENTOS.md`**: publica exchanges MANIFEST (junto con `ink-extractor-job`).
- **Python/Flask**. Familia de extractores INK/PDC/DCS.
