# flights-ms
> Versión: (express) | Última actualización: 07-07-2026

Microservicio de **vuelos** (Express). Capa de datos de la malla de vuelos (horarios, estados). Fuente del `flights.client` que consumen `flight-status-extractor-ms`, `flights-disruptions-bl`, etc.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — `controllers/`, `routes/`, `models/` |
| Base de datos | MongoDB (Mongoose) |

---

## Notas especiales
- Datos de la **malla de vuelos**. Complementa a `airport-route-ms`, `schedule-information-ms`. **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
