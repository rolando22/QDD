# travel-bank-management-publisher-ms
> Versión: 1.3.0 | Última actualización: 07-07-2026

Microservicio **publicador de eventos de Travel Bank**. Expone endpoints HTTP que,
al ser invocados, publican en RabbitMQ los eventos del ciclo de Travel Bank:
retiros (withdrawals) y notificaciones. Es el "lado publisher" que desacopla a los
servicios que generan eventos de Travel Bank de sus consumidores.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `travel-bank-account-management-ms` (vía `MANAGEMENT_TRAVELBANK_PUBLISHER_MS_URL`) — HTTP `/publish/*`
- **Publico** (RabbitMQ): eventos de retiro de Travel Bank y notificaciones
- **Downstream**: `travel-bank-management-subscriber-ms` y consumidores de esos eventos

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher — `rabbit.emiter`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `publish-create-withdrawal-travelbank` | `POST /publish/withdrawal-travelbank` | Publica el evento de retiro de Travel Bank |
| `withdrawal-notification` | `POST /publish/notification` | Publica la notificación de retiro |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/publish/withdrawal-travelbank` | Publica evento de retiro |
| `POST` | `/publish/notification` | Publica notificación |

---

## RabbitMQ

Publica (vía `rabbit.emiter`) los eventos de retiro/notificación de Travel Bank a los exchanges configurados (`EXCHANGE_WITHDRAWAL`, routing keys de retiro/notificación — ver `travel-bank-account-management-ms`).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant TB as travel-bank-account-management-ms
    participant PUB as travel-bank-management-publisher-ms
    participant BUS as RabbitMQ
    participant SUB as Consumidores (subscriber, payout, email)

    TB->>PUB: POST /publish/withdrawal-travelbank
    PUB->>BUS: publica evento de retiro
    BUS->>SUB: entrega a consumidores
    TB->>PUB: POST /publish/notification
    PUB->>BUS: publica notificación
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/travel-bank-management-publisher-ms.yml`

---

## Notas especiales

- Patrón **publisher/subscriber**: par con `travel-bank-management-subscriber-ms`. Centralizar la publicación en un MS dedicado simplifica el `travel-bank-account-management-ms` (que solo hace HTTP a este publisher).
