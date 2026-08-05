# get-reservation-bff
> Versión: 4.5.0 | Última actualización: 07-07-2026

**BFF de recuperación de reservas.** Agrega en una sola respuesta toda la
información de una reserva que necesitan los frontends (MMB, check-in, chatbot):
combina el PNR (Sabre), la orden de venta, el estado de afectaciones y datos de
check-in, y expone un modelo unificado (`/v1/reservation`, `/v2/reservation`). Es
la puerta única de lectura de reservas para los clientes.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: MFEs de MMB (`mmb-search-booking`, `mmb-dashboard`), check-in, `chatbot-bl`
- **Llamo a**: `pnr-information-init`, `reservation-order`, `register-affectation-bl`, `cki-sabre-integration-services`, `check-in-tracker`, `ops-crud-station`, `wci-bff`
- **DB**: comparte cluster de `register-exchange-qa-bd`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — `register-exchange-qa-bd`
- Auth: `@skyairline/lib-auth`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `find-pnr` | `GET /v1/pnr` | Recupera y mapea el PNR |
| `find-order-pnr` | `GET /v1/reservation` | Reserva unificada (PNR + orden + afectaciones) |
| `find-order-pnr-v2` | `GET /v2/reservation` | Versión 2 del modelo de reserva |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/pnr` | PNR mapeado |
| `GET`  | `/v1/reservation` | Reserva unificada (v1) |
| `GET`  | `/v2/reservation` | Reserva unificada (v2) |

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `pnr-information-init` | `http://pnr-information-init-auto-deploy...:3000` | Recuperar PNR (Sabre) |
| `reservation-order` | `http://reservation-order-auto-deploy...:3000` | Orden de venta |
| `register-affectation-bl` | `http://register-affectation-bl-auto-deploy...:3000` | Estado de afectaciones del PNR |
| `cki-sabre-integration-services` / `check-in-tracker` / `wci-bff` | (clients) | Datos de check-in |
| `ops-crud-station` | (client) | Datos de estación/operación |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as mmb-search-booking / dashboard
    participant BFF as get-reservation-bff
    participant PNR as pnr-information-init
    participant ORD as reservation-order
    participant AFF as register-affectation-bl

    FE->>BFF: GET /v1/reservation (?pnr / registry)
    BFF->>PNR: recupera PNR (Sabre)
    BFF->>ORD: obtiene la orden de venta
    BFF->>AFF: consulta afectaciones del PNR
    BFF-->>FE: reserva unificada (PNR + orden + afectaciones + check-in)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/get-reservation-bff.yml`

---

## Notas especiales

- Es el **agregador de lectura** de reservas: los frontends piden acá una sola vez en vez de orquestar PNR + orden + afectaciones + check-in por su cuenta.
- Backend de `mmb-search-booking` (búsqueda de reserva por PNR) y `mmb-dashboard`.
