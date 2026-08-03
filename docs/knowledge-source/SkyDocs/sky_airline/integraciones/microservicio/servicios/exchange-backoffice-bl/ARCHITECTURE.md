# exchange-backoffice-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **backoffice de cambios de vuelo**. Reacciona a los fallos de cambio
(`register-exchange/failed`) para gestionarlos: genera/gestiona el ticket del cambio y su
resolución. Es el manejo de excepciones del flujo de exchange.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `register-exchange` / `failed`
- **Llamo a**: `ticket-managment`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## RabbitMQ (Consume)
| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `register-exchange` | `failed` | `exchange-ticket.message` |

---

## Flujo principal
```
1. Cambio de vuelo falla → register-exchange/failed
2. genera ticket del cambio para gestión (backoffice)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Manejo de **fallos de cambio** (backoffice). Par con `exchange-bl` (motor) y `register-exchange-bl`. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).
