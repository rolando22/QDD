# skyin-voucher-expiration
> Versión: 1.1.0 | Última actualización: 07-07-2026

Módulo de **backoffice de expiración/emisión de travel vouchers** (SKYIN). Librería
Vue 2 embebible (`@skyairline/expire-emit-tv`) con la que operaciones gestiona la
expiración de travel vouchers y su re-emisión. Es la herramienta interna para el
ciclo de vida (vencimiento) de los vouchers de viaje.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/expire_emit_tv.js`): servicios de vouchers/gift cards (expiración y emisión de travel vouchers)
- **Backend**: `wallet-giftcard-ms` (jobs de expiración) / servicios de voucher

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-good-table` |
| i18n | vue-i18n |
| Package name | `@skyairline/expire-emit-tv` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── expire-emit-tv-module.vue
├── views/components/
│   └── ExpireEmitTv.vue          # gestión de expiración/emisión
├── api/
│   └── expire_emit_tv.js
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Expiración | Gestiona el vencimiento de travel vouchers |
| Emisión | Re-emisión de travel vouchers (`ExpireEmitTv`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/expire-emit-tv
2. ExpireEmitTv → lista/gestiona vouchers por vencimiento
3. api/expire_emit_tv → expira/re-emite travel vouchers
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- El nombre del paquete (`expire-emit-tv`) difiere del repo (`skyin-voucher-expiration`); "tv" = travel voucher.
- Complementa a `wallet-giftcard-ms` (`expire-giftcards-job`) y a `skyin-voucher-display-module` (consulta).
- Herramienta interna (SKYIN).
