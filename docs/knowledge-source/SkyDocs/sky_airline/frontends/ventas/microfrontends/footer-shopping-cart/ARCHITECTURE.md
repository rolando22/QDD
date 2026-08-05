# footer-shopping-cart
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microfrontend del **carrito de compra (footer)** del flujo de venta. Es la barra
de resumen del carrito que acompaña al usuario durante la compra: muestra tickets,
servicios (ancillaries), subtotal, impuestos/tasas, descuentos por promocode y el
total. Permite aplicar promocodes y ver el detalle, y se comunica con el resto del
flujo vía CustomEvents.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de ventas (single-spa), como footer persistente del flujo
- **Me comunico**: vía `CustomEvent` / `dispatchEvent` con los demás MFEs del flujo (selección de vuelos, ancillaries, checkout)
- **Estado**: Pinia (carrito compartido)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| Estado | Pinia |
| Utils | `@vueuse/core` |
| UI | `@ant-design/icons-vue` |
| i18n | vue-i18n |
| Package name | `@skyairline/footer-shopping-cart` |

---

## Estructura principal

```
src/
├── components/
│   ├── FooterCart.vue           # barra/resumen principal
│   ├── SectionCart.vue · TicketsCart.vue · AncillariesCart.vue
│   ├── SubTotal.vue · TaxesFeer.vue
│   ├── PromoCode.vue · SectionDiscountByPromocode.vue · ModalDiscount.vue
│   ├── ServicesDetails.vue · MessageContent.vue
├── constants/ · utils/ · lang/
```

---

## Componentes principales

| Componente | Rol |
|-----------|-----|
| `FooterCart` | Barra de resumen del carrito (entrypoint visual) |
| `TicketsCart` / `AncillariesCart` | Detalle de tickets y servicios |
| `SubTotal` / `TaxesFeer` / `SectionCart` | Subtotal, impuestos/tasas, total |
| `PromoCode` / `SectionDiscountByPromocode` / `ModalDiscount` | Aplicación y detalle de descuentos por promocode |

---

## CustomEvents

| Evento | Dirección | Uso |
|--------|-----------|-----|
| `CustomEvent` / `dispatchEvent` | emite/escucha | Sincroniza el estado del carrito con los otros MFEs del flujo (agregar servicios, aplicar promocode, avanzar a checkout) |

---

## Flujo principal

```
1. El shell de ventas monta el MFE como footer del flujo (single-spa)
2. Lee el estado del carrito (Pinia) y escucha eventos de otros MFEs
3. Renderiza tickets, ancillaries, subtotal, impuestos y total
4. Usuario aplica promocode (PromoCode → ModalDiscount)
5. Emite CustomEvent con el carrito actualizado → checkout / otros MFEs
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Usa componentes con nombres del design system (`SubTotal`, `PromoCode`, `ServicesDetails`) — alineado con `designsystem`.
