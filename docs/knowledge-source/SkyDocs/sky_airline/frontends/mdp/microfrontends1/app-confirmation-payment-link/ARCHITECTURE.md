# app-confirmation-payment-link
> Versión: 1.1.4 | Última actualización: 07-07-2026

Microfrontend de **confirmación de pago por Payment Link**. Es la pantalla final
que ve el cliente tras pagar mediante un link de pago (payment link): muestra el
resultado de la transacción (éxito/fallo) y el detalle de la confirmación,
consultando el estado del pago al wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: el flujo de Payment Link (single-spa)
- **Llamo a** (vía `api/`): wallet (`api-wallet.request`) para consultar el estado/confirmación del pago
- **Relacionado**: `app-retail-payment-link` (inicia el pago), `util-payment-management-store` (estado del proceso de pago)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue |
| HTTP | Axios |
| Tests | Jest (`@vue/vue3-jest`) |
| Package name | `@skyairline/app-retail-confirmation-payment-link` |

---

## Estructura principal

```
src/
├── views/
│   └── SkyConfirmationPaymentLink.vue   # pantalla de confirmación
├── api/
│   └── api-wallet.request.ts            # estado/confirmación del pago (wallet)
├── components/ · data/ · constants/ · interfaces/ · utils/ · scss/
```

---

## Flujo principal

```
1. Tras pagar el payment link, el flujo monta este MFE (single-spa)
2. api-wallet.request → consulta el estado del pago en el wallet
3. SkyConfirmationPaymentLink renderiza éxito/fallo + detalle
4. Muestra al cliente la confirmación final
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

- El package name es `@skyairline/app-retail-confirmation-payment-link` (con prefijo `retail`), aunque el repo se llama `app-confirmation-payment-link`.
- Es la última etapa del flujo de Payment Link; complementa a `app-retail-payment-link`.
