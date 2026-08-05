# ancillaries-notifications-job
> Versión: 1.0.0 (NestJS 7) | Última actualización: 14-07-2026

Job programado que **envía notificaciones diarias relacionadas con ancillaries y vuelos próximos** a los pasajeros. Dispara notificaciones de **preflight** (previo al vuelo, para upsell/recordatorio de servicios), preflight **MIA** (segmento/mercado específico) y de **zero-fare** (ofertas/tarifa cero). Delega el envío en `notification-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: crons diarios `@Cron` (horas fijas).
- **Yo llamo (HTTP)**: `notification-bl` (`notification-bl.client`) — envío efectivo de la notificación.
- **Base de datos**: MongoDB (Mongoose 6).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- Base de datos: **MongoDB** (Mongoose 6)
- HTTP: `notification-bl`

---

## Cron Jobs / interactors

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `preflight-notification` | `30 15 * * *` (diario ~15:30) | Notificación preflight (recordatorio/upsell) |
| `preflight-mia-notification` | `0 0 15 * * *` (diario 15:00) | Preflight para MIA (segmento/mercado específico) |
| `zero-fare-notification` | `0 30 16 * * *` (diario 16:30) | Notificación de tarifa cero (zero fare) |

---

## Dependencias externas (HTTP)

| Cliente | Uso |
|---------|-----|
| `notification-bl.client` | Envío de la notificación (email/push/…) |

---

## Flujo principal

```
En horarios diarios definidos:
1. El interactor correspondiente selecciona los pasajeros/vuelos objetivo
2. Arma la notificación (preflight / preflight-MIA / zero-fare)
3. Llama a notification-bl para enviarla
```

---

## Notas especiales

- **Notificaciones preflight/zero-fare**, no "confirmaciones de compra": son notificaciones proactivas orientadas a upsell/recordatorio. Precisa el doc previo.
- **NestJS 7 / Mongoose 6**: stack antiguo.
- Depende de `notification-bl` como canal único de envío.
