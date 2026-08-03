# schedule-information-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de itinerarios de vuelo**. Publica la información de
itinerarios/horarios (flight itineraries) hacia el resto del ecosistema, desacoplando
a los productores de la programación de vuelos de sus consumidores. Es el "lado
publisher" de la información de horarios.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `schedule-information-ms` y productores de itinerarios (HTTP `v1/schedule-information/flight-itineraries/publisher`)
- **Publico** (RabbitMQ): itinerarios de vuelo

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: publisher
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `flight-itineraries` | `POST v1/schedule-information/flight-itineraries/publisher` | Publica los itinerarios de vuelo |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/schedule-information/flight-itineraries/publisher` | Publicar itinerarios |
| `GET`/`POST` | `/v1/home` | Healthcheck |

---

## Flujo principal

```
1. schedule-information-ms → POST .../flight-itineraries/publisher
2. Publica el itinerario a RabbitMQ
3. Los consumidores actualizan su cache de horarios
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

- Par con `schedule-information-ms` (consulta). Patrón publisher del dominio de horarios.
