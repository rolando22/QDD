# ms-service-management
> Versión: 1.0.0 (service-management-ms, Express + TS) | Última actualización: 14-07-2026

Microservicio de **gestión de casos de servicio del dominio de medios de pago (MDP)** de Sky. Escucha el **event bus (RabbitMQ)** los eventos de **fallo** de operaciones financieras — pagos, reembolsos, giftcards y SkyCash — y los transforma en **mensajes/casos** persistidos en MongoDB. Esos casos son luego despachados a Salesforce por `service-management-cron-job`. También expone reportes (weekly report de wallet).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío (RabbitMQ event bus)**: eventos de fallo de `failed-payments`, `failed-refunds`, `failed-giftcards`, `failed-skycash` publicados por los servicios de pago.
- **Downstream**: los casos que persisto son leídos por **`service-management-cron-job`** que los envía a Salesforce.
- **Yo llamo (HTTP)**: `auth-cloud` (`AUTH_API_URL`).
- **Base de datos**: MongoDB — colecciones `event`, `message`.

---

---

## Stack

- Runtime: **Node.js + Express 4 + TypeScript** (`application/{usecases,services}`, `controllers`, `routes`, `models`, `loaders`)
- Mensajería: **amqp-ts** (`application/services/event-bus`, `mq`) — consumo del event bus
- Base de datos: **MongoDB** (Mongoose 6)

---

## Casos de uso (application/usecases)

| Use case | Trigger | Descripción |
|----------|---------|-------------|
| `failed-payments` | Evento RabbitMQ | Caso por pago fallido |
| `failed-refunds` | Evento RabbitMQ | Caso por reembolso fallido |
| `failed-giftcards` | Evento RabbitMQ | Caso por giftcard fallida |
| `failed-skycash` | Evento RabbitMQ | Caso por SkyCash fallido |
| `event` / `message` | interno | Normalización y persistencia del caso |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/wallet/get-weekly-report` | Reporte semanal de wallet |

---

## RabbitMQ

- **Consume** del **event bus** (`application/services/event-bus`, amqp-ts): eventos de fallo financiero → generan `message`/`event` en Mongo.
- Exchanges/routing keys por config (`event-bus/index.ts` + `configuration-qa-k8s`).

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `event` | Eventos de fallo recibidos |
| `message` | Casos/mensajes normalizados (insumo de Salesforce) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PAY as Servicios de pago
    participant BUS as RabbitMQ event bus
    participant SM as ms-service-management
    participant DB as MongoDB
    participant CRON as service-management-cron-job

    PAY-->>BUS: failed-payment / refund / giftcard / skycash
    BUS-->>SM: Evento de fallo
    SM->>DB: Persiste event + message (caso)
    CRON->>DB: Lee casos pendientes
    CRON->>CRON: Envía a Salesforce
```

---

## Notas especiales

- **Corrige el doc previo**: es específicamente el **captador de fallos financieros del MDP** que alimenta la cola de casos hacia Salesforce, no una "capa de datos genérica de tickets".
- **Par productor** de `service-management-cron-job` (consumidor/despachador). Documentar juntos.
- **Excepción arquitectónica**: Express + TS (no NestJS), event bus con amqp-ts.
