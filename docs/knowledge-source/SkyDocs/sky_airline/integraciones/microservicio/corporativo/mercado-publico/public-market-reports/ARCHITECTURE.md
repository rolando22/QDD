# public-market-reports
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **reportes y métricas del Mercado Público**. Genera reportes
comerciales y técnicos del canal estatal, registra métricas del embudo (flow-metrics)
y audita órdenes. Agrega datos de registry, declaración jurada, campos extra y
booking para armar los reportes que consume el negocio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice/negocio (HTTP `v1/reports`), frontends (métricas `v1/flow-metrics`)
- **Agrego datos de**: registry (`initial-sale-registry`), sworn-declaration, extra-fields, booking

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) — colecciones `commercial_reports`, `technical_reports`, `public_market_orders_audits`
- Auth: `@skyairline/lib-auth` · Puerto: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-initial-sale-registry` / `get-booking` / `get-sworn-declaration` / `get-extra-fields` | Agregación de datos para el reporte |
| `create-audit` | Auditoría de orden |
| `get-private-token` | Token privado (acceso) |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v1/reports` | `GET` (reportes comercial/técnico) |
| `/v1/flow-metrics` | `POST` (métricas de embudo) |

---

## Base de datos MongoDB

`commercial_reports`, `technical_reports`, `public_market_orders_audits`.

---

## Flujo principal

```
1. Frontend PM → POST /v1/flow-metrics (embudo)
2. Negocio → GET /v1/reports → agrega registry+declaración+booking+extra-fields
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Reportería + observabilidad del embudo del canal estatal. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
