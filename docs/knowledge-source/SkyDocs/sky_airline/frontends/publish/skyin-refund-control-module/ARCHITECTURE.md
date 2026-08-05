# skyin-refund-control-module
> Versión: 2.1.0 | Última actualización: 07-07-2026

Módulo de **backoffice de control de devoluciones** (SKYIN). Librería Vue 2
embebible con la que operaciones controla y gestiona las devoluciones: panel de
refunds, modal de control (aprobar/ajustar) y alertas de devolución. Es el
frontend de control sobre el motor de refunds.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): `sky-refund`, `sky-refundControl-requests` (`/v1/refund/alert`)
- **Backend**: `payout-refund-bl` / `wallet-refund-bl` (según flujo)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-refund-control` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── refund-control-module.vue
├── views/components/
│   ├── refundPanel.vue           # panel de devoluciones
│   └── ModalControlRefund.vue    # control (aprobar/ajustar)
├── api/
│   ├── sky-refund.ts · sky-refundControl-requests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Panel | Lista/estado de devoluciones (`refundPanel`) |
| Control | Aprobar/ajustar una devolución (`ModalControlRefund`) |
| Alertas | Alertas de devolución (`/v1/refund/alert`) |

---

## Flujo principal

```
1. El portal SKYIN embebe el módulo
2. refundPanel → devoluciones y su estado (sky-refund)
3. ModalControlRefund → operador aprueba/ajusta
4. sky-refundControl-requests → alertas / control
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Complementa a `skyin-refund-display-module` (visualización) — este es el **control** (acciones sobre la devolución).
- Herramienta interna (SKYIN); backend en el dominio de devoluciones (`payout-refund-bl`/`wallet-refund-bl`).
