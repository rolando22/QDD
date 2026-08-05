# skyapp-topic-messaging-hub
> Versión: (ms) | Última actualización: 07-07-2026

**Hub de push notifications de la app móvil** (SkyApp). Centraliza el envío de
notificaciones push (individuales, por PNR y por topic) vía Firebase, y reacciona a
eventos del negocio —apertura de check-in, boarding pass actualizado— para notificar
al pasajero en el momento oportuno. Es el puente entre los eventos del ecosistema y
las push de la app.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: servicios que quieren notificar a la app (HTTP `v1`/`v2/push-notification*`)
- **Upstream mío** (RabbitMQ): `check-in` (apertura de check-in), `boarding-pass-request` (boarding pass actualizado)
- **Llamo a**: Firebase Cloud Messaging (`firebase.client` / `firebase.sdk`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `PushNotifications`, `errorMessages`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Push: Firebase Cloud Messaging
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-notification-v2` | `POST v2/push-notification` | Envía push (individual) |
| `topic-notification` | (por topic) | Envía push por topic (broadcast) |
| `get-push-notification` | `GET v2/push-notification/:id` | Consulta una push enviada |
| `check-in-open-inter` | RabbitMQ `check-in` | Notifica apertura de check-in |
| `boarding-pass-updated` | RabbitMQ `boarding-pass-request` | Notifica boarding pass actualizado |
| `validate` | interno | Validación |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v2/push-notification` | Enviar push individual |
| `POST` | `/v2/push-notifications/pnr` | Push por PNR |
| `GET`  | `/v2/push-notification/:id` | Consultar push |
| (v1) | `/v1/*` | Versión anterior |

---

## RabbitMQ (Consume)

| Queue | Exchange | Handler |
|-------|----------|---------|
| `APP-check-in-open-inter` | `check-in` | `checkin-subscriber` → `check-in-open-inter` |
| `APP-boarding-pass-updated` | `boarding-pass-request` | `boarding-pass.subscriber` → `boarding-pass-updated` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `PushNotifications` | Historial de push enviadas |
| `errorMessages` | Errores de envío |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CKI as Check-in / boarding
    participant BUS as RabbitMQ
    participant HUB as skyapp-topic-messaging-hub
    participant FCM as Firebase (FCM)
    participant APP as SkyApp (móvil)

    CKI->>BUS: check-in (open) / boarding-pass-request
    BUS->>HUB: consume evento
    HUB->>FCM: envía push (topic/PNR/individual)
    FCM-->>APP: notificación al pasajero
    HUB->>HUB: registra en PushNotifications
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/skyapp-topic-messaging-hub.yml`

---

## Notas especiales

- Backend de las **push de la app** (`sky-app`); parte del flujo de check-in/boarding (consume `check-in` y `boarding-pass-request`).
- Envío por **topic** permite broadcasts (ej: a todos los pasajeros de un vuelo).
