# notification-services-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **notificaciones multicanal** (dominio servicios). Envía comunicaciones
por email y **WhatsApp** (voicebot), reaccionando a eventos de notificación. Es el
notificador del área servicios que suma el canal WhatsApp al email.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de servicios (HTTP `v1/voicebot/whatsapp`)
- **Upstream mío** (RabbitMQ): `notification-services` / `wsp`
- **Llamo a**: `notification-ms`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `send-whatsapp` / `voicebot-wsp` | Envía WhatsApp (voicebot) |
| `send-email` / `send-email-base` | Envía email |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/voicebot/whatsapp` | Enviar WhatsApp |

---

## RabbitMQ (Consume)
| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `notification-services` | `wsp` | `whatsapp.message` |

---

## Flujo principal
```
1. Servicio → POST /v1/voicebot/whatsapp (o evento notification-services/wsp)
2. send-whatsapp / send-email → notification-ms
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Suma el canal **WhatsApp** (voicebot) al email. Consumido por `register-refund-bl` (publica `notification-services`).
