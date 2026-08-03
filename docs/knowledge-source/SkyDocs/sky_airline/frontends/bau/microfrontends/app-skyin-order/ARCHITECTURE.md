# app-skyin-order
> Versión: 1.4.1 | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn** que **renderiza el detalle de una orden/reserva**: itinerario (segmentos, origen/destino, horarios), pasajeros y **servicios adicionales** (asientos, equipaje, silla de ruedas, etc.). Es un módulo `single-spa` presentacional: recibe la orden desde el host (props / root store) y la muestra estructurada; no realiza llamadas HTTP propias.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa). Recibe los datos de la orden vía **single-spa props** y un **root store** (`composables/useRootStore.ts`).
- **No llama HTTP directamente**: es presentacional; el host provee la data (otros MFEs `app-skyin-*` o el shell hacen las llamadas).
- **Modo standalone**: soporta `serve:standalone` para desarrollo aislado con data mock (`src/data`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript (Node ≥16.20) |
| MFE | **single-spa** (`single-spa-vue`, `@skyin/app-skyin-order`) |
| Diseño | Atomic Design (`components/atoms`, icons propios) |
| Estado | root store compartido (`composables/useRootStore.ts`) |
| Build | vue-cli-service (+ modo `standalone`) |

---

## Estructura principal

```
src/
├── main.ts                 # single-spa-vue lifecycles (bootstrap/mount/unmount); forwardea props
├── views/OrderView.vue     # detalle de la orden
├── components/atoms/        # icons (Luggage, Seat, Bag, Wheelchair, Plane, User, Audit, ...)
├── composables/useRootStore.ts  # estado compartido con el host
├── constants/               # additionalServices.js, itineraryDetails.js
├── models/ · types/ · utils/ · data/ (mock standalone) · lang/ · router/
```

---

## Flujo principal

```
1. El shell SkyIn monta el MFE y pasa la orden por props/root store
2. OrderView lee la orden del root store (useRootStore)
3. Renderiza itinerario + pasajeros + servicios adicionales (asiento, equipaje, silla de ruedas)
4. (standalone) usa data mock de src/data para desarrollo aislado
```

---

## Notas especiales

- **Presentacional, no orquestador**: corrige el doc previo ("consulta/gestión de órdenes"); este MFE **muestra** el detalle, no hace las llamadas. La data viene del host.
- **Scope `@skyin`** (no `@skyairline`): familia SkyIn (backoffice interno) — junto con `app-skyin-sidebar`, `app-skyin-notifications`, `app-skyin-routers`, `app-skyin-refunds`, `app-skyin-payout-payroll`.
- **Atomic Design** con set de iconos propio.
