# report-issuedpnrs-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **reportes de PNRs emitidos**. Expone los reportes de emisión: PNRs
emitidos, errores de fulfillment e indicadores. Es la capa de datos/consulta de la
observabilidad de emisión que muestra `skyin-report-issuedpnrs-module`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `skyin-report-issuedpnrs-module` (backoffice) — HTTP `reports/*`
- **Datos**: alimentados por `report-issuedpnrs-listener-ms` (consume eventos de emisión)

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## HTTP API

**Base path**: `/reports`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/reports/issuedpnrs` | PNRs emitidos |
| `POST` | `/reports/fulfillment-errors` | Errores de fulfillment |
| `POST` | `/reports/indicators` | Indicadores |

---

## Flujo principal

```
1. report-issuedpnrs-listener-ms consume eventos de emisión → persiste
2. skyin-report-issuedpnrs-module → POST /reports/* → consulta
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Capa de consulta de la **reportería de emisión** (par con `report-issuedpnrs-listener-ms`). UI: `skyin-report-issuedpnrs-module` ([flujo-backoffice-skyin.md](../../../../flujos/flujo-backoffice-skyin.md)).
