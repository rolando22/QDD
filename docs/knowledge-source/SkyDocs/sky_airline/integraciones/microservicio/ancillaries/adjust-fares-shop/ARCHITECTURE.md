# adjust-fares-shop
> Versión: 1.0.0 (NestJS 7, base ms-arquitecturabase-nestjs) | Última actualización: 14-07-2026

Microservicio que **ajusta las tarifas del shop** durante la compra. Recibe la solicitud de ajuste y recalcula/ajusta el pricing contra el PSS **Galaxy (Connect Point)** vía SOAP, aplicando las reglas comerciales correspondientes. Es una pieza puntual del dominio de pricing/ancillaries que materializa el ajuste de fares sobre la oferta del shop.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: capa de compra/pricing que necesita ajustar tarifas del shop.
- **Yo llamo (SOAP)**: **Connect Point / Galaxy** (`soap-clients/connect-point/pricing.client.ts`) — recálculo de pricing en el PSS.
- **Base de datos**: MongoDB (Mongoose 5).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture; base `ms-arquitecturabase-nestjs`)
- Base de datos: **MongoDB** (Mongoose 5)
- Integración: **SOAP** Connect Point / Galaxy (pricing)

---

## HTTP API

| Método | Endpoint | Caso de uso | Descripción |
|--------|----------|-------------|-------------|
| `POST` | `pricing/fares/adjust` | `adjust-fares-shop` | Ajusta/recalcula tarifas del shop |

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `adjust-fares-shop` | Orquesta el ajuste llamando a Galaxy pricing (SOAP) y aplicando reglas |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant SHOP as Compra/pricing
    participant MS as adjust-fares-shop
    participant GAL as Galaxy (Connect Point, SOAP)

    SHOP->>MS: POST pricing/fares/adjust
    MS->>GAL: Recalcula pricing (SOAP)
    GAL-->>MS: Tarifas ajustadas
    MS-->>SHOP: Fares ajustadas
```

---

## Notas especiales

- **Integración SOAP a Galaxy**: la parte crítica es el cliente `connect-point/pricing`. Sensible a cambios del PSS.
- **NestJS 7** sobre la plantilla base (el `name` sigue siendo `ms-arquitecturabase-nestjs`).
- Alcance acotado: un solo endpoint. Complementa a `pricing_bl`/`pricing_ms`.
