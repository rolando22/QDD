# payout-managment-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de eventos de payout**. Consume los eventos del proceso de
payout/transferencia (creación de caso de devolución, transferencia aprobada/declinada,
éxito) y dispara las acciones: solicita la transferencia bancaria, procesa la respuesta
de CARDDA y avanza la devolución. Es el "lado consumer" de la mensajería de payout.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `create.refund.case`, `transfer.approved`, `transfer.declined`, `success`
- **Llamo a**: `payout-refund-bl`

---

## Stack

- Runtime: Node.js + NestJS · Mensajería `@golevelup/nestjs-rabbitmq` (consumer) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `payout-subscriber` | Router del evento de payout |
| `bank-transfer-request` | Solicita la transferencia bancaria |
| `process-cardda-response` | Procesa la respuesta de CARDDA |
| `payout-refund` | Avanza la devolución |

---

## RabbitMQ (Consume)

| Routing Keys | Handler |
|--------------|---------|
| `create.refund.case`, `transfer.approved`, `transfer.declined`, `success` | `rabbit-mq.subscriber` → `payout-subscriber` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (payout events)
    participant SUB as payout-managment-subscriber-ms
    participant PR as payout-refund-bl

    BUS->>SUB: create.refund.case / transfer.approved
    SUB->>SUB: bank-transfer-request / process-cardda-response
    SUB->>PR: avanza la devolución
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Suscriptor del payout; par con `payout-managment-publisher-ms`. Procesa la respuesta de **CARDDA** (transferencias). Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
