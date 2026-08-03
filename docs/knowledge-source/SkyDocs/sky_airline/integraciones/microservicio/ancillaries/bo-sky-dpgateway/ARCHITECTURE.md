# bo-sky-dpgateway
> Versión: 0.0.1 (Express, Node 8) | Última actualización: 14-07-2026

Gateway de **pricing de servicios/ancillaries y promocodes** de Sky (`SkyAirline Web Service Gateway`). Expone una fachada HTTP para confirmar tarifas de servicios y bundles, gestionar el ciclo completo de **códigos promocionales de ancillaries** (generar, procesar, consultar, registrar/confirmar/borrar uso pendiente) y **registrar la venta**. Se apoya en el PSS Gateway y en SEATMAX (asientos/bundles). Es una pieza del dominio ancillaries/pricing.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: canales/backoffice que necesitan confirmar fares de ancillaries, aplicar promocodes o registrar ventas.
- **Yo llamo (HTTP)**:
  - `pss-gateway` (`PSS_GATEWAY_URL`) — PSS/pricing
  - `seatmax` (`SEATMAX_BASE_URL`, `SEATMAX_BUNDLE_URL`) — asientos/bundles
- **Base de datos**: MongoDB (`MONGODB_URL`) — estado de promocodes/uso pendiente.

---

---

## Stack

- Runtime: **Node.js 8.9 + Express 4** (⚠️ runtime EOL)
- Base de datos: **MongoDB** (Mongoose 5)
- Integraciones: PSS Gateway, SEATMAX
- Docs: Swagger (`api-docs/`, `/api-docs.json`)

---

## HTTP API (base `/pricing`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/pricing/confirmServiceFares` | Confirmar tarifas de servicios |
| `POST` | `/pricing/confirmBundlesFares` | Confirmar tarifas de bundles |
| `POST` | `/pricing/generateAncPromoCode` · `processAncPromoCode` · `getAncPromoCode` | Ciclo de promocodes de ancillaries |
| `POST` | `/pricing/registerPendingUsePromoCode` · `findPendingUsageConfirmation` · `confirmPendingUsage` · `deletePendingUsageConfirmation` | Uso pendiente del promocode (reserva/confirma/borra) |
| `POST` | `/pricing/registerSale` | Registrar la venta |
| `GET` | `/health` · `/ready` · `/api-docs.json` | Health / Swagger |

---

## Flujo principal (promocode de ancillary)

```
1. Cliente aplica promocode → POST /pricing/getAncPromoCode (valida)
2. Reserva el uso → registerPendingUsePromoCode
3. Confirma tarifas de servicios/bundles → confirmServiceFares / confirmBundlesFares
4. Al pagar → confirmPendingUsage + registerSale
   (o deletePendingUsageConfirmation si se cae la compra)
```

---

## Notas especiales

- **Foco real: fares de ancillaries + ciclo de promocodes + registro de venta** (más específico que "gateway de dynamic products").
- **Node 8.9 (EOL)**: runtime muy antiguo; `index.js` monolítico. Prioridad de modernización.
- Solapa con `bo-sky-financialgateway` (mismo patrón de gateway Express Node 8, dominio distinto).
