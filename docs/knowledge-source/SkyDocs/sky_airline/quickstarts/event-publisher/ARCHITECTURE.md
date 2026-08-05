# event-publisher
> Versión: (quickstart/ms) | Última actualización: 07-07-2026

Microservicio genérico **publicador de eventos** (quickstart/plantilla de mensajería).
Expone un endpoint para publicar un evento a RabbitMQ y configurar exchanges. Es una base
reutilizable para el patrón publisher del ecosistema.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: `quickstarts` (plantilla/base de mensajería)
- **Publico** (RabbitMQ): eventos genéricos (`amqp-client`)

---

## Stack
- Node.js + NestJS · RabbitMQ (publisher) · Puerto 3000

---

## Use Cases / HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/publish` | Publica un evento |
| (exchange) | `/...` | Configura exchange |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **Quickstart/base** del patrón publisher (configure-exchange + publish). Par con `event-subscriber`. Muchos `*-publisher-ms` del ecosistema siguen este patrón.
