# app-skyin-payout-refund
> Versión: 1.11.0 | Última actualización: 07-07-2026

Microfrontend de **backoffice de devoluciones (payout/refund)**. Es la interfaz
con la que los ejecutivos operan las devoluciones: buscar reembolsos, ver su
detalle, asignarlos a ejecutivos, procesarlos y consultar los asignados. Es el
frontend del motor `payout-refund-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de backoffice MDP (single-spa)
- **Llamo a**: `payout-refund-bl` (vía `payor-refund-bl.request`) y config API (`use-config-api.request`)
- **Backend**: `payout-refund-bl` (ver su `ARCHITECTURE.md`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue |
| Ruteo | vue-router |
| HTTP | Axios |
| Tests | Jest (`@vue/vue3-jest`) |
| Package name | `@skyairline/app-skyin-payout-refund` |

---

## Estructura principal

```
src/
├── views/
│   ├── SearchRefunds.vue        # búsqueda de devoluciones
│   ├── RefundDetail.vue · RefundDetailById.vue   # detalle
│   ├── AssignRefunds.vue · AssignedRefunds.vue   # asignación a ejecutivos
│   └── RefundProcess.vue        # procesamiento
├── api/
│   ├── payor-refund-bl.request.ts   # cliente a payout-refund-bl
│   ├── use-config-api.request.ts    # config
│   └── IBank.ts
├── store/ · components/ · interfaces/ · router/ · utils/ · scss/ · lang/
```

---

## Vistas / capacidades

| Vista | Qué hace |
|-------|----------|
| `SearchRefunds` | Busca devoluciones (filtros) |
| `RefundDetail` / `RefundDetailById` | Detalle de una devolución |
| `AssignRefunds` / `AssignedRefunds` | Asignar devoluciones a ejecutivos / ver asignadas |
| `RefundProcess` | Ejecutar/procesar la devolución |

---

## Flujo principal

```
1. El shell de backoffice monta el MFE (single-spa)
2. SearchRefunds → api/payor-refund-bl.request → payout-refund-bl
3. Ejecutivo abre RefundDetail y/o asigna (AssignRefunds)
4. RefundProcess → dispara la devolución en payout-refund-bl
5. Estado (Pinia) refleja el resultado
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

- Frontend directo del motor `payout-refund-bl`: refleja sus vías de devolución (automático, transfer, travel bank).
- El prefijo `skyin` indica que pertenece al conjunto de MFEs internos (backoffice) de MDP.
