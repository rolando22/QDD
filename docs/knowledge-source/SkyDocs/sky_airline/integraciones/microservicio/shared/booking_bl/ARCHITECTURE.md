# booking_bl
> Versión: (express) | Última actualización: 07-07-2026

Capa de negocio de **reservas (booking)** (Express). Orquesta la creación/gestión de reservas sobre `booking_ms`. Es el `booking-bl` que consumen refund-rule, ivr, boarding-pass, etc.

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
- Par con `booking_ms`. Referenciado como `booking-bl.client` por muchos servicios. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
