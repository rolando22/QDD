# skyin-voucher-display-module
> Versión: 1.4.5 | Última actualización: 07-07-2026

Módulo de **backoffice de consulta de vouchers** (SKYIN). Librería Vue 2 embebible
que permite buscar y visualizar la información de un travel voucher (estado,
detalle). Es la vista de consulta de vouchers del portal interno.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/voucher.js`): servicios de voucher (`voucher-ms`/`voucher-bl` o `wallet-giftcard-ms`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-voucher-display` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── voucher-module.vue
├── views/components/
│   └── SearchVoucher.vue        # búsqueda de voucher
├── api/
│   └── voucher.js
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Búsqueda | Buscar voucher por criterio (`SearchVoucher`) |
| Visualización | Mostrar estado/detalle del voucher |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-voucher-display
2. SearchVoucher → busca el voucher (api/voucher)
3. Muestra estado/detalle
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Vista de consulta; para gestionar la expiración/emisión se usa `skyin-voucher-expiration`.
- Herramienta interna (SKYIN).
