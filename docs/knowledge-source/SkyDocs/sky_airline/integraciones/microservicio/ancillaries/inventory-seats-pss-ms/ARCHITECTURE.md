# inventory-seats-pss-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **disponibilidad de asientos desde PSS** (Passenger Service System /
Sabre). Recupera el mapa de asientos y su disponibilidad desde el PSS para un vuelo. Es
una de las dos fuentes de inventario de asientos (la de reservas).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `inventory-seats-bl` (HTTP `/inventory/seats/pss`)
- **Llamo a**: PSS (`retrieve-seats-availability.client`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `seats-availability` | `GET /inventory/seats/pss` | Disponibilidad de asientos (PSS) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/inventory/seats/pss` | Asientos desde PSS |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Fuente **PSS** (reservas/Sabre) del inventario de asientos; par con `inventory-seats-dcs-ms` (check-in), consolidados por `inventory-seats-bl`.
