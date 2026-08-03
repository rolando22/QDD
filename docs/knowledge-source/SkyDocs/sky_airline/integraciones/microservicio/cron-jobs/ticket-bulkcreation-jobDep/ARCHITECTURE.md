# ticket-bulkcreation-jobDep
> Versión: 1.0.0 (NestJS 7) · **DEPRECADO** | Última actualización: 14-07-2026

⚠️ **Repo deprecado** (sufijo `Dep`). Job que **disparaba la generación masiva de tickets en la Ticket API** de Sky. Cada 3 horas invocaba a la ticket-api para crear tickets en lote (emisión masiva). Autoría: "Célula Transversal". Documentado para trazabilidad histórica; verificar el reemplazo antes de eliminarlo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Estado**: DEPRECADO — no debería estar activo.
- **Disparaba**: `@Cron(EVERY_3_HOURS)` → `trigger-bulk-creation`.
- **Yo llamaba (HTTP)**: `ticket-api` (`ticket-api.client`) — creación masiva de tickets.
- **Base de datos**: MongoDB (Mongoose 5).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule`
- Base de datos: **MongoDB** (Mongoose 5)
- HTTP: `ticket-api`

---

## Casos de uso (interactors)

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `trigger-bulk-creation` | `@Cron(EVERY_3_HOURS)` | Dispara la creación masiva de tickets en ticket-api |

---

## Flujo principal (histórico)

```
1. Cron cada 3h → trigger-bulk-creation
2. Llama a ticket-api para generar tickets en lote
```

---

## Notas especiales

- **DEPRECADO**: confirmar quién realiza hoy la emisión masiva de tickets antes de borrarlo (posible reemplazo en la propia ticket-api o en `queue-no-show`/`service-management`).
- Comparte patrón (`trigger-bulk-creation`) con `auth-logsreport-jobDep`, también deprecado.
- **NestJS 7 / Mongoose 5**: stack antiguo/legacy.
