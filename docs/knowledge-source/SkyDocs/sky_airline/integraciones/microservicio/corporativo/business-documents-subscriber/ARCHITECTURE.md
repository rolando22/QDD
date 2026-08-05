# business-documents-subscriber
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de documentos B2B**. Consume eventos de conciliación/documentos (`reconciliations`) y registra los documentos correspondientes. Es el 'lado consumer' de la gestión documental corporativa.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `reconciliations`
- **Llamo a**: `business-documents`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `reconciliation-document` / `register-document` | Registra el documento por evento |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de documentos B2B; par con `business-documents`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
