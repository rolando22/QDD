# ancillaries-availability
> Versión: 1.39.0 | Última actualización: 23-04-2026

Micro-frontend Vue 3 para la selección de servicios adicionales (equipaje despachado, carry-on, servicios especiales) durante el flujo de venta inicial. Gestiona inventario, precios, descuentos externos, y manejo especial de menores no acompañados (UNN).

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3.2 + Composition API |
| MFE | single-spa-vue |
| Estado | Pinia 2.1 |
| HTTP | Axios 1.6 + async-retry 1.3 |
| i18n | vue-i18n 9.8 |
| Fechas | dayjs + luxon + airport-timezone |
| Utilidades | @vueuse/core 10.4 |
| Package name | `@skyairline/ancillaries-mfe` |

---

## Qué hace

1. Llama a la API de Sabre para obtener servicios disponibles por segmento y pasajero
2. Renderiza opciones de equipaje (piezas, peso) y otros servicios
3. Gestiona la selección y actualiza el shopping cart
4. Integra descuentos externos desde otra API
5. Maneja automáticamente los servicios para menores no acompañados (código `0BH`)
6. Soporta vuelos interline (code-share) con una pantalla diferente

---

## Estructura principal

```
src/
├── main.js                          # single-spa + Pinia + Vue Router setup
├── App.vue                          # Root (Suspense wrapper)
├── pages/
│   ├── LuggagePage.vue             # Página principal de equipaje
│   └── InterlinePage.vue           # Vuelos code-share (otra aerolínea)
├── stores/
│   └── luggages.js                 # Pinia store central (ver detalle abajo)
├── api/
│   ├── services-availability/      # POST /v1/shopping/services
│   ├── brand-products/             # POST /v1/products/brand
│   ├── airport-list/               # GET /aeropath/v1/aeropathways
│   └── discounts-ancillaries/      # POST /v1/shopping/ancillaries/discounts
├── constants/
│   ├── ancillaryType.js           # Tipos de ancillary
│   ├── servicesType.js            # Tipos de servicio
│   └── stageCodes.js              # INITIAL_SALE, EXCHANGE, etc.
└── utils/
    ├── indexingForSabre.js        # Mapeo de índices de segmento a Sabre
    ├── luggageDictionary.js       # Mapeo de códigos de equipaje
    ├── inventory.js               # Gestión de inventario
    └── analitycs.js               # GA4 events
```

---

## APIs consumidas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `{BASE_URI}/v1/shopping/services` | Obtener servicios disponibles (Sabre) |
| POST | `{BASE_URI}/v1/products/brand` | Obtener info de marcas/productos |
| GET | `{BASE_URI}/aeropath/v1/aeropathways` | Lista de aeropuertos |
| POST | `{BASE_URI}/v1/shopping/ancillaries/discounts` | Descuentos externos |

**Auth**: Header `Ocp-Apim-Subscription-Key` (Azure API Management).

**Retry**: `getServices()` usa `async-retry` — reintenta automáticamente para el caso de menores no acompañados (UNN) donde la primera llamada puede fallar.

---

## Pinia Store (`useLuggageStore`)

```javascript
// Estado principal
passengerLuggageData[]          // Equipaje por pasajero
passengerSegmentsData[]         // Segmentos disponibles
selectedLuggages               // Selección actual del usuario
sabreResponse                  // Respuesta raw de Sabre
stage                          // 'INITIAL_SALE' | 'EXCHANGE'
currency                       // Moneda
registryId                     // ID del registro de reserva
request                        // Objeto de request original
language                       // Código de idioma
brands[]                       // Info de marcas premium
airports[]                     // Lista de aeropuertos
infantsQuantity               // Cantidad de infantes
homeMarket                     // Código de mercado
itineraryIndexes {}           // Mapeo de índices de segmento
discounts[]                    // Descuentos externos
errorUnaccompaniedMinor       // Flag error UNN

// Acciones clave
getServices()                  // POST /v1/shopping/services (con retry para UNN)
getBrands()                    // POST /v1/products/brand
getDiscounts()                 // POST /v1/shopping/ancillaries/discounts
addSelectedServices(luggage)   // Agregar al carrito → dispara bagsStored event
addChildPassengers()           // Auto-asignar servicio 0BH para UNN
checkPreviouslyBoughtServices() // Pre-llenar desde booking previo (exchange)
```

---

## CustomEvents

| Evento | Cuándo se emite | Payload |
|--------|----------------|---------|
| `bagsStored` | Al confirmar selección de servicios | `{ selectedBags: [] }` |
| `updateShoppingCartByFares` | Al montar el MFE | `true` |
| `ancillariesDiscounts` | Al cargar descuentos | `{ ... }` |

---

## Variables de entorno

```
VUE_APP_API_MANAGEMENT_URI               # Base URL de la API (Azure APIM)
VUE_APP_API_MANAGEMENT_SUBSCRIPTION_KEY  # Key de suscripción APIM
VUE_APP_EVENT_ENV                        # LOCAL | PROD
VUE_APP_PUBLIC_MARKET_BASE_URL           # URL base mercado público
```

---

## Flujo principal

```
1. MFE se monta en /additional-services
2. Emite updateShoppingCartByFares → shopping cart se actualiza
3. Llama POST /v1/shopping/services → servicios por segmento
   └── Si UNN: reintenta con async-retry
4. Llama POST /v1/shopping/ancillaries/discounts → descuentos
5. [Si UNN] addChildPassengers() → asigna servicio 0BH automáticamente
6. Usuario selecciona equipaje/servicio → addSelectedServices()
   └── Emite bagsStored con selección completa
7. Shopping cart recibe el evento y actualiza el total
8. Router navega a /checkout
```

---

## Notas especiales

- **UNN (Unaccompanied Minor)**: Los menores no acompañados requieren el servicio `0BH` obligatorio. El store lo asigna automáticamente via `addChildPassengers()`. La llamada a Sabre puede fallar en el primer intento — de ahí el `async-retry`.
- **Vuelos interline**: Code-share flights muestran `InterlinePage` — no hay selección de servicios, solo info.
- **Exchange**: En flujo de cambio de vuelo, `checkPreviouslyBoughtServices()` pre-llena los servicios ya comprados.
- **indexingForSabre.js**: Mapea los índices de segmento del carrito a los índices de la respuesta de Sabre — crítico para que los servicios queden asignados al segmento correcto.
- **airport-timezone**: Se usa para calcular tiempos locales de cada escala — no confundir con lógica de negocio.

---

## Cómo levantar localmente

```bash
npm install
npm run serve
# http://localhost:8083 (o el puerto configurado)
```

Usar import-map-overrides para apuntar `@skyairline/ancillaries-mfe` a localhost.
