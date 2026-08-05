# pdc-extractor-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **extractor de movimientos de vuelo (PDC)**. Recibe/procesa los mensajes
de movimiento (MVT — Movement Messages: despegue, aterrizaje, cambios de leg) y los
publica a RabbitMQ para que el resto reaccione (afectaciones). Audita cada movimiento.
Es la fuente operacional de los cambios de vuelo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: sistemas operacionales (HTTP `/mvt`) + auditoría
- **Publico** (RabbitMQ): `pdc-extractor-exch` / `flight-updated` (leg modificado, movimiento)
- **Downstream**: `register-affectation-bl` ([flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md))

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Mensajería `@golevelup/nestjs-rabbitmq` (publisher) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `publish-flight-movement` / `publish-leg-modified-mq` | Publica el movimiento/leg modificado |
| `save-audits` / `get-audits` / `search-audit` / `audits-publisher` | Auditoría de movimientos |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/mvt` | Movimientos de vuelo (MVT) |
| (audit) | `/...` | Auditoría |

---

## RabbitMQ (Publica)

| Exchange | Routing Key | Cuándo |
|----------|-------------|--------|
| `pdc-extractor-exch` | `flight-updated` | Movimiento/leg modificado |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OPS as Operaciones (MVT)
    participant PDC as pdc-extractor-ms
    participant BUS as RabbitMQ
    participant AFF as register-affectation-bl

    OPS->>PDC: /mvt (movimiento de vuelo)
    PDC->>PDC: save-audits
    PDC->>BUS: pdc-extractor-exch / flight-updated
    BUS->>AFF: procesa afectaciones
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- **Origen de la cadena de afectaciones**: publica `pdc-extractor-exch/flight-updated` que consume `register-affectation-bl`. Ver [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md).
