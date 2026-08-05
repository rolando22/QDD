# refund-backoffice-bl
> Versión: 2.1.0 | Última actualización: 07-07-2026

Capa de negocio del **backoffice de devoluciones**. Reacciona a eventos de
devoluciones (tickets confirmados, procesos proactivos completados) para
registrarlos y gestionarlos del lado backoffice, coordinando notificaciones por
email y la gestión de tickets. Es la contraparte "backoffice" de
`register-refund-bl` en el flujo de devoluciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (me publican): `order-ticket-confirmed`, `refund-order-proactive`, `refund-proactiveAgency-exch`
- **Llamo a**: `servicios-ticket-management-bl` (gestión de tickets)
- **Publico**: `refund-mail` (notificaciones de devolución por email)
- **Contraparte**: `register-refund-bl` (registro de devoluciones; comparten DB)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `register-refund-qa-bd` (compartida)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer + publisher) — **sin controllers HTTP** (es un suscriptor)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `register` | Registra la devolución del lado backoffice ante ticket confirmado |
| `completed` | Procesa el cierre del proceso proactivo de devolución |

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `refund-backoffice` | `order-ticket-confirmed` | `ticket-confirmed` | `register` |
| `refund-backoffice-proactive-completed` | `refund-order-proactive` | `completed` | `completed` |
| `refund-proactiveAgency-queue` | `refund-proactiveAgency-exch` | `refund-proactiveAgency.backoffice` | proactivo agencia |

**Publica** (config): `refund-mail` (email de devolución).

---

## Base de datos MongoDB

DB QA: `register-refund-qa-bd` (misma que `register-refund-bl`).

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `servicios-ticket-management-bl` | `http://servicios-ticket-management-bl-auto-deploy...:3000` | Gestión de tickets |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant REG as register-refund-bl / order
    participant BUS as RabbitMQ
    participant BO as refund-backoffice-bl
    participant TK as servicios-ticket-management-bl

    REG->>BUS: publish order-ticket-confirmed / refund-order-proactive
    BUS->>BO: consume (ticket-confirmed / completed)
    BO->>BO: register / completed (persiste)
    BO->>TK: gestiona ticket
    BO->>BUS: publish refund-mail (notifica)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/refund-backoffice-bl.yml`

---

## Notas especiales

- Es un **servicio suscriptor** (event-driven): no expone endpoints HTTP; toda su entrada es RabbitMQ.
