# arquitecturabase-nestjs-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Plantilla base de microservicio NestJS** (`ms-arquitecturabase-nestjs`). Es el scaffold del que parten casi todos los MS del ecosistema: Clean Architecture (`user-interface`/`application-core`/`infraestructure`), un CRUD de 'user' de ejemplo, subscriber de RabbitMQ (`test-ex`) y cliente jsonplaceholder. Explica el patrón scaffold visto en varios repos a medio migrar.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: quickstarts (plantilla)
- **Origen** de: la mayoría de los MS NestJS (heredan esta estructura)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-user` / `get-user` / `user-created` | CRUD de ejemplo (a reemplazar) |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **PLANTILLA BASE**: los repos con CRUD 'user' + jsonplaceholder + exchange `test-ex` sin migrar (ej: `translate-bl`, `shopping-giftcard`, `contact-ms`, `csp-reports`, `butter-cache-bl`) son forks de esta plantilla que aún no reemplazaron el scaffold.
