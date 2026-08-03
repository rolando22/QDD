# mmb-exchange
> Versión: 4.11.1 | Última actualización: 07-07-2026

Microfrontend de **cambio de vuelo** dentro de *Manage My Booking* (MMB).
Permite al pasajero, sobre una reserva existente, modificar su itinerario:
buscar el PNR, ver los vuelos actuales, elegir nuevos vuelos/ofertas, ver la
diferencia tarifaria y confirmar el cambio. Es la experiencia self-service de
reprogramación de vuelos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: el shell/root-config de MMB (single-spa)
- **Llamo a** (vía capa `services/`): find-pnr, select-flight, find-offers, shopping-lowest-fares, products, total-detail, routes, register, offload, servicing-city-code-ms
- **Downstream**: emite `CustomEvent` para comunicar el resultado del cambio al contenedor MMB / carrito

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue (`vue-cli-plugin-single-spa`) |
| Estado | Pinia |
| UI | ant-design-vue |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/mmb-exchange` |

---

## Estructura principal

```
src/
├── App.vue                    # raíz del MFE
├── views/
│   └── steps/                 # pasos del wizard de cambio
├── components/
│   ├── admin-flight/          # admin-flights, admin-tabs
│   ├── modify-flight/         # ModifyFlight, ModifySuccess, FlightOverview
│   ├── drawers/               # paneles laterales (condiciones de cambio)
│   ├── utils/ · icons/
│   └── FlightOffers.vue · StepperComponent.vue · ButtonsFooter.vue
├── store/                     # Pinia
│   ├── carousel.js
│   └── modify-flights/        # segments, itinerary, overview, modifySuccess
├── services/                  # clientes HTTP por dominio
│   ├── find-pnr/ · select-flight/ · find-offers/
│   ├── shopping-lowest-fares/ · products/ · total-detail/
│   ├── routes/ · register/ · offload/ · servicing-city-code-ms/
├── composables/ · utilities/ · lang/ · router/
```

---

## Stores (Pinia)

| Store | Estado principal |
|-------|------------------|
| `modify-flights/segments` | Segmentos/vuelos seleccionados |
| `modify-flights/itinerary` | Itinerario actual y modificado |
| `modify-flights/overview` | Resumen del cambio y diferencia tarifaria |
| `modify-flights/modifySuccess` | Resultado de la confirmación |
| `carousel` | Estado del carrusel de ofertas de vuelo |

---

## CustomEvents

| Evento | Cuándo se emite | Uso |
|--------|-----------------|-----|
| `dispatchEvent(...)` | Al confirmar/cancelar el cambio de vuelo | Notifica al shell MMB / carrito el resultado para continuar el flujo |

---

## Flujo principal

```
1. El shell MMB monta el MFE (single-spa)
2. services/find-pnr → recupera la reserva y el itinerario actual
3. Usuario ve FlightOverview y elige modificar
4. services/find-offers + shopping-lowest-fares → muestra vuelos/ofertas disponibles
5. Usuario selecciona nuevo vuelo (store modify-flights/segments)
6. services/total-detail → calcula diferencia tarifaria (overview)
7. Usuario confirma → services/register aplica el cambio
8. ModifySuccess + dispatchEvent → devuelve control al shell MMB / carrito
```

---

## Variables de entorno

```
(URLs de los servicios de find-pnr, select-flight, offers, total-detail, etc.
 inyectadas por el import-map / entorno del shell)
```

---

## Setup local

```bash
npm install
npm run serve
```

Variables: ver configuración del import-map / root-config de MMB
