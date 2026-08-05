# process-payment-link-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio que **procesa el pago vía Payment Link**. Dado un PNR, valida la
reserva, la recupera de Sabre, y ejecuta el ticketing/cambio (emisión o exchange) tras
el pago del link. Es el backend que convierte un pago por payment link en la emisión/
cambio efectivo de la reserva.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el flujo de Payment Link tras el pago (HTTP `reservation/*`)
- **Llamo a**: `reservation-management-sabre-ms`, `booking-sabre-management-ms`, `servicios-ticket-management-bl`, `wallet-logs-ms`

---

## Stack

- Runtime: Node.js + NestJS · Integración Sabre · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `validate-reservation-data` | `GET reservation/:pnr/validate` | Valida la reserva |
| `get-sabre-reservation` | `GET reservation/:pnr` | Recupera la reserva de Sabre |
| `process-ticketing` / `process-ticketing-custom` | `POST reservation` | Emite el ticket |
| `process-exchange` | interno | Procesa el cambio (exchange) |

---

## HTTP API

**Base path**: `/reservation`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/reservation/:pnr/validate` · `/reservation/:pnr` | Validar / recuperar reserva |
| `POST` | `/reservation` | Procesar ticketing/exchange |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PL as Pago por Payment Link
    participant PP as process-payment-link-bl
    participant SAB as Sabre (reservation-management / booking)

    PL->>PP: GET /reservation/:pnr/validate
    PP->>SAB: recupera la reserva
    PL->>PP: POST /reservation (pago ok)
    PP->>SAB: process-ticketing / process-exchange (emite/cambia)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Convierte el **pago por payment link** en emisión/cambio efectivo. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).
