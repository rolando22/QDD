# skyfly-cron-job
> Versión: 0.0.1 (NestJS 9) | Última actualización: 14-07-2026

Job programado del sistema **SkyFly (lista de standby)** de Sky. Cada minuto/5 minutos **recalcula los segmentos y prioridades de la lista de standby** (pasajeros en espera de cupo/upgrade), consultando el servicio de prioridad de standby. Mantiene la lista de espera ordenada y actualizada casi en tiempo real para el embarque.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: crons internos `@Cron('*/1 * * * *')` y `@Cron(EVERY_5_MINUTES)` (`skyfly-segments.controller`).
- **Yo llamo (HTTP)**: `standby-priority` (`standby-priority.client`) — prioridad de los pasajeros en standby.
- **Base de datos**: MongoDB (estado de la standByList).

---

---

## Stack

- Runtime: **Node.js + NestJS 9** (Clean Architecture, `src/microservice/{aplication-core, infraestructure, user-interface}`)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- HTTP: Axios

---

## Cron Jobs

| Controller | Schedule | Interactor | Descripción |
|------------|----------|-----------|-------------|
| `skyfly-segments` | `*/1 * * * *` (cada minuto) + `EVERY_5_MINUTES` | `recalculate-segments` | Recalcula segmentos/prioridades de la standByList |

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `recalculate-segments` (`standByList`) | Recalcula el orden de la lista de standby usando `standby-priority` |

---

## Flujo principal

```
1. Cron (cada minuto / cada 5 min) dispara skyfly-segments
2. recalculate-segments consulta standby-priority
3. Reordena/actualiza la standByList según prioridad
```

---

## Notas especiales

- **Standby list en (casi) tiempo real**: la frecuencia de 1 minuto refleja que la lista debe estar siempre fresca para el embarque.
- Nota: la carpeta usa `aplication-core` (typo) en vez de `application-core`.
- **NestJS 9**: stack moderno.
