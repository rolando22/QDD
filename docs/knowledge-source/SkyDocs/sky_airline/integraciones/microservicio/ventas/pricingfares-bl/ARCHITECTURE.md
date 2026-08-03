# pricingfares-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **pricing de tarifas de vuelo (fares-shop)**. Cotiza las tarifas
disponibles para una búsqueda de vuelos, aplicando incentivos/promos (por beneficio,
empresa, estado), inventario y rutas. Es el motor de precios de vuelo que consumen los
buscadores del flujo de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `is-flight-selector`, buscadores (HTTP `v1/fares-shop`, `v2/fares-shop`)
- **Llamo a**: pre-order, inventory-flights, `incentive` (`incentives-engine`), airport-routes

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases (9 interactors — selección)

| Interactor | Descripción |
|-----------|-------------|
| `get-api-fares-shop` / `get-api-fare-quote-shop` | Cotiza tarifas (shop / quote) |
| `get-api-incentive*` | Aplica incentivos (por benefit-assignation, business-id, state) |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/fares-shop` · `/v2/fares-shop` | Cotización de tarifas |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| pre-order / inventory-flights | Inventario de vuelos |
| `incentive` (incentives-engine) | Descuentos/beneficios |
| airport-routes | Rutas |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as is-flight-selector
    participant PF as pricingfares-bl
    participant INV as inventory-flights
    participant INC as incentives-engine

    FE->>PF: POST /v2/fares-shop
    PF->>INV: inventario/tarifas
    PF->>INC: aplica incentivos
    PF-->>FE: tarifas cotizadas
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- **Motor de precios de vuelo** del flujo de venta; aplica los incentivos de `incentives-engine`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
