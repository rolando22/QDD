# fulfillment_bl
> Versión: (express) | Última actualización: 07-07-2026

Capa de negocio de **fulfillment** (Express). Orquesta el cumplimiento de la orden sobre `fulfillment_ms`. Par BL del fulfillment.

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
- Par con `fulfillment_ms`. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md). **Excepción arquitectónica** (Express clásico) dentro de un dominio mayormente NestJS; verificar vigencia vs las versiones NestJS homónimas.
