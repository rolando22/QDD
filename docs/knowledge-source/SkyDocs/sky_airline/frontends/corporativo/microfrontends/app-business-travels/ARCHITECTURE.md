# app-business-travels
> Versión: 1.8.1 | Última actualización: 07-07-2026

Microfrontend de **viajes del portal corporativo** (Business/B2B). Es la sección
donde las empresas cliente gestionan sus viajes: reservas pagadas y por pagar,
estado de vuelos, cancelaciones de reservas, documentos de compra y reportes de
movimientos (corporativos). Concentra la operación de viajes del canal B2B.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config del portal corporativo (single-spa)
- **Llamo a** (vía `api/`): `public-market-bookings`, `business-bookings`, `business-movements`, `business-documents`, `corporate-reports-bl` (reportes), `business-redirection`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue (Options API) + Vuex |
| MFE | single-spa-vue |
| UI | ant-design-vue |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/app-business-travels` |

---

## Estructura principal

```
src/
├── views/
│   ├── TravelTabs.vue           # tabs contenedor
│   ├── PaidBookings.vue · UnpaidBookings.vue   # reservas pagadas / por pagar
│   ├── FlightState.vue          # estado de vuelos
│   ├── MovementReport.vue · MovementReportCorp.vue  # reportes de movimientos
├── components/
│   ├── CancelBookingConfirmationDrawer.vue · CancelationBookingSuccessDrawer.vue · CancelationBookingErrorDrawer.vue
│   ├── PurchaseDocumentErrorDrawer.vue · MovementReportFilterComponent.vue
├── api/
│   ├── business-bookings/ · public-market-bookings/
│   ├── business-movements/ · business-documents/
│   ├── corporate-reports-bl-client/ · business-redirection/
│   └── dataLayer.js
├── router/ · i18n/ · icons/ · constants/
```

---

## Vistas / capacidades

| Vista | Qué hace |
|-------|----------|
| `PaidBookings` / `UnpaidBookings` | Reservas pagadas / pendientes de pago |
| `FlightState` | Estado de los vuelos |
| `MovementReport` / `MovementReportCorp` | Reportes de movimientos (con filtros) |
| Drawers de cancelación | Confirmar / éxito / error al cancelar reservas |

---

## Servicios consumidos (api/)

| Servicio | Uso |
|----------|-----|
| `business-bookings` / `public-market-bookings` | Reservas B2B / mercado público |
| `business-movements` | Movimientos de cuenta corporativa |
| `business-documents` | Documentos de compra |
| `corporate-reports-bl` | Reportes corporativos |
| `business-redirection` | Redirecciones del portal |

---

## Flujo principal

```
1. El shell corporativo monta el MFE (single-spa)
2. TravelTabs → PaidBookings / UnpaidBookings / FlightState
3. api/business-bookings + public-market-bookings → carga reservas
4. Usuario cancela una reserva (drawers de confirmación/éxito/error)
5. MovementReport → api/business-movements + corporate-reports-bl (reportes)
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Sirve tanto reservas **B2B** (`business-bookings`) como de **mercado público** (`public-market-bookings`).
