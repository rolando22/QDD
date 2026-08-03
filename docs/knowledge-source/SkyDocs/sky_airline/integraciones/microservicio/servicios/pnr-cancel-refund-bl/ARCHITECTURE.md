# pnr-cancel-refund-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **cancelación de PNR con devolución**. Cotiza (`quote`) y ejecuta
(`full`) la cancelación de una reserva con su devolución asociada: recupera el PNR,
calcula el monto a devolver y coordina la cancelación en Sabre y el offload. Es el
backend que usa `mmb-refund` para cancelar+devolver.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-refund`, flujos de cancelación (HTTP `v1/pnr/cancel/*`)
- **Llamo a**: `pnr-information-init`, `offload-request`, `pnr-cancel-refund-ms`, session-manager

---

## Stack

- Runtime: Node.js + NestJS · Integración Sabre · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `pnr-cancel-quote` | `POST v1/pnr/cancel/quote` | Cotiza la cancelación + devolución |
| `pnr-cancel-full` / `pnr-cancel-execute` | `POST v1/pnr/cancel/full` | Ejecuta la cancelación completa |

---

## HTTP API

**Base path**: `/v1/pnr/cancel`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/pnr/cancel/quote` | Cotizar cancelación |
| `POST` | `/v1/pnr/cancel/full` | Ejecutar cancelación completa |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MR as mmb-refund
    participant CB as pnr-cancel-refund-bl
    participant PNR as pnr-information-init
    participant MS as pnr-cancel-refund-ms (Sabre)

    MR->>CB: POST /v1/pnr/cancel/quote
    CB->>PNR: recupera el PNR
    CB-->>MR: monto de la cancelación
    MR->>CB: POST /v1/pnr/cancel/full
    CB->>MS: cancela en Sabre + offload
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Backend de cancelación+devolución de `mmb-refund`. Par BL con `pnr-cancel-refund-ms` (Sabre). Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md) y [flujo-mmb.md](../../../../flujos/flujo-mmb.md).
