# public-market-fundaments
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **declaraciones juradas del Mercado Público**. Gestiona las
declaraciones juradas requeridas por la compra estatal: "compra tardía" (late
booking) y "mejor compra" (better buy), con sus motivos, y las asocia a la reserva.
Es el custodio del sustento legal (fundamentos) de cada compra estatal.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `app-public-market-is-flight-selector` (declaración jurada), `public-market-oc` (HTTP `v1/sworn-declaration/*`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `late_booking_sworn_declarations`, `better_buy_sworn_declarations`, `better_buy_sworn_declaration_reasons`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-sworn-declaration` | Crea la declaración jurada |
| `get-sworn-declaration` | Consulta la declaración |
| `set-sworn-declaration-reservation` | Asocia la declaración a la reserva |
| `get-all-sworn-declaration-reasons` | Lista los motivos disponibles |

---

## HTTP API

**Base path**: `/v1/sworn-declaration`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/sworn-declaration` | Crear declaración jurada |
| `GET`  | `/v1/sworn-declaration/:id` | Consultar |
| `PUT`  | `/v1/sworn-declaration/:id/set-reservation` | Asociar a reserva |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `late_booking_sworn_declarations` | Declaración de compra tardía |
| `better_buy_sworn_declarations` (+ `_reasons`) | Declaración de mejor compra + motivos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FS as app-public-market-is-flight-selector
    participant FU as public-market-fundaments
    participant DB as MongoDB

    FS->>FU: POST /v1/sworn-declaration (motivo)
    FU->>DB: guarda la declaración
    FS->>FU: PUT /:id/set-reservation (asocia al PNR)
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

- Custodia el **sustento legal** (declaración jurada) obligatorio en compras estatales — sin él no se completa la compra. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
