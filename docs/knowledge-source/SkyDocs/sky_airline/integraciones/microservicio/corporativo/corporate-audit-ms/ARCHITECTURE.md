# corporate-audit-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **auditoría corporativa (datos)**. Persiste los eventos de auditoría del canal B2B (resultado de MS, acciones) y los expone. Es la capa de datos de auditoría del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `corporate-subscriber-audit-bl`, MS corporativos (HTTP `v1/audit/ms/result`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/audit/ms/result` | Registrar resultado de MS |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Capa **MS** (datos) de auditoría B2B; par con `corporate-subscriber-audit-bl`. Análogo a `public-market-audits`.
