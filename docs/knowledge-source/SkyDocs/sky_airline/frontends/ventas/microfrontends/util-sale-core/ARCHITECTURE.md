# util-sale-core
> Version: 1.3.0 | Ultima actualizacion: 10-05-2026

Util compartido de venta retail/MMB que publica componentes y helpers browser para dos casos: el pop-up de salida con contenido ButterCMS y el monto local en soles para home market Peru. El paquete convive con nombres historicos de `util-shopping-cart`, pero el checkout y el bundle actual se publican como `@skyairline/util-sale-core`.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `is-flight-selector`, `seats-availability`, `ancillaries-availability`, `app-retail-payment-process` y `mmb` por import map/SystemJS como `@skyairline/util-sale-core`.
- **Tambien aparezco como alias historico**: `util-shopping-cart` en README, Sonar y types generados; ese alias no representa todo el codigo actual, pero explica por que el pendiente de memoria `util-shopping-cart` resuelve a este checkout.
- **Llamo a**: `exchange-rate` via HTTP `GET /v1/currencies/conversion?currencyFrom=USD&currencyTo=PEN`.
- **Dependo de**: `@sky/util-butter-cms` para cargar contenido `exit-pop-up` y `@skyairline/designsystem` para renderizar el modal.
- **Downstream de mi**: MFEs que muestran precios locales o el pop-up de abandono usan mis exports browser; no publico eventos ni persisto datos server-side.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Framework | Vue 3.4 + Composition API |
| Publicacion | single-spa/SystemJS con `webpack-config-single-spa-ts` |
| HTTP | Axios 1.9 |
| Estado local | `localStorage` y `sessionStorage` |
| UI | `@skyairline/designsystem`, `vue-use-css`, `v-idle` |
| Package name | `@skyairline/util-sale-core` |
| Alias historico | `util-shopping-cart` por README/Sonar/types |

---

## Capacidades principales

| Export | Rol real | Consumidores observados |
|--------|----------|-------------------------|
| `ExitModal` | Modal de salida de venta que consulta ButterCMS, evalua ruta/home market y agrega promo code/UTM antes de redirigir. | `is-flight-selector` lo monta dentro de `CardsFlightSelector` cuando aplica la regla de pop-up. |
| `getLocalAmount(usd)` | Convierte un monto USD a formato `S/ ...` si la URL indica home market Peru. Usa tasa guardada en `localStorage` o fallback local. | `is-flight-selector`, `seats-availability`, `ancillaries-availability`, `app-retail-payment-process`. |
| `setLocalAmount()` | Inicializa/actualiza la tasa USD -> PEN consultando `exchange-rate`. | Exportado para hosts que quieran precargar la tasa antes de renderizar precios. |
| Constantes `SEARCH_FLIGHT`, `SELECT_FLIGHT`, `DESELECT_FLIGHT`, `SHOPPING_LOWEST_FARES` | Contrato compartido de eventos browser de venta. | Reutilizado por `is-flight-selector` y por el propio `ExitModal`. |
| `SEARCH_FLIGHT_VALUES` | Namespace de `localStorage` donde se espera encontrar origen/destino/pasajeros. | `ExitModal` lo lee para decidir si la ruta califica para pop-up. |

---

## Flujo principal: pop-up de salida

```mermaid
sequenceDiagram
    participant FlightBox as is-flight-selector
    participant Util as util-sale-core ExitModal
    participant Butter as util-butter-cms
    participant Browser as sessionStorage/localStorage

    FlightBox->>Util: Monta <ExitModal /> si popUpdRules aplica
    Util->>Butter: getPageGlobal({ name: APP_BUTTER_PAGE })
    Butter-->>Util: Contenido exit_pop_up_<homeMarket>
    Util->>Browser: Lee searchFlightValues y estado exitPop
    Browser-->>Util: Origen, destino, promoCode, estado CREATED/CLOSED
    Util->>Util: Valida ruta, OW/RT y timeout idle
    Util-->>FlightBox: Muestra modal o deja redireccion normal
    Util->>Browser: Marca exitPop=CLOSED al cerrar/usar promo
```

La regla de negocio es browser-side: el modal solo intenta aparecer si existe busqueda de vuelo, la ruta `origin-destination` esta configurada en ButterCMS, no hay `promoCode` previo y `sessionStorage.exitPop` sigue en `CREATED`. El evento `selectflight` limpia ese estado cuando el usuario ya selecciono el tramo correspondiente.

---

## Flujo principal: monto local Peru

