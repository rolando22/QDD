# servicios-refund-order-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **órdenes de devolución** (lado servicios). Reacciona a eventos
de devolución para procesar la orden de refund y manejar los casos fallidos (refund
fallido, refund de ticket fallido). Es un suscriptor que orquesta el resultado de la
devolución dentro del dominio servicios.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): eventos de orden de devolución (`refund-order.message`, exchange/routing por config)
- **Relacionado**: `register-refund-bl`, `payout-refund-bl` (ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md))

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `refund-order` | Procesa la orden de devolución |
| `failed-refund-order` | Maneja devolución fallida |
| `failed-ticket-refund-order` | Maneja refund de ticket fallido |

---

## RabbitMQ (Consume)

`refund-order.message` — consume los eventos de orden de devolución (exchange/routing configurables) y procesa/reintenta.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (refund-order)
    participant RO as servicios-refund-order-bl

    BUS->>RO: refund-order (evento)
    alt éxito
        RO->>RO: refund-order (procesa)
    else fallo
        RO->>RO: failed-refund-order / failed-ticket-refund-order
    end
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

- Suscriptor del **resultado de devolución** en el dominio servicios; maneja explícitamente los caminos de fallo. Complementa a `register-refund-bl`/`refund-backoffice-bl`.
