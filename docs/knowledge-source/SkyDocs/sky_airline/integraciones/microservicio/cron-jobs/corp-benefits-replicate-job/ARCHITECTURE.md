# corp-benefits-replicate-job
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Job de replicación de beneficios corporativos.** Cron que replica los beneficios y sus asignaciones desde `corp-benefits-bl` hacia `incentives-engine` (publica `replicate-corp-benefits`). Mantiene sincronizado el catálogo de incentivos con los beneficios corporativos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Publico**: `replicate-corp-benefits` (benefit/assignation)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `corp-benefits-replicate` / `corp-update-benefits` | Replica beneficios |
| `create-benefit-assignation` / `update-benefit-assignation` | Asignaciones |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Replica beneficios corporativos → `incentives-engine` (consumido por `incentives-engine-subscriber`).
