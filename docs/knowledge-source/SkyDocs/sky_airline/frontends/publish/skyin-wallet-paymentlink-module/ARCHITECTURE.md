# skyin-wallet-paymentlink-module
> Versión: 1.1.0 | Última actualización: 07-07-2026

**Módulo/librería de Payment Link del wallet** (`@skyairline/wallet-paymentlink`).
Empaqueta la UI de generación y cobro por link de pago (payment link / charge
link) como un componente reutilizable, publicado como paquete para ser embebido
en el backoffice del wallet. Provee el formulario de creación de links de cobro y
la conexión con la API del wallet/backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el backoffice del wallet (portal MDP) que embebe este módulo
- **Llamo a** (vía `api/`): API del wallet (`wallet-api`) y del wallet backoffice (`wallet-bo`)
- **Publicado como**: paquete npm (`entry.ts` / `entry.esm.ts`, build con rollup)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue (Options API) |
| Empaquetado | Librería (rollup — `rollup-plugin-vue`), entradas `entry.ts` / `entry.esm.ts` |
| Estado | Vuex |
| UI | bootstrap-vue |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/wallet-paymentlink` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts         # entradas del paquete
├── index.ts
├── paymentlink-module.vue          # módulo de payment link
├── chargeslink-module.vue          # módulo de charge link
├── components/
│   └── FormLinkCharge.vue          # formulario de creación de link de cobro
├── api/
│   ├── index.ts · wallet-bo-main.ts
│   └── request/
│       ├── wallet-api.ts           # API del wallet
│       └── wallet-bo.ts            # API del wallet backoffice
```

---

## Módulos exportados

| Módulo | Rol |
|--------|-----|
| `paymentlink-module` | UI de generación/gestión de payment links |
| `chargeslink-module` | UI de charge links (cobros) |
| `FormLinkCharge` | Formulario de creación de link de cobro |

---

## Flujo principal

```
1. El backoffice del wallet importa el módulo (@skyairline/wallet-paymentlink)
2. Renderiza paymentlink-module / chargeslink-module
3. FormLinkCharge → el operador crea un link de cobro
4. api/request/wallet-bo + wallet-api → persiste/genera el link en el wallet
5. Devuelve el link para compartir con el cliente
```

---

## Setup local

```bash
npm install
npm run build      # build de la librería (rollup)
```

---

## Notas especiales

- Es una **librería embebible** (no un MFE single-spa ni una app standalone): se publica como paquete y se importa en el portal de wallet.
- Relacionado con `app-retail-payment-link` / `app-confirmation-payment-link` (cara al cliente); este módulo es la **generación** del link desde backoffice.
