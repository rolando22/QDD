# communication-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **comunicaciones** (experiencia). Envía comunicaciones a través de Marketing Cloud (`marketing-cloud-il`) y alimenta el datamart de clientes. Es el BL que `register-communication-bl` usa para materializar el envío.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `register-communication-bl` (HTTP `v1/send`)
- **Llamo a**: `marketing-cloud-il`, client datamart

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `send-marketing-cloud-il` | Envía vía Marketing Cloud |
| `client-datamart-dl` | Alimenta el datamart |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/send` | Enviar comunicación |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- BL de envío de comunicaciones; par con `register-communication-bl` (registro) y `marketing-cloud-il` (integración). Ver [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md).
