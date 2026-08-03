# skyin-release-strategy-module
> Versión: 0.0.26 | Última actualización: 07-07-2026

Módulo de **backoffice de estrategia de liberación de gift cards/vouchers** (SKYIN).
Librería Vue 2 embebible que permite definir las estrategias de liberación
(reglas de aprobación), aprobar vouchers/travel vouchers, y administrar el catálogo
de gift cards (tipos, costos, monedas). Es el frontend de `wallet-release-strategy-ms`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): `release-strategy` (`strategy/create`, `strategy/query`), `giftcard`, `giftcard-types`, `giftcard-costs`, `currency` (`currency/query`)
- **Backend**: `wallet-release-strategy-ms` + `wallet-giftcard-ms`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-good-table` |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-release-strategy-module` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── skyin-release-strategy-module.vue
├── views/components/
│   ├── TableStrategy.vue · FiltersStrategy.vue · ViewStrategy.vue
│   ├── VoucherApprovals.vue · TableTravelVoucher.vue
│   ├── NewGiftCard.vue · FiltersGiftCard.vue
├── api/
│   ├── release-strategy.ts · giftcard.ts · giftcard-types.ts
│   ├── giftcard-costs.ts · currency.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Estrategias | Crear/consultar/ver estrategias (`strategy/create`, `strategy/query`) |
| Aprobaciones | Aprobar vouchers/travel vouchers (`VoucherApprovals`) |
| Catálogo gift card | Tipos, costos, monedas, nuevo gift card |

---

## Flujo principal

```
1. El portal SKYIN embebe el módulo
2. TableStrategy → estrategias existentes (release-strategy/query)
3. Operador crea estrategia o aprueba vouchers (VoucherApprovals)
4. api/release-strategy + giftcard → wallet-release-strategy-ms / wallet-giftcard-ms
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend directo de `wallet-release-strategy-ms` (gobernanza de emisión de gift cards/vouchers).
- Herramienta interna (SKYIN).
