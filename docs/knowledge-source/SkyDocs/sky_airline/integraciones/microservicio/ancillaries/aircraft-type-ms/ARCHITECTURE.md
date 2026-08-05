# aircraft-type-ms
> Versión: 1.0.0 (NestJS 7, base ms-arquitecturabase-nestjs) | Última actualización: 14-07-2026

Microservicio que **resuelve el tipo de aeronave asignado a los segmentos de un vuelo** consultando el PSS **Galaxy (Connect Point)** por SOAP. Es el dato base para determinar la **configuración de cabina / mapa de asientos** y, con ello, la disponibilidad de asientos y ancillaries en la compra. A diferencia de los `skyops-md-aircrafttypes/*` (maestro operacional), éste es un servicio de consulta orientado a inventario/compra.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: shops/servicios de asientos y ancillaries que necesitan saber el tipo de avión del segmento.
- **Yo llamo (SOAP)**: **Connect Point / Galaxy** (`soap-clients/connect-point/flight.client.ts`) — datos de vuelo/aeronave del PSS.
- **Base de datos**: MongoDB (Mongoose 5).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture; base `ms-arquitecturabase-nestjs`)
- Base de datos: **MongoDB** (Mongoose 5)
- Integración: **SOAP** Connect Point / Galaxy (`flight.client`)

---

## HTTP API

| Método | Endpoint | Caso de uso | Descripción |
|--------|----------|-------------|-------------|
| `GET` | `/inventory/segments/aircraft` | `aircraft-type` | Tipo de aeronave por segmento del vuelo |

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `aircraft-type` | Consulta Galaxy (SOAP) y devuelve el tipo de aeronave del segmento |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant SHOP as Shop (asientos/ancillaries)
    participant MS as aircraft-type-ms
    participant GAL as Galaxy (Connect Point, SOAP)

    SHOP->>MS: GET /inventory/segments/aircraft
    MS->>GAL: Consulta vuelo/aeronave del segmento
    GAL-->>MS: Tipo de aeronave
    MS-->>SHOP: Aircraft type (base para seatmap)
```

---

## Notas especiales

- **Orientado a inventario/compra**, no maestro operacional: complementa (no duplica) a `skyops-md-aircrafttypes-module`. El dato viene de Galaxy en tiempo de compra.
- **NestJS 7** sobre la plantilla base (el `name` sigue siendo `ms-arquitecturabase-nestjs`).
- Base para seats/ancillaries.
