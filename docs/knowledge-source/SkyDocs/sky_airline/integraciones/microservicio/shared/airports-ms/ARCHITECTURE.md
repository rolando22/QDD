# airports-ms
> Versión: 1.0.1 (NestJS) | Última actualización: 14-07-2026

Microservicio de **catálogo de aeropuertos** de Sky. Expone los datos maestros de aeropuertos (por código IATA o el listado completo) como servicio de referencia compartido para el resto del ecosistema, y mantiene actualizada la información — en particular las **zonas horarias (timezones)** — mediante un job interno. Es la fuente canónica de "qué aeropuertos existen y sus datos".

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: cualquier servicio/frontend que necesite datos de aeropuertos (compra, MMB, operaciones).
- **Auth**: `@skyairline/lib-auth` (`Scopes('read:airports')`).
- **Base de datos**: MongoDB — colecciones `airport`, `update`.
- **Tarea interna**: cron `update-airports-tz` (actualiza timezones de los aeropuertos).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture, `src/microservice/{application-core, infrastructure, user-interface}`)
- Base de datos: **MongoDB** (Mongoose 5)
- Auth: `@skyairline/lib-auth` (scopes)
- Docs: Swagger (`@ApiTags('Airports')`)

---

## HTTP API

| Método | Endpoint | Scope | Descripción |
|--------|----------|-------|-------------|
| `GET` | `/` | `read:airports` | Listado completo de aeropuertos |
| `GET` | `/:code` | `read:airports` | Aeropuerto por código IATA |

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `GetAirportsInteractor` | Devuelve todos o uno por `code` |
| `update-airports-data` | Actualiza los datos maestros de aeropuertos |
| `update-airports-tz.task` (`@Cron`) | Job interno que actualiza timezones |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `airport` | Datos maestros de aeropuertos (IATA, nombre, ciudad, país, timezone) |
| `update` | Control de actualizaciones de datos |

---

## Flujo principal

```
1. Un servicio pide GET /:code (con scope read:airports)
2. GetAirportsInteractor consulta Mongo (airport) y responde
3. En background, update-airports-tz mantiene las timezones al día
```

---

## Notas especiales

- **Fuente canónica de aeropuertos**: servicio de referencia; muchos consumidores dependen de él.
- **Actualización de timezones por cron**: no es sólo lectura; refresca datos por su cuenta.
- **NestJS 7** (antiguo) — candidato a actualización.
