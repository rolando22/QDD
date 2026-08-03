# queue-no-show-cron-job
> Versión: 2.5.1 (NestJS, Node 18) | Última actualización: 14-07-2026

Job programado que procesa las reservas **no-show** (pasajeros que no se presentaron al vuelo) para gestionar sus **reembolsos** (devolución de tasas/impuestos según reglas). Cada 3 horas busca las reservas no-show pendientes, valida cuáles aplican, actualiza el estado del ticket en Sabre (VCR) y registra el reembolso a través de las BL de tickets/refund. También puede procesarse por RabbitMQ (interactor de cola) además del cron.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: **cron interno** `@Cron(EVERY_3_HOURS)` (`RefundNoShowJob`) y, alternativamente, por **RabbitMQ** (`RefundNoShowQueueInteractor`).
- **Yo llamo (HTTP)**: `ticket-management-bl`, `register-refund-bl`, `reservation-order`.
- **Yo llamo (SOAP)**: **Sabre** — `reservations-refund`, `change-vcr-status` (cambio de estado del cupón/VCR).
- **Base de datos**: MongoDB — colecciones `no-show-reservation`, `not-apply-reservation`, `configuration`.

---

---

## Stack

- Runtime: **Node.js 18 + NestJS 9** (Clean Architecture, `src/microservice/{application-core, infraestructure, user-interface}`)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- Mensajería: `@golevelup/nestjs-rabbitmq` + amqplib
- Base de datos: **MongoDB** (Mongoose 8)
- Integraciones: **Sabre SOAP** + BL HTTP clients

---

## Cron Jobs

| Job | Schedule | Descripción |
|-----|----------|-------------|
| `RefundNoShowJob` | `EVERY_3_HOURS` | Ejecuta `RefundNoShowCronInteractor`: procesa reservas no-show y gestiona reembolsos |

---

## Casos de uso (interactors / services)

| Componente | Trigger | Descripción |
|-----------|---------|-------------|
| `RefundNoShowCronInteractor` | Cron 3h | Barrido de no-shows + reembolso |
| `RefundNoShowQueueInteractor` | RabbitMQ | Mismo proceso disparado por evento de cola |
| `ticket.service` | interno | Gestión del ticket/VCR |
| `groups.service` | interno | Manejo de reservas grupales |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `no-show-reservation` | Reservas marcadas no-show a procesar |
| `not-apply-reservation` | Reservas que no aplican a reembolso (excluidas) |
| `configuration` | Parámetros/reglas del job |

---

## Dependencias externas

| Servicio | Protocolo | Uso |
|----------|-----------|-----|
| Sabre `change-vcr-status` | SOAP | Cambiar estado del cupón (VCR) del ticket |
| Sabre `reservations-refund` | SOAP | Reembolso en el PSS |
| `ticket-management-bl` | HTTP | Gestión del ticket |
| `register-refund-bl` | HTTP | Registrar el reembolso |
| `reservation-order` | HTTP | Datos de la orden/reserva |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CR as Cron (cada 3h)
    participant JOB as queue-no-show-cron-job
    participant DB as MongoDB
    participant SAB as Sabre (SOAP)
    participant RF as register-refund-bl

    CR->>JOB: EVERY_3_HOURS
    JOB->>DB: Lee no-show-reservation pendientes
    JOB->>JOB: Filtra las que no aplican (not-apply-reservation)
    JOB->>SAB: change-vcr-status + reservations-refund
    JOB->>RF: Registra el reembolso
    JOB->>DB: Marca procesadas
```

---

## Notas especiales

- **Doble disparador**: además del cron cada 3h, hay un interactor de **cola RabbitMQ** para procesar no-shows on-demand.
- **Integración Sabre SOAP** es la parte crítica (cambio de estado de VCR + refund en el PSS).
- Dominio de afectaciones/reembolsos; se apoya en `register-refund-bl` y `ticket-management-bl`.
