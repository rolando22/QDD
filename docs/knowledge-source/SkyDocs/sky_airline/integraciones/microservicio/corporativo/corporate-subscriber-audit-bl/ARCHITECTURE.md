# corporate-subscriber-audit-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio **suscriptora de auditoría corporativa**. Consume los eventos publicados del canal B2B y registra la auditoría (quién hizo qué). Es la bitácora de auditoría del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de `corporate-publisher-ms`
- **Registra**: auditoría (`send-audit`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `amqp-event` / `send-audit` | Consume y registra auditoría |

---

## HTTP API
_Suscriptor puro (sin HTTP)._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Auditoría del canal **B2B** (consume `corporate-published`). Análogo a `public-market-audits`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
