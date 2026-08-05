# auth-cron-job
> Versión: 1.0.0 (NestJS 7) | Última actualización: 14-07-2026

Job programado de **mantenimiento de sesiones de autenticación** de Sky. Cada 2 horas **elimina las sesiones de usuario expiradas/obsoletas** del Auth Cloud, evitando que la base de sesiones crezca sin control y forzando la revalidación. Es housekeeping del dominio auth.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: cron interno `@Cron("0 0-23/2 * * *")` / `EVERY_2_HOURS` (`authApiSession.controller`).
- **Actúa sobre**: las sesiones de usuario (Auth Cloud) — colección de sesiones en MongoDB.
- **Base de datos**: MongoDB (Mongoose 6).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- Base de datos: **MongoDB** (Mongoose 6)

---

## Cron Jobs / interactors

| Controller / Interactor | Schedule | Descripción |
|-------------------------|----------|-------------|
| `authApiSession` / `removeUserSessions` | `0 0-23/2 * * *` (cada 2h) | Elimina sesiones de usuario expiradas |

---

## Flujo principal

```
1. Cron cada 2h → authApiSession
2. removeUserSessions busca sesiones expiradas/obsoletas
3. Las elimina de MongoDB
```

---

## Notas especiales

- **Housekeeping puntual**: hoy su única función real es limpiar sesiones (no "sincronización de usuarios"). Precisa el doc previo.
- **No confundir** con `auth-logsreport-jobDep` (reportes de logs, deprecado).
- **NestJS 7 / Mongoose 6**: stack antiguo.
