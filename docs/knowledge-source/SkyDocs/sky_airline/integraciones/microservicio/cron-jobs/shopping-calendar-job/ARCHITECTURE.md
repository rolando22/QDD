# shopping-calendar-job
> Versión: (job) | Última actualización: 07-07-2026

**Job de refresco del calendario de tarifas.** Cron que recalcula/actualiza la oferta
del calendario de precios (lowest fares por día) consultando el motor de tarifas y
llenando la caché que sirve `shopping-calendar-bl`. Mantiene el calendario de precios
del buscador al día sin recotizar en cada request.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron)
- **Llamo a**: `flight-retrieve-bl` (`flight-retrieve-bl.client`) — cotización/horarios
- **Alimenta**: la caché `flight_schedule_cache` de `shopping-calendar-bl`

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Base de datos: MongoDB (Mongoose) — escribe la caché
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Cron Jobs

| Interactor | Descripción |
|-----------|-------------|
| `calendar-offer` | Recalcula la oferta del calendario (lowest fares por día) y refresca la caché |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `flight-retrieve-bl` | `flight-retrieve-bl.client` | Tarifas/horarios de vuelo |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant CJ as shopping-calendar-job
    participant FR as flight-retrieve-bl
    participant DB as flight_schedule_cache

    CRON->>CJ: dispara calendar-offer
    CJ->>FR: cotiza tarifas por día
    CJ->>DB: refresca la caché
    Note over DB: shopping-calendar-bl la sirve al buscador
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Par con `shopping-calendar-bl`: este job **llena** la caché, aquel la **sirve**. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
