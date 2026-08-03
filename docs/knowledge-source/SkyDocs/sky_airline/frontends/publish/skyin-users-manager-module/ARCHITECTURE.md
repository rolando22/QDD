# skyin-users-manager-module
> Versión: 1.0.13 | Última actualización: 07-07-2026

Módulo de **backoffice de gestión de usuarios del wallet** (SKYIN). Librería Vue 2
embebible para administrar los usuarios de la billetera: buscar/filtrar usuarios,
ver el detalle de sus movimientos, regularizar movimientos, emitir gift cards y
exportar reportes. Es el frontend de `wallet-users-ms` (y relacionados).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): `login-bff`, logs (`logs-api`), skycash (`skycash-api`), users (`/v1/csv`, `/v1/exist-document`, `store/report`)
- **Backend**: `wallet-users-ms`, `wallet-skycash-ms`, `wallet-logs-ms`, `sky-login-bff`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-good-table` |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-users-manager` |

---

## Estructura principal

```
src/lib-components/
├── entry.ts / entry.esm.ts
├── skyin-users-manager-module.vue
├── views/components/
│   ├── TableUsers.vue · FiltersUsers.vue
│   ├── TableMovements.vue · FiltersMovements.vue · MovementDetails.vue
│   ├── ModalRegularize.vue          # regularizar movimiento
│   └── NewGiftCard.vue              # emitir gift card
├── api/
│   ├── login-bff.ts · logs-api.ts · skycash-api.ts · request.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Usuarios | Buscar/filtrar (`TableUsers`, `FiltersUsers`), export CSV (`/v1/csv`) |
| Movimientos | Ver/filtrar/detalle (`TableMovements`, `MovementDetails`) |
| Regularización | Regularizar movimientos (`ModalRegularize`) |
| Gift cards | Emitir gift card (`NewGiftCard`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-users-manager
2. TableUsers / FiltersUsers → busca usuarios (wallet-users-ms)
3. TableMovements → movimientos (wallet-logs-ms / skycash)
4. ModalRegularize → regulariza; NewGiftCard → emite gift card
5. Export CSV / report
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend de `wallet-users-ms`; concentra la operación de usuarios/movimientos del wallet.
- Herramienta interna (SKYIN).
