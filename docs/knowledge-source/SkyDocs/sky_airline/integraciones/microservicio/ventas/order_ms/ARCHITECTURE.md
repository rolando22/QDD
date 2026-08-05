# order_ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **órdenes de venta** (implementación en **Express**, no NestJS). Capa de
datos/API de las órdenes de venta, con estructura propia (`Source/`, `order_ms/`). Es una
de las piezas Express del dominio ventas/orden.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: `integraciones/microservicio/ventas` (órdenes)
- **Me consultan**: flujos que operan órdenes de venta

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — carpetas `Source/`, `order_ms/`, `docs/` |
| Base de datos | MongoDB (Mongoose) |

---

## Flujo principal
```
1. Flujo de venta → API Express de order_ms
2. CRUD/consulta de órdenes → MongoDB
```

---

## Setup local
```bash
npm install && npm start
```

---

## Notas especiales
- **Excepción arquitectónica** (Express) dentro del dominio orden/ventas (como `sky-ms-crud-wallet`, `sky-ms-gds`). Convive con `order_bl` (Express) y los `order-*-bl` (NestJS). Verificar vigencia con el equipo.
