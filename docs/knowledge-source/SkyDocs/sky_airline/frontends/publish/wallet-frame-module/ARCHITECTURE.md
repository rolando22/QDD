# wallet-frame-module
> Versión: (module) | Última actualización: 07-07-2026

**Módulo de UI de pago del wallet (frame).** Librería Vue embebible que renderiza la
experiencia de checkout/pago del wallet: los formularios y frames de las distintas
pasarelas (Webpay, Worldpay, Travelpay…), el botón de wallet, la info de saldo y
los medios de pago. Es la cara visible del wallet que los MFEs de pago embeben para
cobrar. Es un módulo grande (38 componentes).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: MFEs de pago (`app-retail-payment-process`, `skyin-payments-module`, checkout) que embeben el frame del wallet
- **Llamo a** (vía `api/`): payment, exchange (tasa), voucher — hacia los MS del wallet y las pasarelas

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| Empaquetado | Librería embebible (module) |
| HTTP | Axios |
| Package name | `@skyairline/wallet-frame` (module) |

---

## Estructura principal (38 componentes)

```
src/
├── wallet-frame-module.vue      # módulo raíz
├── components/
│   ├── WalletButton.vue · WalletInfo.vue      # botón y saldo del wallet
│   ├── CustomForm.vue                         # formulario de pago genérico
│   ├── WebpayOldCheckout.vue · WorldpayCheckout.vue · TravelpayCheckout.vue  # frames por pasarela
│   └── ... (~38 componentes de checkout)
├── api/
│   ├── payment.js · exchange.js · voucher.js · index.js
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Botón / saldo | `WalletButton`, `WalletInfo` |
| Checkout por pasarela | `WebpayOldCheckout`, `WorldpayCheckout`, `TravelpayCheckout`, `CustomForm` |
| API | `payment` (pago), `exchange` (tasa de cambio), `voucher` |

---

## Flujo principal

```
1. Un MFE de pago embebe wallet-frame-module
2. WalletButton / WalletInfo → muestra saldo y medios
3. El usuario elige pasarela → WorldpayCheckout / WebpayOldCheckout / ...
4. api/payment + exchange → procesa el pago (MS de wallet + pasarela)
5. Devuelve el resultado al MFE contenedor
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- **UI transversal de pago del wallet**: concentra los frames/formularios de todas las pasarelas en un solo módulo embebible.
- Un cambio acá impacta el checkout de múltiples canales — versionar con cuidado.
