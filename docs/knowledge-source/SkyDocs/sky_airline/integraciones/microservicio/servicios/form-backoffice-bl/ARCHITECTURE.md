# form-backoffice-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **formularios de backoffice (reclamos)**. Recibe los formularios de
reclamo enviados por el cliente y notifica/registra el reclamo para su gestión en atención.
Es la puerta de entrada de los reclamos por formulario.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `mmb-claim-form`, formularios web (HTTP `/form/claim/v1/notify`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/form/claim/v1/notify` | Recibe y notifica el reclamo |

---

## Flujo principal
```
1. mmb-claim-form → POST /form/claim/v1/notify
2. notifica/registra el reclamo (→ tickets/atención)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de **reclamos por formulario** (`mmb-claim-form`); alimenta el pipeline de tickets de atención.
