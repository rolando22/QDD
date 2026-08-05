# inventory_bl
> Versión: (express) | Última actualización: 07-07-2026

Capa de negocio de **inventario** (Express). Orquesta la consulta de inventario sobre `inventory_ms`, aplicando reglas de negocio. Par BL del inventario.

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
- Par con `inventory_ms` (datos). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
