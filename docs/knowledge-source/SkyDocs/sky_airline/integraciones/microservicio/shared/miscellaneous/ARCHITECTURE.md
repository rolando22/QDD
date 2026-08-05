# miscellaneous
> Versión: (express) | Última actualización: 07-07-2026

Microservicio de **misceláneos** (Express). Provee datos/utilidades varias transversales (catálogos, helpers) que no encajan en un dominio específico. Es el `miscellaneous.client` referenciado por refund/ticket-priority.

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
- Utilidades/catálogos transversales; referenciado por `refund-bl`, `ticket-priority-bl`, `refund-alert-bl`. **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
