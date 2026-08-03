# sabre-reservation-cancel-il
> Versión: (il) | Última actualización: 07-07-2026

Capa de integración para **cancelar una reserva en Sabre** vía SOAP. Wrapper fino
que ejecuta la cancelación del PNR contra Sabre, gestionando la sesión. Se usa en
devoluciones/cancelaciones donde hay que anular la reserva en el GDS.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de cancelación/devolución (HTTP `v1/reservation/cancel`)
- **Llamo a**: Sabre (SOAP — cancel reservation) con `session-manager.client`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Integración: Sabre (SOAP/XML — cancel + change-context)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `cancel-reservation` | `POST /v1/reservation/cancel` | Cancela el PNR en Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/reservation/cancel` | Cancelar reserva |

---

## Dependencias externas (SOAP)

| Servicio | Cliente | Operaciones |
|----------|---------|-------------|
| Sabre | `sabre.client` + `session-manager.client` | cancel reservation, change-context (SOAP) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FL as Cancelación / devolución
    participant IL as sabre-reservation-cancel-il
    participant SAB as Sabre (SOAP)

    FL->>IL: POST /v1/reservation/cancel
    IL->>SAB: sesión + cancel reservation
    SAB-->>IL: confirmación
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

- **IL fino sobre SOAP** de Sabre. Complementa a `ticket-status-change-il` (cupones) y `pnr-information-init` en el conjunto de wrappers Sabre. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
