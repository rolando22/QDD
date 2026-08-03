# booking_ms
> Versión: (express) | Última actualización: 07-07-2026

Microservicio de **reservas (booking)** (Express). Capa de datos de las reservas: crea el booking contra el PSS/Sabre y persiste. Es el core de datos de reservas del ecosistema.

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
- Par con `booking_bl`. Referenciado como `booking-ms`/`booking.client` por múltiples servicios. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
