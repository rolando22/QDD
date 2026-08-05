# order_bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **órdenes** (implementación en **Express**, no NestJS). Lógica de
negocio de las órdenes de venta sobre `order_ms`. Es la pieza Express BL del dominio
orden.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: `integraciones/microservicio/servicios` (órdenes)
- **Llamo a**: `order_ms` (capa de datos)

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) |
| Base de datos | MongoDB (Mongoose) |

---

## Flujo principal
```
1. Flujo → API Express de order_bl
2. lógica de negocio de la orden → order_ms (datos)
```

---

## Setup local
```bash
npm install && npm start
```

---

## Notas especiales
- Par BL/MS Express (`order_bl` ↔ `order_ms`). Excepción arquitectónica dentro del dominio orden (mayormente NestJS). Verificar vigencia con el equipo.
