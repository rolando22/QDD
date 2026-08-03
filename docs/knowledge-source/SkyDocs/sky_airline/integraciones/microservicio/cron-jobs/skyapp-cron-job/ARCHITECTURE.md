# skyapp-cron-job
> Versión: 1.0.0 (NestJS, Node) | Última actualización: 14-07-2026

Motor de **notificaciones push programadas** de la app móvil de Sky (`sky-app`). Extrae diariamente las **salidas de vuelo (departures)** y, en base a ellas y a reglas definidas, envía **push notifications** a los dispositivos vía **Firebase Cloud Messaging (FCM)**: recordatorios programados, notificaciones definidas (SBD) y de **menú a bordo**. Es el componente que orquesta la mensajería push del ecosistema móvil.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: varios `@Cron` internos (diario a cada 5 min, según tipo de notificación).
- **Yo llamo (HTTP)**:
  - `get-departures.client` — extrae salidas de vuelo
  - `is-international.client` — determina si el vuelo es internacional (segmenta notificación)
  - `fcm.client` — **Firebase Cloud Messaging** (envío del push)
- **Base de datos**: MongoDB — colecciones `departure`, `push-notification`.
- **Envío**: `firebase-admin` (FCM) a los devices de `sky-app`.

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- Push: **firebase-admin** (FCM)
- Base de datos: **MongoDB** (Mongoose 6)

---

## Cron Jobs

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `get-departures` | `5 0 * * *` (diario 00:05) | Extrae las salidas de vuelo del día |
| `scheduled-notifications` | `*/5 * * * *` (cada 5 min) | Envía notificaciones programadas |
| `sbd-notifications` | `*/15 * * * *` (cada 15 min) | Notificaciones definidas (SBD) |
| `menu-notifications` | `*/20 * * * *` (cada 20 min) | Notificaciones de menú a bordo |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `departure` | Salidas de vuelo extraídas |
| `push-notification` | Notificaciones a enviar / historial |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CR as Cron
    participant JOB as skyapp-cron-job
    participant DEP as get-departures (HTTP)
    participant DB as MongoDB
    participant FCM as Firebase (FCM)
    participant APP as sky-app (devices)

    CR->>JOB: 00:05 get-departures
    JOB->>DEP: Extrae salidas del día
    JOB->>DB: Guarda departures
    CR->>JOB: cada 5/15/20 min
    JOB->>DB: Selecciona push a enviar
    JOB->>FCM: Envía notificación (fcm.client)
    FCM-->>APP: Push notification
```

---

## Notas especiales

- **Es un motor de push, no "tareas varias"**: 4 crons con propósitos distintos, todos centrados en notificaciones a `sky-app` vía FCM.
- **Firebase Admin**: requiere credenciales de servicio Firebase (secret).
- **NestJS 7** (antiguo) — candidato a actualización.
