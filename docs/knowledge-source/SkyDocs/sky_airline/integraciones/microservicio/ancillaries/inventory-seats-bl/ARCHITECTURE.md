# inventory-seats-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **inventario de asientos**. Consolida la disponibilidad de asientos de
un vuelo combinando las dos fuentes: PSS (reservas) y DCS (check-in/departure). Es el punto
único de disponibilidad de asientos que consume la venta de asientos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `seats-availability` (MFE/BL), flujos de asientos (HTTP `/inventory/seats`)
- **Llamo a**: `inventory-seats-pss-ms`, `inventory-seats-dcs-ms`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `inventory-seats` | `GET /inventory/seats` | Disponibilidad consolidada (PSS + DCS) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/inventory/seats` | Disponibilidad de asientos consolidada |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant FE as seats-availability
    participant BL as inventory-seats-bl
    participant PSS as inventory-seats-pss-ms
    participant DCS as inventory-seats-dcs-ms
    FE->>BL: GET /inventory/seats
    BL->>PSS: disponibilidad PSS
    BL->>DCS: disponibilidad DCS
    BL-->>FE: mapa de asientos consolidado
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consolida **PSS (reservas) + DCS (check-in)** en una sola disponibilidad. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
