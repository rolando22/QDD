# is-flight-selector
> Versión: 2.25.0 | Última actualización: 07-07-2026

Microfrontend **selector de vuelos** del flujo de venta (Initial Sale). Muestra
al cliente los vuelos disponibles para su búsqueda, con sus tarifas, bundles y
ramas tarifarias (brands), ofertas de upsell y campañas promocionales. Es la
pantalla donde el pasajero elige el vuelo de ida/vuelta antes de continuar al
checkout. Usa atomic design (atoms/molecules/organisms/templates).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: el shell/root-config de ventas (single-spa); se comunica con `retail-home` y el shopping cart
- **Llamo a** (vía `services/`): shopping-lowest-fares, fare-quoting (search flight), brand-products, banner-campaigns (ButterCMS), registry-create, search-bundles
- **Downstream**: emite `CustomEvent` (`SHOPPING_SEARCH`, `newFlightSearch`, `checkHasFlights`, `banner_alert_*`) hacia el shell y otros MFEs

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + Composition API + TypeScript |
| MFE | single-spa-vue (`vue-cli-plugin-single-spa`) |
| Estado | Pinia |
| Utils | `@vueuse/core` |
| i18n | vue-i18n |
| CMS | ButterCMS (banners/campañas/disclaimers) |
| HTTP | Axios (capa `services/`) |
| Package name | `@skyairline/is-flight-selector` |

---

## Estructura principal

```
src/
├── components/
│   ├── atoms/         # ButtonPrimary, TextField, RadioButton, icons...
│   ├── molecules/     # CardFlight, RatesPrice, BundleCard...
│   ├── organisms/     # CardsFlightSelector, CarouselSelector, AlternativeItineraries...
│   └── templates/     # IsFlightSelector (entrypoint), NoFlightsScreen
├── services/          # clientes HTTP (uno por API)
│   ├── shoppingLowestFares.ts
│   ├── searchFlightFares.ts
│   ├── searchBrand.ts · brandProducts.ts
│   ├── searchBundles.ts
│   ├── getCampaignBanner.ts
│   └── createRegistry.ts
├── stores/            # Pinia (butterCMS, carousel, index) + dto/
├── utils/eventsModules/  # searchListenerEvents, searchDispatchEvents
├── constants/ · types/ · lang/ · scss/ · mocks/
```

---

## Stores (Pinia)

| Store | Contenido |
|-------|-----------|
| `index` | Estado principal del selector (vuelos, tarifas, selección) |
| `butterCMS` | Contenido de campañas/banners/disclaimers desde ButterCMS |
| `carousel` | Estado del carrusel de tarifas/ofertas |

---

## CustomEvents

| Evento | Dirección | Uso |
|--------|-----------|-----|
| `SHOPPING_SEARCH` | emite | Dispara/propaga la búsqueda de shopping |
| `newFlightSearch` | emite | Nueva búsqueda de vuelos |
| `checkHasFlights` | emite | Informa si hay vuelos disponibles |
| `banner_alert_impression` / `banner_alert_close` | emite | Tracking de banners de campaña |

> Listeners y dispatchers centralizados en `utils/eventsModules/searchListenerEvents.ts` y `searchDispatchEvents.ts`.

---

## Dependencias externas (HTTP) — capa `services/`

| Servicio | Endpoint | Config (VUE_APP_*) | Uso |
|----------|----------|--------------------|-----|
| Lowest fares | `/v1/search` | `API_LOWEST_FARES` (+ `LOWEST_FARES_SUSCRIPTION_KEY`) | Tarifas más bajas por fecha |
| Fare quoting / search flight | `/v1/search/flight` | `API_FAREQUOTING` (+ `FAREQUOTING_SUSCRIPTION_KEY`) | Búsqueda de vuelos y tarifas |
| Brand products | `/v1/products/brand` | `API_SKYAIRLINE_BASE_URI` / bundles subscription key | Ramas tarifarias (brands) |
| Search bundles | (bundles) | `API_SKYAIRLINE_BUNDLES_SUBSCRIPTION_KEY` | Bundles de servicios |
| Banner campaigns | `/v1/banner-campaigns/public` | `API_BUTTER_URI` / `BUTTER_KEY` / `BUTTER_PROJECT_ID` | Campañas y banners (ButterCMS) |
| Registry create | `/v1/registry-create` | `API_REGISTRY` (+ `REGISTRY_SUSCRIPTION_KEY`) | Crea el registro de venta al seleccionar vuelo |

---

## Flujo principal

```
1. El shell de ventas monta el MFE (single-spa) tras una búsqueda
2. Escucha SHOPPING_SEARCH / newFlightSearch (searchListenerEvents)
3. services/shoppingLowestFares + searchFlightFares → obtiene vuelos y tarifas
4. services/brandProducts + searchBundles → ramas tarifarias y bundles
5. services/getCampaignBanner (ButterCMS) → banners/campañas
6. Usuario elige vuelo/tarifa (store index)
7. services/createRegistry → crea el registro de venta
8. Emite CustomEvent (checkHasFlights / SHOPPING_SEARCH) → shell / shopping cart
```

---

## Variables de entorno

```
VUE_APP_API_LOWEST_FARES              # tarifas más bajas
VUE_APP_API_FAREQUOTING               # búsqueda de vuelos/tarifas
VUE_APP_API_SKYAIRLINE_BASE_URI       # base brand/bundles
VUE_APP_API_REGISTRY                  # creación de registro de venta
VUE_APP_API_BUTTER_URI                # ButterCMS
VUE_APP_BUTTER_KEY / VUE_APP_BUTTER_PROJECT_ID
VUE_APP_AEROPATH_SUBSCRIPTION_KEY
VUE_APP_*_SUSCRIPTION_KEY             # api keys por servicio (sic: "SUSCRIPTION")
VUE_APP_EVENT_ENV                     # entorno para CustomEvents
VUE_APP_RETAIL_HOME                   # url de retail-home
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Baja | Typo consistente en env vars: `SUSCRIPTION` en vez de `SUBSCRIPTION` | varios `services/*.ts` | Normalizar nombre (con migración de config) |
