# skyin-refund-display-module
> Versión: 1.1.4 | Última actualización: 07-07-2026

Módulo de **backoffice de visualización de devoluciones** (SKYIN). Librería Vue 2
embebible que permite consultar el estado y la información de una devolución
(buscar por criterio y ver el detalle). Es la vista de solo lectura sobre el estado
de refunds — complementa a `skyin-refund-control-module` (que ejecuta acciones).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): microservicios de refund (`index-microservices`), auth (`sky-auth-requests`)
- **Backend**: `payout-refund-bl` / `payout-refund-ms`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-refund-display` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── refund-module.vue
├── views/components/
│   ├── find-refund-status.vue     # búsqueda del estado de la devolución
│   └── refund-information.vue     # detalle de la devolución
├── api/
│   ├── index-microservices.js · index.js
│   ├── sky-auth-requests.ts · sky-auth.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Búsqueda | Estado de la devolución (`find-refund-status`) |
| Detalle | Información de la devolución (`refund-information`) |

---

## Flujo principal

```
1. El portal SKYIN embebe el módulo
2. find-refund-status → busca la devolución (index-microservices)
3. refund-information → muestra el detalle/estado
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Vista de **solo lectura**; para operar (aprobar/ajustar) se usa `skyin-refund-control-module`.
- Herramienta interna (SKYIN).
