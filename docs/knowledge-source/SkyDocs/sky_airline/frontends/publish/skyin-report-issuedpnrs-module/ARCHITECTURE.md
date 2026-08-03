# skyin-report-issuedpnrs-module
> Versión: 1.0.29 | Última actualización: 07-07-2026

Módulo de **backoffice de reportes de PNRs emitidos y fulfillment** (SKYIN).
Librería Vue 2 embebible que muestra reportes e indicadores del proceso de emisión:
PNRs emitidos, mensajes/estado de fulfillment (incluidos los fallidos), logs de
gift cards y dashboards de indicadores. Es la vista de observabilidad del proceso
de emisión/fulfillment.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): reportes de PNR (`sky-pnr-report-requests`), mensajes de fulfillment (`sky-fullfilment-messages-requests`), logs de gift cards (`sky-logs-giftcards`), `dashboard/report`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-good-table` |
| Charts | `vue-apexcharts` |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-report-issuedpnrs` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts / index.ts
├── gateway-module.vue
├── views/modules/
│   ├── pnr-report-module.vue
│   ├── pnr-report-fulfillment-failed-module.vue
│   ├── pnr-report-indicators-fulfillment.module.vue
│   ├── fullfilment-messages-module.vue
│   └── logs-giftcard-module.vue
├── views/components/  (Filters, MessageConfirmation, List, ...)
├── api/
│   ├── sky-pnr-report-requests.ts · sky-fullfilment-messages-requests.ts
│   ├── sky-logs-giftcards.ts · giftcard-reason.ts · request.ts
```

---

## Capacidades

| Reporte | Detalle |
|---------|---------|
| PNRs emitidos | `pnr-report-module` |
| Fulfillment fallido | `pnr-report-fulfillment-failed-module` |
| Indicadores fulfillment | `pnr-report-indicators-fulfillment` (apexcharts) |
| Mensajes de fulfillment | `fullfilment-messages-module` |
| Logs de gift cards | `logs-giftcard-module` |

---

## Flujo principal

```
1. El portal SKYIN embebe el módulo
2. Selecciona reporte (PNRs emitidos / fulfillment / logs giftcard)
3. api/* → consulta datos + indicadores
4. Renderiza tablas (vue-good-table) y charts (apexcharts)
5. Exporta / filtra
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Vista de **observabilidad de emisión/fulfillment**: complementa a `wallet-logs-ms` (bitácora) y a los MS de orden/booking.
- Herramienta interna (SKYIN).
