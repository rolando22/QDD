# add-services-ms
> Versión: 1.5.0 (NestJS, Node 18) | Última actualización: 14-07-2026

Microservicio que **agrega servicios/ancillaries a una reserva a través de Sabre Digital Connect (DC)**. Recibe la solicitud de agregar servicios (asientos, ancillaries) y ejecuta el flujo contra Sabre DC en dos variantes: **MTO** (agregado directo sobre la orden) y **exchange** (agregado durante un cambio de reserva). Consulta PNR, asientos, ancillaries y total, y confirma la compra en Sabre. Es la pieza de bajo nivel que materializa la venta de servicios adicionales en el PSS.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: `add-services-bl` / canal de compra de ancillaries.
- **Yo llamo (HTTP)**: **Sabre DC** vía clientes:
  - `sabre-pnr` — obtiene el PNR/reserva
  - `sabre-seats` — asientos
  - `sabre-ancillaries` — ancillaries
  - `sabre-get-total` — total a cobrar
  - `purchase` — confirma la compra
- **Base de datos**: MongoDB (Mongoose 8) para trazas del proceso.

---

---

## Stack

- Runtime: **Node.js 18 + NestJS 9** (Clean Architecture, `src/microservice/...`)
- Base de datos: **MongoDB** (Mongoose 8)
- Integración: **Sabre Digital Connect** (múltiples clientes HTTP)

---

## HTTP API

| Método | Endpoint | Caso de uso | Descripción |
|--------|----------|-------------|-------------|
| `POST` | `v1/services/sabre/dc/mto/add` | `add-services-sabre` | Agregar servicios directamente sobre la orden (MTO) |
| `POST` | `v1/services/sabre/dc/exchange/add` | `add-services-exchange` | Agregar servicios durante un cambio (exchange) |

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `add-services-sabre` | Flujo de agregado directo (MTO) |
| `add-services-exchange` | Flujo de agregado en cambio de reserva |

---

## Dependencias externas (Sabre DC)

| Cliente | Uso |
|---------|-----|
| `sabre-pnr` | Recupera el PNR |
| `sabre-seats` | Selección de asientos |
| `sabre-ancillaries` | Ancillaries |
| `sabre-get-total` | Cálculo de total |
| `purchase` | Confirmación de compra |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BL as add-services-bl / compra
    participant MS as add-services-ms
    participant SB as Sabre DC

    BL->>MS: POST v1/services/sabre/dc/mto/add
    MS->>SB: sabre-pnr (recupera reserva)
    MS->>SB: sabre-seats / sabre-ancillaries (agrega servicios)
    MS->>SB: sabre-get-total (calcula)
    MS->>SB: purchase (confirma)
    MS-->>BL: Resultado del agregado
```

---

## Notas especiales

- **Integración pura a Sabre DC**: casi toda la lógica es orquestar los clientes Sabre para MTO/exchange. Sensible a cambios en la API de Sabre.
- **Par de `add-services-bl`** (capa de negocio por encima).
- **NestJS 9 / Node 18**: stack moderno.
