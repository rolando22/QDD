# sky-automatic-transfer-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de eventos de transferencia automática**. Expone un
endpoint HTTP que publica en RabbitMQ los eventos de transferencia automática, para
desacoplar a quien la solicita de quien la procesa. Es el "lado publisher" del par
de mensajería de transferencias.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: servicios que solicitan una transferencia (HTTP `/publish/automatic-transfer`)
- **Publico** (RabbitMQ): evento de transferencia automática (vía `rabbit.emiter`)
- **Downstream**: `sky-automatic-transfer-subscriber-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher `rabbit.emiter`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Trigger | Descripción |
|---------|-------------|
| `POST /publish/automatic-transfer` | Publica el evento de transferencia automática |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/publish/automatic-transfer` | Publicar evento |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant SVC as Solicitante
    participant PUB as sky-automatic-transfer-publisher-ms
    participant BUS as RabbitMQ
    participant SUB as sky-automatic-transfer-subscriber-ms

    SVC->>PUB: POST /publish/automatic-transfer
    PUB->>BUS: publica evento
    BUS->>SUB: procesa la transferencia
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

- Patrón publisher/subscriber; par con `sky-automatic-transfer-subscriber-ms` y `sky-automatic-transfer-ms` (ejecutor).
