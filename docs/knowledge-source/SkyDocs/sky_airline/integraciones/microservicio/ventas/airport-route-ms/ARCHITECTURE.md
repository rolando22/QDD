# airport-route-ms
> Versión: 1.3.4 | Última actualización: 07-07-2026

Microservicio de **aeropuertos y rutas**. Es la fuente de verdad del catálogo de
aeropuertos, las rutas comercializables (incluyendo multi-city) y las reglas de
conexión entre vuelos. Alimenta a los buscadores de vuelos (flight-box, selector)
con los orígenes/destinos válidos y sus combinaciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `flight-box`, `is-flight-selector`, `mmb-search-booking`, MFEs de búsqueda (HTTP `v1/*`)
- **No llama a otros MS**: es catálogo autocontenido (MongoDB)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `airports`, `routes`, `rulesConecctions`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/getAirportList` | Lista de aeropuertos |
| `GET`  | `/v1/aeropathways` | Aeropathways (rutas/itinerarios posibles) |
| `POST` | `/v1/createRoute` | Crear ruta |
| `GET`  | `/v1/getRoutesList` | Lista de rutas |
| `GET`  | `/v1/routesMultiCity` | Rutas multi-city |
| `GET`  | `/v1/rulesConnection` | Reglas de conexión entre vuelos |
| `GET`/`POST` | `/v1/home` | Healthcheck / home |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `airports` | Catálogo de aeropuertos (también usado por `aeropathways`) |
| `routes` | Rutas comercializables |
| `rulesConecctions` | Reglas de conexión entre vuelos (sic: doble "c") |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FB as flight-box / is-flight-selector
    participant AR as airport-route-ms
    participant DB as MongoDB (airports/routes)

    FB->>AR: GET /v1/getAirportList
    AR->>DB: consulta airports
    FB->>AR: GET /v1/getRoutesList (o routesMultiCity)
    AR->>DB: consulta routes + rulesConecctions
    AR-->>FB: orígenes/destinos válidos y conexiones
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

- Catálogo transversal para todos los buscadores de vuelos: un cambio de rutas/aeropuertos impacta el shopping de todos los canales.
- La colección de reglas tiene un typo en el nombre: `rulesConecctions` (doble "c").
