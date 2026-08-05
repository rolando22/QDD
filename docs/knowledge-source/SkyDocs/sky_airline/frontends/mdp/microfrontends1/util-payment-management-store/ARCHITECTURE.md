# util-payment-management-store
> Versión: (sin semver) | Última actualización: 07-07-2026

**Store compartido del proceso de pago** (MDP). Es un módulo utility single-spa
que expone un store Pinia (`businessStore`) con el estado del flujo de pago:
canal, URLs de éxito/fallo, registry, tokens, medio de pago y montos (giftcards,
wallet, loyalty, vouchers). Permite que los distintos MFEs del proceso de pago
(y del payment link) compartan un mismo estado en runtime.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: los MFEs del proceso de pago (`app-retail-payment-process`, `app-retail-payment-link`, etc.) vía import-map
- **No llama a servicios**: es solo estado compartido (Pinia)
- **Persistencia**: `pinia-plugin-persist` (sobrevive recargas)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Estado | Pinia (+ `pinia-plugin-persist`) + Vuex (compat) |
| Package name | `@skyairline/util-payment-management-store` |

---

## Store: `useGlobalStore('businessStore')`

**Estado (`PaymentProcessState`):**

| Campo | Tipo | Uso |
|-------|------|-----|
| `stage` / `channel` | Enum | Etapa y canal del pago |
| `success_url` / `failed_url` | string | Redirecciones post-pago |
| `registry_id` / `pnr` | string | Reserva/registro asociado |
| `token` / `skyToken` / `public_key` | string | Autenticación / claves |
| `paymentId` | string | Id del pago |
| `type` | `{ paymentName, url }` | Medio de pago seleccionado |
| `payor` | Record | Datos del pagador (payment link) |
| `homeMarket` | string | Mercado |
| `isReadyToRender` | boolean | Flag de render |
| `rootOriginName` | string | Origen (`PAYMENT_LINK`, ...) |
| `amounts` | `{ giftcards, wallet, loyalty, vouchers, total }` | Montos por medio (carrito temporal) |

**Getters:** `isFromPaymentLink` (`rootOriginName === 'PAYMENT_LINK'`).

**Actions:** `initWallet`, `initWalletForPaymentLink`, `reset`, `resetWalletRender`, `setPaymentId`, `setPaymentType`, `savePayorForPaymentLink`, `setAmounts`.

---

## Flujo principal

```
1. Un MFE de pago hace System.import("@skyairline/util-payment-management-store")
2. Usa useGlobalStore('businessStore') para leer/escribir el estado del pago
3. initWallet / setPaymentType / setAmounts durante el checkout
4. El estado (persistido) se comparte entre los MFEs del proceso de pago
5. reset() al terminar/cancelar
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- El store se llama internamente `businessStore` aunque el paquete es `payment-management-store`.
- Contiene un `// TO DO` marcando `amounts` como "carrito temporal a remover luego".
