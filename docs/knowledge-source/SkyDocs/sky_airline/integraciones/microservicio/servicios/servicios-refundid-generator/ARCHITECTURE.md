# servicios-refundid-generator
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **generador de id de devolución**. Genera un identificador único y
correlativo para cada devolución (refund-id), garantizando unicidad y trazabilidad
en el proceso de devoluciones. Es un servicio pequeño y muy consumido por el flujo
de refunds.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `register-refund-bl`, `refund-asr-il`, `servicios-ticket-management-bl`/`-mapping-bl`, `travel-bank-account-management-ms` (HTTP `refund-id/v1`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — persiste el correlativo
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `refund-id` | `POST refund-id/v1` | Genera el id de devolución (único/correlativo) |

---

## HTTP API

**Base path**: `/refund-id`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/refund-id/v1` | Generar refund-id |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant RR as register-refund-bl / refund-asr-il / tickets
    participant RG as servicios-refundid-generator
    participant DB as MongoDB

    RR->>RG: POST /refund-id/v1
    RG->>DB: incrementa correlativo (atómico)
    RG-->>RR: refund-id único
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

- Servicio **transversal al dominio devoluciones**: garantiza un id único por refund. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
