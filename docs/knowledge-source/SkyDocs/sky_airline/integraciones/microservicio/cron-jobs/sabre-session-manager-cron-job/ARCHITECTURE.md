# sabre-session-manager-cron-job
> Versión: 2.0.0 (NestJS) | Última actualización: 14-07-2026

Job programado que **administra el pool de sesiones y tokens de Sabre** (GDS/PSS). Sabre exige mantener un pool de sesiones vivas y tokens rotando; este job las **renueva, refresca, libera y limpia** periódicamente para que las integraciones con Sabre (reservas, tarifas, refunds) siempre dispongan de una sesión válida y no se agoten los límites. Es infraestructura crítica que sostiene todas las llamadas a Sabre del ecosistema.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: cron NestJS (schedule configurable, persistido en `schedule-time`).
- **Yo llamo (HTTP)**: `sabre-manager` (`sabre-manager.client`) — gestiona el pool real de sesiones/tokens contra Sabre.
- **Base de datos**: MongoDB — colección `schedule-time` (parámetros de scheduling) y estado de sesiones/tokens.
- **Beneficia a**: todos los servicios que integran con Sabre (booking, tarifas, refunds, `queue-no-show-cron-job`, etc.).

---

---

## Stack

- Runtime: **Node.js + NestJS 9** (Clean Architecture)
- Scheduler: `@nestjs/schedule` (schedule configurable vía `schedule-time`)
- Base de datos: **MongoDB** (Mongoose 8)
- Integración: `sabre-manager` (HTTP)

---

## Casos de uso (interactors — cronjob)

| Interactor | Función |
|-----------|---------|
| `renew-session-token` | Renueva tokens de sesión |
| `renew-pool-session-token` | Renueva tokens del pool de sesiones |
| `renew-sessionless-token` | Renueva tokens sessionless |
| `refresh-session-object` | Refresca el objeto de sesión |
| `release-unused-session-token` | Libera tokens sin uso (evita saturar el pool) |
| `clean-old-session-object-context` | Limpia contextos de sesión viejos |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `schedule-time` | Parámetros de scheduling de cada tarea |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CR as Cron (schedule-time)
    participant JOB as sabre-session-manager-cron-job
    participant SM as sabre-manager (Sabre)

    CR->>JOB: Dispara tarea de mantenimiento
    JOB->>SM: Renueva / refresca tokens del pool
    JOB->>SM: Libera tokens sin uso + limpia contextos viejos
    Note over JOB: mantiene siempre sesiones válidas para el GDS
```

---

## Notas especiales

- **Infra crítica de Sabre**: si falla, las integraciones GDS empiezan a fallar por sesiones expiradas. Alta prioridad operativa.
- **Schedule dinámico**: los tiempos se leen de `schedule-time` (Mongo), no están hardcodeados como `@Cron` fijos.
- **NestJS 9 / Mongoose 8** (versión moderna del stack de jobs).
