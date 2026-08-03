# app-public-market-checkout
> Versión: 1.19.0 | Última actualización: 07-07-2026

Microfrontend de **checkout del Mercado Público** (canal corporativo/licitaciones
estatales). Es el flujo de pago de las compras públicas: arma la orden de compra,
asigna pasajeros, ejecuta el proceso de pago (incluyendo medios como RapiPago) y
muestra el resultado. Registra métricas del flujo para observabilidad del embudo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell del Mercado Público (y también el shell `mmb` lo referencia)
- **Llamo a** (vía `services/`): create-purchase-order, create-order-details (`/v1/order-detail`), assign-passengers (`/v1/public-market/assign-passengers`), payform (`/v1/payform`), flow-metrics (`/v1/flow-metrics`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue + `eslint-plugin-vuejs-accessibility` |
| i18n | vue-i18n |
| Tests | Jest (`@vue/vue3-jest`) |
| Package name | `@skyairline/app-public-market-checkout` |

---

## Estructura principal (67 componentes)

```
src/
├── views/
│   ├── MainPaymentProcess.vue   # proceso de pago principal
│   └── LoadingPayment.vue
├── services/
│   ├── create-purchase-order.ts · create-order-details.ts
│   ├── assign-passengers.ts
│   ├── FormRapiPago.vue         # medio de pago RapiPago
│   ├── audit.types.ts · flow-metrics.types.ts
├── components/  # ~67 componentes de checkout
```

---

## Servicios / endpoints consumidos

| Endpoint | Uso |
|----------|-----|
| `/v1/order-detail` | Detalle de la orden |
| `/v1/public-market/assign-passengers` | Asignación de pasajeros |
| `/v1/payform` | Formulario/proceso de pago |
| `/v1/flow-metrics` | Métricas del embudo de checkout |

---

## Flujo principal

```
1. El shell PM (o mmb) monta el MFE (single-spa)
2. create-purchase-order + create-order-details → arma la orden
3. assign-passengers → asigna pasajeros a la compra
4. MainPaymentProcess → payform (incluye RapiPago u otros medios)
5. flow-metrics → registra métricas del embudo
6. LoadingPayment → resultado del pago
```

---

## Setup local

```bash
npm install
npm run serve
npm run test:unit
```

---

## Notas especiales

- MFE grande (~67 componentes): concentra todo el checkout del mercado público.
- Instrumenta el embudo con `flow-metrics` para observabilidad de conversión.
