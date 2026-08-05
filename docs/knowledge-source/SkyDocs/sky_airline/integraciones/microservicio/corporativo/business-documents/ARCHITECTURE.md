# business-documents
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **documentos de compra del canal B2B**. Crea, actualiza, guarda y consulta los documentos de compra (facturas/comprobantes) de las empresas. Es la gestión documental del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `purchase-document`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-document` / `update-document` / `save-purchase-document` | Gestión de documentos |
| `get-documents` | Consulta |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Documentos de compra **B2B**; par con `business-documents-subscriber`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
