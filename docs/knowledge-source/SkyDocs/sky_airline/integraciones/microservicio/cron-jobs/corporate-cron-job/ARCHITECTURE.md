# corporate-cron-job
> Versión: 1.3.1 (NestJS) | Última actualización: 14-07-2026

Job general del **canal corporativo B2B** de Sky. Agrupa varias tareas programadas: envío de **correos de prepago dos veces al día**, **asignación** y **expiración** de la promoción de **primera compra** (first purchase), y la **conciliación de bookings** corporativos. Se apoya en las BL corporativas de prepago, promoción y conciliación. Los horarios se leen de config (`schedule-time`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: crons NestJS (schedule configurable en `schedule-time`).
- **Yo llamo (HTTP)**:
  - `corporate-prepaid-bl` — prepago corporativo (mails)
  - `corporate-promotion-bl` — promoción first-purchase
  - `corporate-conciliation-bl` — conciliación de bookings
- **Mensajería**: `amqp-ts` (integración con eventos).
- **Base de datos**: MongoDB — `schedule-time` + estado de las tareas.

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Scheduler: `@nestjs/schedule` (schedule dinámico vía `schedule-time`)
- Mensajería: `amqp-ts`
- Base de datos: **MongoDB** (Mongoose 5)

---

## Cron Jobs / interactors

| Interactor | Función |
|-----------|---------|
| `trigger-twice-a-day-prepaid-mail` | Envía correos de prepago 2×/día (via corporate-prepaid-bl) |
| `trigger-assign-first-purchase` | Asigna la promo de primera compra (corporate-promotion-bl) |
| `trigger-expire-first-purchase` | Expira la promo de primera compra |
| `booking-conciliation` | Concilia bookings corporativos (corporate-conciliation-bl) |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `corporate-prepaid-bl` | Prepago corporativo / mails |
| `corporate-promotion-bl` | Promoción de primera compra |
| `corporate-conciliation-bl` | Conciliación de bookings |

---

## Flujo principal

```
Según schedule (schedule-time):
- 2×/día → correos de prepago (corporate-prepaid-bl)
- asignación/expiración de promo first-purchase (corporate-promotion-bl)
- conciliación de bookings corporativos (corporate-conciliation-bl)
```

---

## Notas especiales

- **Job "cajón" del corporativo**: agrupa tareas heterogéneas (mails + promo + conciliación), no una sola sincronización. Corrige el doc previo.
- **Schedule dinámico** en Mongo (`schedule-time`), no `@Cron` fijos.
- **NestJS 7 / Mongoose 5**: stack antiguo.
