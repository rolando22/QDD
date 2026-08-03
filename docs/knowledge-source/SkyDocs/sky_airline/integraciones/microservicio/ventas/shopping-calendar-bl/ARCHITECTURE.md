# shopping-calendar-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **calendario de tarifas más bajas** (lowest fares calendar). Dado
un par origen-destino, devuelve las tarifas más bajas por día para pintar el
calendario de precios del buscador. Usa una caché de horarios/tarifas de vuelo para
responder rápido.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: buscadores de vuelos (`is-flight-selector`, flight-box) para el calendario de precios (HTTP `v1/calendar/lowest-fares`)
- **Datos**: caché `flight_schedule_cache` (alimentada por `shopping-calendar-job`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `flight_schedule_cache`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/calendar/lowest-fares` | Tarifas más bajas por día (calendario) |
| `GET`  | `/v1/home` | Healthcheck |

---

## Base de datos MongoDB

Colección `flight_schedule_cache` — caché de horarios/tarifas por ruta (para responder el calendario sin recotizar en vivo).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as is-flight-selector / flight-box
    participant CB as shopping-calendar-bl
    participant DB as flight_schedule_cache

    FE->>CB: POST /v1/calendar/lowest-fares (origen-destino)
    CB->>DB: lee tarifas cacheadas por día
    CB-->>FE: calendario de precios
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

- Sirve el **calendario de precios** del buscador; la caché la refresca `shopping-calendar-job`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
