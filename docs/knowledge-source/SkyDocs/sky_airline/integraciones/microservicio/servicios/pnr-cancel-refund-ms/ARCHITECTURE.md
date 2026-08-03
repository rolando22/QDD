# pnr-cancel-refund-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **cancelación de PNR en Sabre con refund de ticket**. Ejecuta contra
Sabre (SOAP) la cancelación de la reserva y el refund del ticket, gestionando el
contexto, la impresora asignada y la sesión. Es la capa de integración Sabre del par
con `pnr-cancel-refund-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `pnr-cancel-refund-bl` (HTTP `v1/pnr/cancel/*`)
- **Llamo a**: Sabre (SOAP — cancel + refund ticket)

---

## Stack

- Runtime: Node.js + NestJS · Integración Sabre (SOAP) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `cancel-request` / `cancel-confirm` / `cancel-reservation` | Cancela la reserva (request/confirm) |
| `refund-ticket` | Refund del ticket en Sabre |
| `context-and-assign-printer` | Contexto + impresora |

---

## HTTP API

**Base path**: `/v1/pnr/cancel`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/pnr/cancel/request` | Solicita la cancelación |
| `POST` | `/v1/pnr/cancel/confirm` | Confirma la cancelación |

---

## Flujo principal

```
1. pnr-cancel-refund-bl → GET /request → POST /confirm
2. Sabre → cancel reservation + refund-ticket (SOAP)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Capa **MS** (Sabre SOAP) del par con `pnr-cancel-refund-bl`. Complementa a `sabre-reservation-cancel-il` y `ticket-status-change-il`. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
