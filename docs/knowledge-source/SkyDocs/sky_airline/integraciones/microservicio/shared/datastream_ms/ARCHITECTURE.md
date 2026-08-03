# datastream_ms
> Versión: 1.0.0 (firehose-sky, Express hexagonal) | Última actualización: 14-07-2026

Microservicio **firehose de eventos** de Sky (`firehose-sky`). Se **suscribe al SKY Events Bus (RabbitMQ)**, persiste los mensajes/eventos recibidos en MongoDB y los **retransmite hacia el DataStream** (destino analítico / data lake). Además expone un par de endpoints de **fulfillment** (chequeo de vouchers y documento tributario del payor). Es la pieza que canaliza el flujo de eventos del negocio hacia analítica, complementando a `servicios-bigquery-client-info-ms`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío (RabbitMQ)**: **SKY Events Bus** — consume de la cola `MQ_QUEUE_NAME_DATA_STREAM` (prefetch configurable) los eventos publicados por el resto de microservicios.
- **Yo empujo a**: servicio **DataStream** (`Infrastructure/Services/DataStream`) — destino analítico/data lake.
- **Yo llamo (HTTP)**: `auth-cloud` (`AUTH_CLOUD_URL_*`) para autenticación de los endpoints REST.
- **Base de datos**: MongoDB (`MONGO_URL`) — colecciones `message`, `event`.

---

---

## Stack

- Runtime: **Node.js + Express 4**, arquitectura **hexagonal** (`Source/{User Interface, Infrastructure, Application Core, Config}`)
- Mensajería: **amqplib** — consumer de `SKY Events Bus` (`MQ/Client/SKY Events Bus`)
- Base de datos: **MongoDB** (Mongoose 5) — `message.model.js`, `event.model.js`
- HTTP: Axios; auth-cloud middleware

---

## RabbitMQ

### Consume
| Cola | Config key | Handler |
|------|-----------|---------|
| `MQ_QUEUE_NAME_DATA_STREAM` | `MQ_QUEUE_NAME_DATA_STREAM` (+ `MQ_QUEUE_PREFETCH_DATA_STREAM`) | Consumer del events bus → persiste `message`/`event` en Mongo y reenvía al DataStream |

Conexión: `MQ_CONNECTIONSTRING`. Es un consumidor "sumidero" del bus de eventos (firehose): recibe todo lo que se publica en esa cola.

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/` | Health / home |
| `POST` | `/fulfillment/vouchers/check` | Chequeo de vouchers de fulfillment |
| `GET` | `/fulfillment/payor/tributary` | Documento tributario del payor |
| ~~`POST`~~ | ~~`/payment/approved/consumer`~~ | (comentado — deshabilitado en el route.map) |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `message` | Mensajes crudos recibidos del events bus |
| `event` | Eventos normalizados del negocio |

---

## Variables de entorno (relevantes)

```
MONGO_URL
MQ_CONNECTIONSTRING
MQ_QUEUE_NAME_DATA_STREAM
MQ_QUEUE_PREFETCH_DATA_STREAM
AUTH_CLOUD_URL_PROD / _DEV / _STAGE
```

---

## Flujo principal (firehose)

```mermaid
sequenceDiagram
    participant BUS as SKY Events Bus (RabbitMQ)
    participant DS as datastream_ms
    participant DB as MongoDB
    participant SINK as DataStream (data lake)

    BUS-->>DS: Evento (cola MQ_QUEUE_NAME_DATA_STREAM)
    DS->>DB: Persiste message/event
    DS->>SINK: Reenvía al DataStream (analítica)
```

---

## Notas especiales

- **Firehose, no request/response**: el corazón es el consumer del events bus, no los endpoints REST (que son fulfillment residual). Documentar como `subscriber`.
- **Nombre del paquete** `firehose-sky` describe mejor su función que `datastream_ms`.
- Endpoint `/payment/approved/consumer` está **comentado** en el route.map → dead code / feature deshabilitada; verificar.
- **Excepción arquitectónica**: Express hexagonal (no NestJS).
- Complementa a `servicios-bigquery-client-info-ms` (BigQuery) en el pipeline analítico.
