# app-public-market-is-flight-selector
> Versión: 1.1.19 | Última actualización: 07-07-2026

Microfrontend **selector de vuelos del Mercado Público** (canal corporativo/
licitaciones estatales). Es la variante del selector de vuelos adaptada al flujo
de compras públicas: muestra vuelos y tarifas, y añade la **declaración jurada**
(sworn declaration) requerida por el proceso de compra estatal antes de crear el
registro de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell del Mercado Público (single-spa)
- **Llamo a** (vía `services/`): shopping-lowest-fares (`/v1/search`), fare-quoting (`/v1/search/flight`), brand-products (`/v1/products/brand`), registry-create (`/v1/registry-create`), sworn-declaration (`/v1/sworn-declaration`, `/v1/sworn-declaration-reasons`), util-services-addition
- **Emite**: `CustomEvent('SHOPPING_SEARCH')`, `CustomEvent('checkHasFlights')`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| Utils | `@vueuse/core` |
| i18n | vue-i18n |
| Package name | `@skyairline/is-flight-selector` (variante mercado público, v1.x) |

---

## Estructura principal

```
src/
├── components/
│   ├── CardFlight.vue · RateContainer.vue · RatesPrice.vue
│   ├── SkyItinerary.vue · DrawerComponent.vue · DropdownComponent.vue
│   ├── RadioButton.vue · TextField.vue ...
├── services/
│   ├── shoppingLowestFares.ts · searchFlightFares.ts
│   ├── brandProducts.ts · createRegistry.ts
│   ├── reason_declaration.ts        # razones de la declaración jurada
│   ├── util-services-addition.ts
```

---

## Servicios / endpoints consumidos

| Servicio | Endpoint | Uso |
|----------|----------|-----|
| Lowest fares | `/v1/search` | Tarifas más bajas |
| Fare quoting | `/v1/search/flight` | Búsqueda de vuelos/tarifas |
| Brand products | `/v1/products/brand` | Ramas tarifarias |
| Sworn declaration | `/v1/sworn-declaration`, `/v1/sworn-declaration-reasons` | **Declaración jurada** (requisito compra estatal) |
| Registry create | `/v1/registry-create` | Crea el registro de venta |

---

## CustomEvents

| Evento | Uso |
|--------|-----|
| `SHOPPING_SEARCH` | Propaga la búsqueda de shopping |
| `checkHasFlights` | Informa si hay vuelos disponibles |

---

## Flujo principal

```
1. El shell del Mercado Público monta el MFE (single-spa)
2. shoppingLowestFares + searchFlightFares → vuelos y tarifas
3. brandProducts → ramas tarifarias
4. sworn-declaration-reasons + sworn-declaration → declaración jurada (compra estatal)
5. Usuario elige vuelo → createRegistry (/v1/registry-create)
6. Emite CustomEvent (checkHasFlights / SHOPPING_SEARCH) → shell
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Es una **variante del `is-flight-selector`** de venta retail, adaptada al mercado público: la diferencia clave es la **declaración jurada** obligatoria del proceso de compra estatal.
- Comparte el package name `@skyairline/is-flight-selector` pero es un repo/versión distinta (1.x vs 2.x del retail).
