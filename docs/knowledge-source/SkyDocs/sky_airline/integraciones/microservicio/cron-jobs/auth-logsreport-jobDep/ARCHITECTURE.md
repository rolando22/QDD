# auth-logsreport-jobDep
> Versión: 1.0.0 (NestJS) · **DEPRECADO** | Última actualización: 14-07-2026

⚠️ **Repo deprecado** (sufijo `Dep` en el nombre de carpeta). Job tipo microservicio que **generaba en background reportes de logs de Auth Cloud**. Cada 3 horas disparaba la creación masiva (bulk) de un reporte de logs de autenticación, gestionando el estado del "job order" y produciendo el reporte. Documentado para trazabilidad histórica; verificar que su reemplazo esté operativo antes de eliminarlo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Estado**: DEPRECADO — no debería estar activo en producción.
- **Disparaba**: `@Cron(EVERY_3_HOURS)` → `trigger-bulk-creation`.
- **Fuente**: logs de **Auth Cloud**.
- **Base de datos**: MongoDB (job orders + reportes).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule`
- Base de datos: **MongoDB** (Mongoose 5)

---

## Casos de uso (interactors)

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `trigger-bulk-creation` | `@Cron(EVERY_3_HOURS)` | Dispara la generación masiva del reporte |
| `JobOrder` / `UpdateJobOrder` | interno | Crea/actualiza el estado del job de reporte |
| `LogsReport` | interno | Genera el reporte de logs de Auth Cloud |

---

## Flujo principal (histórico)

```
1. Cron cada 3h → trigger-bulk-creation
2. Crea un JobOrder (estado pendiente)
3. LogsReport genera el reporte de logs de auth en background
4. UpdateJobOrder marca completado
```

---

## Notas especiales

- **DEPRECADO**: el sufijo `Dep` marca el repo como fuera de uso. Antes de borrarlo, confirmar quién genera hoy los reportes de logs de auth (posible reemplazo en Auth Cloud o en un job nuevo).
- **NestJS 7 / Mongoose 5**: stack antiguo, coherente con su condición legacy.
- Candidato a archivar/eliminar tras verificar reemplazo.
