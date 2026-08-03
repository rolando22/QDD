# refund-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **devolución de tasas/fees** (refund fees voluntary) y devoluciones
por no-show. Procesa la creación de devoluciones de tasas de embarque/fees (con sus
casos de éxito, fallo y contingencia), reaccionando también a eventos de pasajeros
no-show. Es el BL de devoluciones de tasas/fees.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de devolución de tasas (HTTP `v1/refund-fees-voluntary`)
- **Upstream mío** (RabbitMQ): `refund-paxNoShowed`, `refund-paxNoShowed-fix`
- **Llamo a**: `refund-id-generator`, `booking-bl`, `ops-crud-station`, `corpo` (corporate)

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
| `create-refund-fees` / `success-refund-fees` / `failed-refund-fees` | Devolución de tasas (crea/éxito/fallo) |
| `fix-outdated` | Corrige devoluciones desactualizadas |
| `retract-validate` | Retracta/valida |
| `send-confirmation-contingency` / `send-confirmation-of-refund-notification` | Notificaciones |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/refund-fees-voluntary` | Devolución voluntaria de tasas/fees |

---

## RabbitMQ (Consume)

| Exchange | Handler |
|----------|---------|
| `refund-paxNoShowed` / `refund-paxNoShowed-fix` | `refund-request.message` — devolución por no-show |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Flujo de devolución de tasas
    participant RB as refund-bl
    participant RG as refund-id-generator

    FE->>RB: POST /v1/refund-fees-voluntary
    RB->>RG: genera refund-id
    RB->>RB: create-refund-fees (+ éxito/fallo/contingencia)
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

- Especializado en **devolución de tasas de embarque/fees** (distinto del refund del ticket completo). Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
