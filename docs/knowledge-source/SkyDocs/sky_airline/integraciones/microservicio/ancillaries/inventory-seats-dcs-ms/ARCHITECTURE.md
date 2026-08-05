# inventory-seats-dcs-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **disponibilidad de asientos desde DCS** (Departure Control System /
check-in — "ink"). Recupera el mapa de asientos desde el sistema de control de salidas,
que refleja el estado en check-in/embarque. Es la otra fuente de inventario de asientos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `inventory-seats-bl` (HTTP `inventory/seats/dcs`)
- **Llamo a**: DCS/ink (`ink-seat-availability.client`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `ink-seat-availability` | `GET inventory/seats/dcs` | Disponibilidad de asientos (DCS/check-in) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/inventory/seats/dcs` | Asientos desde DCS |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Fuente **DCS** (check-in/salidas, "ink") del inventario de asientos; par con `inventory-seats-pss-ms`, consolidados por `inventory-seats-bl`.
