# sky-wallet-lib
> Versión: 0.0.75 | Última actualización: 07-07-2026

**Librería de UI del wallet** (`@skyairline/sky-wallet-lib`). Módulo Vue embebible
(rollup) que expone el componente de wallet —saldo, gift cards, movimientos— para
que las apps lo integren. Encapsula los clientes a los MS de wallet y la lógica de
normalización de datos, ofreciendo un `sky-wallet-module` listo para montar.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: apps/portales que integran el wallet (retail, corporativo)
- **Llamo a** (vía `api/`): `wallet-ms` (`client-wallet-ms`), `user-wallet-ms` (`client-user-wallet-ms`), `giftcard-ms` (`client-giftcard-ms`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| Empaquetado | Librería (rollup + typescript2) |
| Estado | Vuex |
| UI | ant-design-vue |
| i18n | vue-i18n |
| Package name | `@skyairline/sky-wallet-lib` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts
├── lib-components/
│   ├── index.ts · sky-wallet-module.vue     # componente raíz del wallet
│   ├── api/
│   │   ├── client-wallet-ms.ts · client-user-wallet-ms.ts · client-giftcard-ms.ts
│   ├── schema/  (denormalize, types)         # normalización de datos
│   └── lang/
```

---

## Capacidades

| Área | Backend |
|------|---------|
| Saldo / movimientos | `wallet-ms` / `user-wallet-ms` |
| Gift cards | `giftcard-ms` |
| Normalización | `schema/denormalize` (adapta la respuesta de los MS) |

---

## Flujo principal

```
1. Una app importa @skyairline/sky-wallet-lib
2. Monta sky-wallet-module
3. api/client-*-ms → consulta saldo, gift cards, movimientos
4. schema/denormalize → normaliza y renderiza el wallet
```

---

## Setup local

```bash
npm install
npm run build      # rollup
```

---

## Notas especiales

- Librería de **UI del wallet** reutilizable; complementa a `wallet-frame-module` (checkout/pago) con la vista de **saldo/gestión**.
- Encapsula la normalización de datos de los MS de wallet (`schema/`).