```mermaid
sequenceDiagram
    participant MFE as MFE consumidor
    participant Util as util-sale-core
    participant Storage as localStorage
    participant FX as exchange-rate

    MFE->>Util: setLocalAmount() opcional
    Util->>Storage: Lee localExchangeData
    Util->>FX: GET /v1/currencies/conversion USD->PEN
    FX-->>Util: exchangeRate y fecha
    Util->>Storage: Guarda localExchangeData
    MFE->>Util: getLocalAmount(montoUSD)
    Util-->>MFE: "S/ n,nn" si URL homeMarket=peru
```

El helper `getLocalAmount` es sincronico y no dispara HTTP; solo formatea con la tasa guardada o con el fallback local. La precarga real debe hacerla un host llamando `setLocalAmount`.

---

## Configuracion y valores reales

No hay YAML propio en `configuration-qa-k8s` para este frontend. La configuracion efectiva viene de `.env.<ambiente>` y del import map del root-config.

| Config key | Valor QA observado | Uso |
|------------|--------------------|-----|
| `APP_BUTTER_PAGE` | `exit-pop-up` | Pagina global de ButterCMS consultada por `ExitModal`. |
| `VUE_APP_API_EXCHANGE_BASE_URI` | `https://dev-api.skyairline.com/exchange-rate` | Base URL del servicio `exchange-rate` en QA. |
| `VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY` | Valor APIM en `.env.qa` | Header `Ocp-Apim-Subscription-Key` hacia `exchange-rate`. |
| `APP_UTM_HM_CL/AR/PE/OT/US/BR` | Query strings UTM por home market | Se concatenan a `window.parent.location.href` junto con `promoCode`. |
| Import map MMB | `https://util-sale-core-qa.skyairline.com/skyairline-util-sale-core.js` | Publicacion runtime de `@skyairline/util-sale-core`. |

---

## Callers y uso observado

| Caller | Uso de `util-sale-core` | Evidencia funcional |
|--------|--------------------------|---------------------|
| `is-flight-selector` | Monta `ExitModal`, consume `getLocalAmount` en precios de tarifa y comparte constantes de eventos. | `CardsFlightSelector.vue`, `RatesPrice.vue`, listeners/dispatchers de bus browser. |
| `seats-availability` | Usa `getLocalAmount` para mostrar rangos y precios de asientos en soles durante `INITIAL_SALE`. | `MainApp.vue`, `PlaneComponent.vue`. |
| `ancillaries-availability` | Usa `getLocalAmount` en cards/drawer de ancillaries; mantiene ademas dependencia separada con `@skyairline/util-shopping-cart`. | `BodyComponent.vue`, `AncillariesCustomDrawer.vue`, `InterlinePage.vue`. |
| `app-retail-payment-process` | Usa `getLocalAmount(paymentAmount)` para decidir si muestra alerta/monto local en cabecera de metodos de pago. | `PaymentMethodsHeader.vue`. |
| `mmb` | Declara `@skyairline/util-sale-core` y `@skyairline/util-shopping-cart` como imports separados. | `mmb/importmap.json`. |

---

## Notas especiales y problemas detectados

- **Nombre partido**: el README y Sonar dicen `util-shopping-cart`, `package.json` dice `@skyairline/util-sale-core`, el remote actual apunta a `util-sale-core.git` y los types salen como `skyairline-util-shopping-cart.d.ts`. Documentar ambos nombres evita reanalizar el mismo checkout.
- **Fallback de tasa hardcodeado**: `MOCK_DATA` fija USD -> PEN en `3.68` con fecha `2025-05-17`. Si `setLocalAmount` no corre o falla el servicio, `getLocalAmount` puede mostrar una tasa vieja.
- **Comparacion de fecha fragil**: `setLocalAmount` evita refrescar cuando la fecha guardada coincide con `yesterdayStr()`, no con el dia actual; conviene revisar si la API devuelve tasa del dia anterior por contrato o si quedo invertido.
- **Contenido ButterCMS sin guardas profundas**: `ExitModal` asume `response.fields[exit_pop_up_<hm>]` y `routes.split(',')`. Un cambio de contenido puede romper el modal y solo quedar en `console.log`.
- **UTM por concatenacion directa**: `handlePromoCode` agrega el UTM a `window.parent.location.href` sin validar si la URL ya tiene `?`/`&` o si `promoCode` viene vacio.
- **Secrets/client keys en frontend**: las `.env.*` contienen subscription keys APIM que terminan expuestas en el bundle.

---

## Archivos clave leidos

- `README.md`
- `package.json`
- `webpack.config.js`
- `.env.qa`, `.env.tsts`, `.env.stage`, `.env.production`
- `src/skyairline-util-sale-core.ts`
- `src/views/components/exit-modal/index.vue`
- `src/exchange-rate-util/local-amount.ts`
- `src/services/exchangeRate.ts`
- `src/constants/*.ts`
- Callers: `is-flight-selector`, `seats-availability`, `ancillaries-availability`, `app-retail-payment-process`, `mmb`
