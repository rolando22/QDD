# event-subscriber
> Versión: (quickstart/ms) | Última actualización: 07-07-2026

Microservicio genérico **suscriptor de eventos** (quickstart/plantilla de mensajería).
Configura webhooks/queues y consume eventos de RabbitMQ, delegando en un MS genérico. Es la
base reutilizable para el patrón subscriber del ecosistema.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: `quickstarts` (plantilla/base de mensajería)
- **Consumo** (RabbitMQ) + webhooks (HTTP `v1/webhook`)
- **Llamo a**: `generic-ms`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `configure-webhook` / `configure-queue` | Configura webhook/queue |
| `subscriber` | Consume eventos |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `PUT/GET` | `/v1/webhook` | Configura webhook |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **Quickstart/base** del patrón subscriber (configure-queue/webhook + consume). Par con `event-publisher`. Muchos `*-subscriber-ms` siguen este patrón.
