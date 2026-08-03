# skyin-payments-module
> Versión: 1.5.9 | Última actualización: 07-07-2026

Módulo de **backoffice de pagos** (SKYIN, herramienta interna). Librería Vue 2
embebible que permite a los equipos operar y consultar los pagos: buscar por
reserva, filtrar y listar pagos, ver métodos de pago, generar payment links,
operar el iframe de wallet y exportar reportes. Es una de las piezas del portal
interno "SKYIN" de gestión.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (backoffice interno) que embebe el módulo
- **Llamo a** (vía `api/`): booking, payment-methods, payment-process-link, reportes (`query-report/create`, `sale-channel/query`, `dashboard/report`)
- **Publicado como**: paquete (rollup — `entry.esm.ts`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup — `rollup-plugin-vue`) |
| Estado | Vuex |
| UI | bootstrap-vue + FontAwesome + `vue-good-table` |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/skyin-payments-module` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── skyin-payments-module.vue        # módulo raíz
├── views/components/
│   ├── ReservationSearch.vue · FiltersPayments.vue · TablePayments.vue
│   ├── WalletIframe.vue             # iframe de wallet embebido
│   ├── ModalObject.vue · MessageConfirmation.vue · MainLoader.vue
├── api/
│   ├── booking.ts · payment-methods-requests.ts
│   ├── payment-process-link-requests.ts · report-request.ts · logger.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Búsqueda | Por reserva (`ReservationSearch`) + filtros (`FiltersPayments`) |
| Listado | Tabla de pagos (`TablePayments`, vue-good-table) |
| Métodos de pago | `payment-methods-requests` |
| Payment links | `payment-process-link-requests` + `WalletIframe` |
| Reportes | `report-request` → `query-report/create`, `dashboard/report` |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-payments-module
2. ReservationSearch / FiltersPayments → busca pagos
3. api/booking + payment-methods → carga datos
4. WalletIframe → operar pago; payment-process-link → generar link
5. report-request → exporta reportes (query-report / dashboard)
```

---

## Setup local

```bash
npm install
npm run build      # build de la librería (rollup)
```

---

## Notas especiales

- **Herramienta interna** (backoffice SKYIN), no cara al cliente. Consume los MS de wallet/pagos (`sky-ms-crud-wallet`, payment MS).
- Parte de la familia de módulos `skyin-*` (payments, refund, vouchers, reacomodación, etc.) del portal interno.
