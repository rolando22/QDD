# seats-availability
> Versión: 1.34.0 | Última actualización: 23-04-2026

Micro-frontend Vue 3 para la selección interactiva de asientos durante el flujo de venta inicial. Renderiza el mapa de avión, gestiona la selección por segmento y pasajero, bloquea asientos premium, y notifica al shopping cart via eventos.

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
| MFE | single-spa-vue 2.1 |
| Estado | Pinia 2.1 |
| HTTP | Axios 1.5 |
| i18n | vue-i18n 11.2 |
| Crypto | crypto-js 4.2 (datos sensibles) |
| Package name | `@skyairline/seats-mfe` |

---

## Qué hace

1. Llama a la API de Sabre para obtener el mapa de asientos disponibles por segmento
2. Renderiza el avión con su disposición de filas y columnas
3. Gestiona la selección de asientos: uno por pasajero por segmento
4. Bloquea asientos premium (`/v1/shopping/blockedseats/add`)
5. Notifica al shopping cart con el evento `seatsStored`
6. Soporta escenarios de exchange (cambio de vuelo)

---

## Estructura principal

```
src/
├── main.js                     # single-spa + Pinia + Vue Router setup
├── SeatsAvailability.vue       # Root (Suspense wrapper)
├── components/
│   ├── MainApp.vue            # Orquestador principal
│   ├── PlaneComponent.vue     # Mapa visual del avión
│   ├── SectionSeat.vue        # Fila/sección de asientos
│   ├── InterlineCard.vue      # Card para vuelos interline (code-share)
│   ├── PlatinoBanner.vue      # Banner de asientos premium
│   └── SeatMapError.vue / ExchangeErrorPage.vue  # Estados de error
├── stores/
│   └── seats.js               # Pinia store (ver detalle abajo)
├── api/
│   ├── seats-availability/    # POST /v1/shopping/seats/sabre
│   ├── airport-list/          # GET /aeropath/v1/aeropathways
│   ├── brand-products/        # POST /v1/products/brand
│   └── blocked-seats/         # POST /v1/shopping/blockedseats/add
└── utils/
    ├── planeModel.js          # Configuración de mapa por tipo de avión
    └── ga4.js                 # Eventos de analytics
```

---

## APIs consumidas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `{BASE_URI}/v1/shopping/seats/sabre` | Obtener disponibilidad de asientos |
| POST | `{BASE_URI}/v1/shopping/blockedseats/add` | Bloquear asientos premium |
| POST | `{BASE_URI}/v1/products/brand` | Obtener info de productos/marcas |
| GET | `{BASE_URI}/aeropath/v1/aeropathways` | Lista de aeropuertos |

**Auth**: Header `Ocp-Apim-Subscription-Key` (Azure API Management).

---

## Pinia Store (`useSeatsStore`)

```javascript
// Estado principal
seatOperations[]          // Asientos seleccionados: [{segment, passenger, seatCode, price}]
seatToAdd                 // Asiento pendiente de confirmación
selectedSeatsExchange[]   // Estado para flujo exchange
sabreSeats               // Respuesta raw de la API de Sabre
currency                 // Moneda seleccionada
stage                    // 'INITIAL_SALE' | 'EXCHANGE' | ...
registryId               // ID del registro de reserva
isRoundTripComingBack    // Flag para vuelo de regreso

// Acciones
getSeats(request)         // Fetch del mapa de asientos
addSeat(seatOperation)    // Agregar asiento seleccionado
removeSeat()              // Quitar asiento
resetSeats()              // Limpiar selección
addStage(stage)
addRegistryId(id)
addSelectedSeatsInExchange(seats)
```

---

## CustomEvents

| Evento | Cuándo se emite | Payload |
|--------|----------------|---------|
| `seatsStored` | Al guardar la selección final | `{ seatsOperations, registryId, ... }` |
| `updateShoppingCartByFares` | Al montar en etapa INITIAL_SALE | `true` |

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
1. MFE se monta en /seats (desde initial-sale root config)
2. Emite updateShoppingCartByFares → shopping cart se actualiza
3. Llama POST /v1/shopping/seats/sabre → obtiene mapa por segmento
4. Usuario selecciona asiento → addSeat() en store
5. [Opcional] Usuario selecciona asiento premium → POST /blockedseats/add
6. Usuario confirma → emite seatsStored con la selección completa
7. Shopping cart recibe el evento y actualiza el total
8. Router navega a /passenger-detail
```

---

## Notas especiales

- **Vuelos interline**: Si el vuelo es code-share (otra aerolínea operando), se muestra `InterlineCard` en lugar del mapa de asientos.
- **Exchange**: Estado separado en el store para no mezclar con INITIAL_SALE.
- **crypto-js**: Se usa para encriptar datos sensibles del asiento antes de enviar al backend.
- **planeModel.js**: Define la disposición de filas por tipo de avión (A320, B737, etc.) — editar aquí si cambia la flota.

---

## Cómo levantar localmente

```bash
npm install
npm run serve
# http://localhost:8082 (o el puerto configurado)
```

Usar import-map-overrides en el navegador para apuntar `@skyairline/seats-mfe` a localhost.
