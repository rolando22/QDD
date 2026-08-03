# payout-managment-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de eventos de payout**. Publica los eventos del proceso de
payout/devolución (notificaciones y eventos genéricos) hacia RabbitMQ, desacoplando a
`payout-refund-bl`/`-ms` de sus consumidores. Es el "lado publisher" de la mensajería
de payout.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `payout-refund-bl`, `sky-bank-payroll-generation-bl` (HTTP `/notify`, `/notification`)
- **Publico** (RabbitMQ): eventos de payout (vía `rabbit.emiter`)
- **Downstream**: `payout-managment-subscriber-ms`

---

## Stack

- Runtime: Node.js + NestJS · Mensajería `@golevelup/nestjs-rabbitmq` (publisher) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `publishEvent` | Publica un evento de payout |
| `notification` | Publica una notificación |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/notify` | Publicar evento |
| `POST` | `/notification` | Publicar notificación |

---

## Flujo principal

```
1. payout-refund-bl → POST /notify
2. publica evento a RabbitMQ
3. payout-managment-subscriber-ms consume
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Publisher del payout; par con `payout-managment-subscriber-ms`. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
