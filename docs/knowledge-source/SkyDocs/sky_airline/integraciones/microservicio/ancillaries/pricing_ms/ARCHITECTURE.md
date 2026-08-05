# pricing_ms
> Versión: (express) | Última actualización: 07-07-2026

Microservicio de **pricing** (Express). Capa de datos/cálculo de precios de vuelos y servicios. Fuente del `pricing.client` que consumen `pricing-services-bl`, `flight-services-shop-ms`, `fares-shop-by-fareclass`.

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
- Par con `pricing_bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
