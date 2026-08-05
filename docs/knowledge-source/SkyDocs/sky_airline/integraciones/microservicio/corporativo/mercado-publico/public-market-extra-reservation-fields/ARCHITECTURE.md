# public-market-extra-reservation-fields
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **campos extra de reserva del Mercado Público**. Gestiona los datos
adicionales que el canal estatal requiere por reserva/viajero (campos personalizados,
detalle de orden MMB, viajeros), más allá de lo estándar. Es el custodio de los
metadatos específicos de la compra estatal.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `public-market-oc`, checkout estatal (HTTP `v1/travelers`, `v1/order-detail`)
- **Llamo a**: `public-market-bookings`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `travelers`, `extra_fields`, `mmb_order_detail`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-traveler` / `get-all-travelers` | Viajeros de la reserva |
| `create-fields` / `get-fields` / `get-fields-by-pnr` | Campos extra (por PNR) |
| `create-order-detail` | Detalle de orden MMB |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v1/travelers` | `GET`, `GET /:id` |
| `/v1/order-detail` | detalle de orden |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `travelers` | Viajeros de la reserva estatal |
| `extra_fields` | Campos personalizados por reserva |
| `mmb_order_detail` | Detalle de orden MMB |

---

## Flujo principal

```
1. Checkout/OC → crea campos extra + viajeros (create-fields / traveler)
2. get-fields-by-pnr → recupera los metadatos de la reserva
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

- Guarda los **metadatos específicos** que exige la compra estatal (campos extra por viajero/orden). Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
