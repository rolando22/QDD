# auth-logsreport-job
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Job de reporte de logs de auth.** Cron que genera reportes de logs de autenticación (job orders, bulk creation) para auditoría/seguridad. Automatiza la reportería de accesos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `LogsReport` / `JobOrder` / `UpdateJobOrder` / `trigger-bulk-creation` | Reporte de logs de auth |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Reportería de **logs de autenticación** (auditoría/seguridad).
