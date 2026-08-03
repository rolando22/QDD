# sky-automatic-transfer-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de transferencias automáticas**. Consume los eventos
publicados de transferencia y dispara su ejecución (CARDDA) en
`sky-automatic-transfer-ms`. Es el "lado consumer" del par de mensajería de
transferencias.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): eventos publicados por `sky-automatic-transfer-publisher-ms` (exchange/routing por config)
- **Llamo a**: `sky-automatic-transfer-ms` (`automatic-transfer-ms.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer) — sin controllers HTTP
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `automatic-transfer-subscriber` | Router del evento consumido |
| `cardda-transfer` | Dispara la ejecución de la transferencia (CARDDA) |

---

## RabbitMQ (Consume)

| Exchange / routing | Handler |
|--------------------|---------|
| (config-driven — `rabbit-mq.subscriber`) | `automatic-transfer-subscriber` → `cardda-transfer` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ
    participant SUB as sky-automatic-transfer-subscriber-ms
    participant AT as sky-automatic-transfer-ms

    BUS->>SUB: evento de transferencia
    SUB->>AT: ejecuta la transferencia (CARDDA)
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

- Suscriptor puro (sin HTTP); cierra el par con `sky-automatic-transfer-publisher-ms`. La ejecución real la hace `sky-automatic-transfer-ms`.
