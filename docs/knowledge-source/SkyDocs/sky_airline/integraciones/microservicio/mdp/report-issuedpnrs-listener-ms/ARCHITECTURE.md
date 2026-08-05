# report-issuedpnrs-listener-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **listener de PNRs emitidos**. Escucha los eventos de emisión de PNR y
de fallo de fulfillment, y los persiste (crea/actualiza) para alimentar la reportería
de emisión (`report-issuedpnrs-ms`). Es el "lado consumer" de la observabilidad de
emisión.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): eventos de emisión/fulfillment de PNR
- **Llamo a**: `issued-pnr-api` (`issued-pnr-api.client` → `report-issuedpnrs-ms`)

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Mensajería `@golevelup/nestjs-rabbitmq` · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `Create-issuedPNRS` / `Update-issuedPNRS` | Registra/actualiza el PNR emitido |
| `Update-fullfilment-failed` | Registra el fallo de fulfillment |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (emisión/fulfillment)
    participant L as report-issuedpnrs-listener-ms
    participant API as report-issuedpnrs-ms

    BUS->>L: PNR emitido / fulfillment fallido
    L->>API: create/update issuedPNRS
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Listener (consumer) que llena la reportería de emisión; par con `report-issuedpnrs-ms`.
