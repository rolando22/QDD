# schedule-information-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **información de itinerarios/horarios de vuelo** (schedule
information). Devuelve la programación de vuelos: itinerarios por rutas, vuelo único
por origen-destino (single-OD) y detalle de un vuelo. Alimenta a buscadores y flujos
que necesitan los horarios/frecuencias sin cotizar precio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: buscadores/flujos que necesitan horarios (HTTP `v1/schedule-information/*`)
- **Llamo a**: `flight` (`flight.client`), `security`, `schedule-information-publisher`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `flights.schedule-information` | `POST v1/schedule-information/flights` | Itinerarios/horarios por rutas |
| `single-od.flight.schedule-information` | `POST v1/schedule-information/flight/single-od` | Vuelo único por origen-destino |
| `single-flight.schedule-information` | `POST v1/schedule-information/flight` | Detalle de un vuelo |

---

## HTTP API

**Base path**: `/v1/schedule-information`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/schedule-information/flights` | Itinerarios por rutas |
| `POST` | `/schedule-information/flight/single-od` | Vuelo por OD |
| `POST` | `/schedule-information/flight` | Detalle de vuelo |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Flight | `flight.client` | Datos de vuelos/horarios |
| Publisher | `schedule-information-publisher.client` | Publica itinerarios |

---

## Flujo principal

```
1. Buscador → POST /v1/schedule-information/flights (rutas)
2. flight.client → horarios/itinerarios
3. Devuelve la programación de vuelos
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

- Información de **horarios/frecuencias** (sin precio); complementa a `shopping-calendar-bl` (precios por día) y `airport-route-ms` (rutas). Par con `schedule-information-publisher-ms`.
- Conserva algo de scaffold (`jsonplaceholder.client`).
