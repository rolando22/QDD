# ops-extractor-job
> Versión: (job) | Última actualización: 07-07-2026

**Job de extracción operacional (OPS).** Cron que ejecuta tareas operativas de
extracción/mantenimiento: dispara el job PDC, limpia logs de usuario, y coordina jobs de
tinta/impresión (ink) y usuarios. Es un orquestador de tareas operativas programadas.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) + endpoints de disparo/limpieza (HTTP `v1/logsuser/delete`, pdcJob)
- **Llamo a**: `pdc-job`, `logUser`, `ink-job`, `users`

---

## Stack
- Node.js + NestJS + cron · Puerto 3000

---

## HTTP API / Jobs
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/logsuser/delete` | Limpia logs de usuario |
| (pdcJob) | `/...` | Dispara el job PDC |

---

## Dependencias (clients)
`pdc-job.client`, `logUser.client`, `ink-job.client`, `users.client`.

---

## Flujo principal
```
1. Scheduler → dispara jobs (PDC / ink / limpieza de logs)
2. Coordina las tareas operativas
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Orquestador de **tareas operativas** programadas; se relaciona con `pdc-extractor-ms` (movimientos de vuelo).
