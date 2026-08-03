# refund-proactive-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **devoluciones proactivas**. Detecta reservas no-show (pasajero
que no se presentó) y las convierte automáticamente en una solicitud de devolución,
cambiando el estado de los cupones en Sabre. Es la devolución que Sky inicia sin que
el pasajero la pida.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `refund-proactive` / `nogo-to-refund`
- **Llamo a**: Sabre (VCR display / change status, vía `session-manager.client`)
- **Downstream**: `register-refund-bl` (registra la devolución proactiva)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `no-show-reservations`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Integración: Sabre (SOAP — VCR)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `noshow-to-refund` | RabbitMQ `nogo-to-refund` | Convierte un no-show en solicitud de devolución (+ cambia cupones en Sabre) |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `refund-proactive` | `nogo-to-refund` | `nogo-to-refund.messaging` → `noshow-to-refund` |

---

## Base de datos MongoDB

Colección `no-show-reservations` — reservas no-show a procesar para devolución.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OPS as Operaciones (no-show detectado)
    participant BUS as RabbitMQ (refund-proactive)
    participant PB as refund-proactive-bl
    participant SAB as Sabre
    participant RR as register-refund-bl

    OPS->>BUS: nogo-to-refund (no-show)
    BUS->>PB: noshow-to-refund
    PB->>SAB: cambia estado de cupones (VCR)
    PB->>RR: registra la devolución proactiva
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

- **Devolución iniciada por Sky** (no por el pasajero) ante no-show. Alimenta el eje proactivo de `register-refund-bl`/`refund-backoffice-bl` ([flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md)).
