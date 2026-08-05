# pricing_bl
> Versión: Express (Node 12) | Última actualización: 14-07-2026

Capa de negocio (**Business Logic**) de **pricing** de Sky. Calcula y confirma precios de **servicios/ancillaries** y el **costo de cambio de segmento (rebooking)** de una reserva. Recibe peticiones desde el canal de compra/cambio, orquesta múltiples microservicios (inventario, booking, tarifas, incentivos, promocodes, flexibilidad, RFM del cliente y el `pricing_ms` de bajo nivel) y devuelve el precio final aplicando reglas de negocio, incentivos y promociones. Es el "cerebro" de pricing por encima de `pricing_ms`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: canal de compra/cambio de vuelo (shops de ancillaries y rebooking) que necesitan cotizar servicios o el costo de cambiar un segmento.
- **Yo llamo (HTTP)** — clientes en `Infraestructure/Services/REST/Client/SKY/`:
  - `MS-Inventory` — disponibilidad, fares shop, farebasis, rutas de aeropuerto, aircraft type, cheapest fares
  - `MS-Booking` — datos de la reserva
  - `MS-Pricing` / `BL-Pricing` — motor de pricing de bajo nivel y simulación de rebooking
  - `MS-Tariff-Anc` — tarifas de ancillaries (tariff hash)
  - `BL-Incentive` — incentivos
  - `BL-Promocode-Anc` — códigos promocionales de ancillaries
  - `MS-Flexibility-Engine` — reglas de rebooking/flexibilidad
  - `MS-Customer-RFM` — segmentación RFM del cliente
- **Auth**: middleware `Auth.js` valida token vía `axios.post` a servicio de auth.
- **Base de datos**: MongoDB propio (colecciones `Order`, `event`).

---

---

## Stack

- Runtime: **Node.js 12 + Express 4**, arquitectura **hexagonal** (`Source/{Application Core, Infraestructure, User Interface, Config, Utils}`)
- API: REST + **GraphQL** (express-graphql en `/graphql`, actualmente resolver demo)
- Base de datos: **MongoDB** (Mongoose 5) — gateways/models `Order`, `event`
- HTTP: Axios (hub de clientes `ClientsHub` / `Rest-Conex`)
- Validación: express-validator (validators por endpoint)

---

## HTTP API

| Método | Endpoint | Caso de uso | Descripción |
|--------|----------|-------------|-------------|
| `GET` | `/` · `/health` · `/live` · `/ready` | — | Home / healthchecks (k8s) |
| `POST` | `/pricing/fares` | ConfirmBundlesFares | Confirmar bundles/fares |
| `POST` | `/pricing/services` | GetServices | Cotizar servicios/ancillaries |
| `POST` | `/pricing/segment/rebooking` | SegmentChangeCost | Costo de cambio de segmento |
| `POST` | `/pricing/segment/v2/rebooking` | SegmentChangeCostMulti | Costo de cambio de múltiples segmentos |

---

## Casos de uso (interactors)

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `GetServicesInteractor` | POST /pricing/services | Cotiza servicios/ancillaries (inventory + tariff-anc + promocode + incentive) |
| `ConfirmBundlesFaresInteractor` | POST /pricing/fares | Confirma precios de bundles/fares |
| `SegmentChangeCostInteractor` | POST /pricing/segment/rebooking | Calcula costo de rebooking de un segmento |
| `SegmentChangeCostMultiInteractor` | POST /pricing/segment/v2/rebooking | Rebooking multi-segmento |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `Order` | Órdenes/cotizaciones de pricing (`Order.model.js` / `Order.gateway.js`) |
| `event` | Eventos del dominio (`event.model.js` / `event.gateway.js`) |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Cuándo se llama |
|----------|---------|-----------------|
| `ms-inventory` | `MS-Inventory` | Fares shop, farebasis, rutas, aircraft type, cheapest fares |
| `ms-booking` | `MS-Booking` | Datos de la reserva a modificar |
| `ms-pricing` / `bl-pricing` | `MS-Pricing` / `BL-Pricing` | Motor de pricing + simulación de rebooking |
| `ms-tariff-anc` | `MS-Tariff-Anc` | Tarifas de ancillaries (tariff hash) |
| `bl-incentive` | `BL-Incentive` | Incentivos |
| `bl-promocode-anc` | `BL-Promocode-Anc` | Promocodes de ancillaries |
| `ms-flexibility-engine` | `MS-Flexibility-Engine` | Reglas de rebooking/flexibilidad |
| `ms-customer-rfm` | `MS-Customer-RFM` | Segmentación RFM del cliente |

> URLs por config (`Infraestructure/Services/REST/Client/SKY/config.js` + `configuration-qa-k8s`).

---

## Flujo principal (costo de cambio de segmento)

```mermaid
sequenceDiagram
    participant CH as Canal (cambio de vuelo)
    participant BL as pricing_bl
    participant BK as ms-booking
    participant INV as ms-inventory
    participant FLX as ms-flexibility-engine
    participant PR as ms-pricing
    participant RFM as ms-customer-rfm

    CH->>BL: POST /pricing/segment/rebooking
    BL->>BK: Obtiene reserva actual
    BL->>INV: Fares shop / rutas del nuevo segmento
    BL->>FLX: Reglas de rebooking aplicables
    BL->>RFM: Segmento del cliente (incentivos)
    BL->>PR: Simula rebooking (precio base)
    BL->>BL: Aplica incentivos/promocodes y arma costo final
    BL-->>CH: Costo de cambio + desglose
```

---

## Notas especiales

- **Excepción arquitectónica**: Express + Node 12 con arquitectura hexagonal explícita (`Application Core` / `Infraestructure` / `User Interface`), dentro de un dominio mayormente NestJS. Verificar vigencia vs versiones NestJS homónimas de pricing.
- **GraphQL presente pero demo**: hay `/graphql` (express-graphql) con resolver `demo.js`; la superficie real hoy es REST.
- **Orquestador puro de pricing**: casi toda la lógica es coordinar 8+ servicios para cotizar; el estado en Mongo (`Order`/`event`) es secundario. Alto acoplamiento con inventory/pricing/tariff.
- Node 12 (EOL): candidato a actualización de runtime.
