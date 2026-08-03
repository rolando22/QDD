# register-affectation-bl
> Versión: 1.7.0 | Última actualización: 07-07-2026

Servicio de **afectaciones de vuelo** (flight affectations). Escucha los cambios
operacionales de vuelos (cancelaciones, reprogramaciones, movimientos) y determina
qué PNRs/pasajeros quedan **afectados**, acumulándolos y procesando su
reacomodación (reaccommodation). Es la fuente de verdad de qué reservas fueron
impactadas por una disrupción operacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `pdc-extractor-exch` (movimientos de vuelo), `register-affectation-exch` (movimiento de PNR afectado), `sws-queue-core` (colas de revisión de PNR reaccom)
- **Me consultan**: `get-reservation-bff` y flujos que necesitan saber si un PNR está afectado (HTTP `GET /v1/affectations`)
- **Llamo a**: `sws-trip-search-ms`, `sws-integration-retrieve-pnr`, `operational-time-bl`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `register-affectations_qa_db`
- Mensajería: `@golevelup/nestjs-rabbitmq` (múltiples consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (6 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `process-flight-movement` | Procesa un movimiento de vuelo entrante |
| `process-affected-flight-movement` | Determina vuelos afectados |
| `affected-pnr` / `affectation` | Marca PNRs afectados |
| `process-affectation` | Procesa la afectación |
| `process-reaccom-affectation` | Reacomodación de PNRs afectados |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/affectations` | Consulta afectaciones (por PNR/vuelo) |

> Servicio mayormente **event-driven**: la entrada principal es RabbitMQ.

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `flight-movement` | `pdc-extractor-exch` | `flight-updated` | `flight-movement-updated` → procesa movimiento |
| `affected-pnr` | `register-affectation-exch` | `affected-pnr-movement` | `affected-pnr` |
| (reaccom) | `sws-queue-core` | `pnr_queue_rev_401/402/403` | `process-affected-reacom-pnr` |

---

## Base de datos MongoDB

DB QA: `register-affectations_qa_db`

| Colección | Contenido |
|-----------|-----------|
| `flightMovements` | Movimientos de vuelo recibidos |
| `passengerAffectations` | Pasajeros/PNRs afectados |
| `pnrAcumulator` | Acumulador de PNRs a procesar |

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `sws-trip-search-ms` | `http://sws-trip-search-ms-auto-deploy...:3000` | Búsqueda de viaje/reacom |
| `sws-integration-retrieve-pnr` | `http://sws-integration-retrieve-pnr-auto-deploy...:3000` | Datos del PNR |
| `operational-time-bl` | `http://operational-time-bl-auto-deploy...:3000` | Tiempos operacionales |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OPS as Operaciones (pdc-extractor)
    participant BUS as RabbitMQ
    participant RA as register-affectation-bl
    participant SWS as sws-trip-search-ms
    participant DB as MongoDB

    OPS->>BUS: publish pdc-extractor-exch/flight-updated
    BUS->>RA: flight-movement (movimiento)
    RA->>DB: guarda flightMovements
    RA->>RA: determina PNRs afectados
    RA->>SWS: busca opciones de reacomodación
    RA->>DB: passengerAffectations / pnrAcumulator
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/register-affectation-bl.yml`
