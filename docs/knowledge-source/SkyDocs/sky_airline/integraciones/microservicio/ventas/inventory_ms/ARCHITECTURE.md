# inventory_ms
> Versión: (express) | Última actualización: 07-07-2026

Microservicio de **inventario de vuelos** (Express). Capa de datos del inventario: disponibilidad, clases tarifarias y asientos por vuelo. Fuente de inventario que consumen el pricing y los buscadores.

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
- Par con `inventory_bl` (BL). Consumido por `pricingfares-bl`, `pricing-bundles-bl`, `inventory-fares-bff`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
