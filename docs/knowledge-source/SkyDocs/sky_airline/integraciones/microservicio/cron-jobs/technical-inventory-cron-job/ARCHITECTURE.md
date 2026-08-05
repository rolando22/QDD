# technical-inventory-cron-job
> Versión: 0.0.1 (NestJS 10, Node 16) | Última actualización: 14-07-2026

Job programado que **monitorea el inventario técnico** (materiales/repuestos de mantenimiento) de Sky contra el sistema de technical inventory. Cada 4-6 horas revisa el estado de las **conexiones**, los **consumos** de inventario y las **órdenes de compra rechazadas**, para mantener el control de stock técnico y alertar desviaciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: crons internos `@Cron(EVERY_4_HOURS)` (×2) y `@Cron(EVERY_6_HOURS)` (`technical-inventory.controller`).
- **Yo llamo (HTTP)**: `technical-inventory` (`technical-inventory.client`) — sistema de inventario técnico.
- **Base de datos**: MongoDB (estado/resultado de las revisiones).

---

---

## Stack

- Runtime: **Node.js 16 + NestJS 10** (Clean Architecture, `src/microservices/...`)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- HTTP: Axios

---

## Cron Jobs / interactors

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `review-connections` | `EVERY_4_HOURS` | Revisa el estado de las conexiones al inventario |
| `review-consumptions` | `EVERY_4_HOURS` | Revisa los consumos de inventario |
| `rejected-purchase-orders` | `EVERY_6_HOURS` | Revisa órdenes de compra rechazadas |

---

## Dependencias externas (HTTP)

| Cliente | Uso |
|---------|-----|
| `technical-inventory.client` | Sistema de inventario técnico (conexiones/consumos/POs) |

---

## Flujo principal

```
Cada 4-6h (según tarea):
1. review-connections → chequea conexiones del sistema de inventario
2. review-consumptions → verifica consumos registrados
3. rejected-purchase-orders → detecta POs rechazadas
→ persiste hallazgos / alerta
```

---

## Notas especiales

- **Monitoreo, no sólo "sync"**: revisa conexiones, consumos y POs rechazadas — más específico que "sincroniza inventario". Corrige el doc previo.
- Nota: la carpeta usa `insfrastructure` (typo) en `src/microservices/`.
- **NestJS 10 / Node 16**: stack relativamente moderno.
