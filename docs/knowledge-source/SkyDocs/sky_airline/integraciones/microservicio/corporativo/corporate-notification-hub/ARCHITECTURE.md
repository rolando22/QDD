# corporate-notification-hub
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **hub de notificaciones corporativas**. Consume los eventos publicados (`corporate-published/email`) y envía los emails/notificaciones a las empresas cliente. Es el consumer central de notificación del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `corporate-published` / `email`
- **Envío**: emails corporativos

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `amqp-event` | Router del evento |
| `send-email` | Envía el email corporativo |

---

## HTTP API
_Suscriptor puro (sin HTTP relevante)._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Hub de notificación B2B; consume `corporate-published`. Complementa a `corporate-notification-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
