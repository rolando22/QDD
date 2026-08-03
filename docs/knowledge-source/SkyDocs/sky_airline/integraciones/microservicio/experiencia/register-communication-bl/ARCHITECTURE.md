# register-communication-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **comunicaciones y journeys** (experiencia/marketing). Registra y
envía comunicaciones al cliente (notificaciones, emails) y activa "journeys"
(recorridos de comunicación automatizados, tipo customer journey). Reacciona a
eventos de creación de comunicación/journey y los ejecuta. Es el motor de
comunicaciones de la experiencia del cliente.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `accounts-ms`, `sky-login-bff` y flujos que notifican al cliente (HTTP `v1/notify`, `v1/journeyActivator`)
- **Upstream mío** (RabbitMQ): `communication-register-exch` (`communication-register.created`, `journey-register.created`)
- **Llamo a**: `communication-bl` (envío)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `registerCommunications`, `registerJourneys`, `journeyMantainer`
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher + consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (8 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `notify-communication` / `send-communication` | Envía una comunicación |
| `notify-journey-activator` / `send-journey-communication` | Activa/ejecuta un journey |
| `publisher` / `subscriber` / `subscriber-journey` | Mensajería (publica/consume registros) |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/notify` | Envía una comunicación |
| `POST` | `/v1/journeyActivator` | Activa un journey |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `communication-register-exch` | `communication-register.created` | `subscriber` |
| `communication-register-exch` | `journey-register.created` | `subscriber-journey` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `registerCommunications` | Comunicaciones registradas |
| `registerJourneys` / `journeyMantainer` | Journeys y su mantenedor |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ACC as accounts-ms / sky-login-bff
    participant RC as register-communication-bl
    participant BUS as RabbitMQ
    participant CB as communication-bl

    ACC->>RC: POST /v1/notify (comunicación)
    RC->>BUS: publica communication-register.created
    BUS->>RC: subscriber → send-communication
    RC->>CB: envía la comunicación
    Note over RC: journeys → notify-journey-activator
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

- Motor de **comunicaciones/journeys** de la experiencia del cliente (marketing automation). Consumido por el alta de cuenta ([flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md)) y otros flujos que notifican.
