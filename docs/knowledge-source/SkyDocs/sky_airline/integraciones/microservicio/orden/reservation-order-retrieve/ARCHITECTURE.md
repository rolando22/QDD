# reservation-order-retrieve
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **recuperación de órdenes de venta** (reservation-order). Es la capa
de lectura del registro de orden: busca la orden por PNR, email u order-manager, y
sirve los datos de la venta (pasajeros, ítems, estación) al resto del ecosistema.
Complementa a `reservation-order` (escritura) con las consultas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `get-reservation-bff`, `document-manager-retrieve`, `send-receipt-ms`, atención (HTTP `v1/orders/*`)
- **Publico**: cambios de orden (`reservation-order-publisher.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `reservation-order`, `order-id`, `station-data`, `reservation-order-pse`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `search-reservation` | `GET v1/orders` | Busca órdenes |
| `find-order-by-pnr` | `POST v1/orders/findByPnrOrderManager` | Orden por PNR / order-manager |
| (por email) | `POST v1/orders/findByEmail` | Órdenes por email |

---

## HTTP API

**Base path**: `/v1/orders`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/orders` | Buscar órdenes |
| `POST` | `/v1/orders/findByPnrOrderManager` | Por PNR / order-manager |
| `POST` | `/v1/orders/findByEmail` | Por email |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `reservation-order` | Orden de venta (esquema flexible, `strict:false`) |
| `order-id` | Correlativo de orden (concurrencia optimista) |
| `station-data` | Datos de estación/aeropuerto |
| `reservation-order-pse` | Órdenes PSE |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BFF as get-reservation-bff / send-receipt-ms
    participant RO as reservation-order-retrieve
    participant DB as MongoDB (reservation-order)

    BFF->>RO: POST /v1/orders/findByPnrOrderManager
    RO->>DB: busca la orden
    RO-->>BFF: orden de venta (pasajeros, ítems)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Capa de **lectura** de órdenes; par con `reservation-order` (escritura, ya documentado). Muy consumido por `get-reservation-bff` ([flujo-mmb.md](../../../../flujos/flujo-mmb.md)) y comprobantes.
