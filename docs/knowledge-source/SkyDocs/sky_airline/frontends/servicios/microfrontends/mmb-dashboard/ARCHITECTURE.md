# mmb-dashboard
> Versión: 4.0.1 | Última actualización: 07-07-2026

Microfrontend **dashboard/hub de Manage My Booking (MMB)**. Es la pantalla
principal post-compra desde la que el pasajero administra su reserva: ve el
itinerario y los pasajeros, accede a las gestiones (cambio de vuelo, servicios,
FFN, devoluciones), recibe el comprobante y navega hacia los demás MFEs de MMB.
Es el punto de entrada del área de gestión de reservas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de MMB (single-spa); orquesta la navegación hacia los demás MFEs de MMB (`mmb-exchange`, `mmb-refund`, `mmb-ffn`, etc.)
- **Llamo a** (vía `services/`): aeropathways (`/v1/aeropathways`), brand-products, send-receipt (comprobante), forgotFFN, api-airlines

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue + `@ant-design/icons-vue` |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/mmb-dashboard` |

---

## Estructura principal (40 componentes)

```
src/
├── components/
│   ├── main-header.vue · admin-tabs.vue · admin-flights.vue
│   ├── passenger-admin.vue · passenger-item.vue
│   ├── chat-information.vue · DrawerRedirection.vue
│   └── ... (~40 componentes de gestión)
├── services/
│   ├── api-airlines.js · brandProducts.js
│   ├── send-receipt.js · forgotFFN.js
│   ├── axiosInstance.js · axios-instance.js
├── views/ · utils/ · lang/
```

---

## Servicios consumidos

| Servicio | Endpoint | Uso |
|----------|----------|-----|
| Aeropathways | `/v1/aeropathways` | Itinerario/rutas de la reserva |
| Brand products | (brandProducts) | Ramas tarifarias/servicios |
| Send receipt | (send-receipt / `/v1/emmit`) | Envío/emisión de comprobante |
| Forgot FFN | (forgotFFN) | Recuperación de FFN |

---

## Flujo principal

```
1. El shell MMB monta el dashboard tras recuperar la reserva
2. api-airlines + aeropathways → itinerario y pasajeros
3. admin-tabs / admin-flights → muestra vuelos y gestiones disponibles
4. Usuario navega a un MFE de gestión (cambio, servicios, FFN, devolución) → DrawerRedirection
5. send-receipt → envía comprobante; forgotFFN → recupera FFN
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Es el **hub** de MMB: el resto de MFEs de gestión (`mmb-exchange`, `mmb-refund`, `mmb-ffn`) se alcanzan desde acá.
- MFE grande (~40 componentes) — concentra la UI de administración de la reserva.
