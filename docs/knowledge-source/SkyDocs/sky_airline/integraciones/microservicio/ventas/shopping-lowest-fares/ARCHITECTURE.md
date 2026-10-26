# shopping-lowest-fares
> Version: 1.1.5 | Last updated: 20-10-2026

Responde búsquedas de tarifas bajas para el carrusel y consultas del calendario de disponibilidad. Permite distinguir días disponibles, cobertura observada y frecuencia de operación, y consultar el estado persistido de los barridos que alimentan ese calendario.

---

## Document traceability

- **Generated with**: `sky-document-repository-architecture`
- **Skill version**: `2.2.0`
- **LLM**: `unknown-session-model`
- **Verificación de fuentes**: 20-10-2026; refs remotos leídos sin modificar código de aplicación.

| Fuente | Ref | SHA consultado |
|---|---|---|
| `shopping-lowest-fares` | `main` | [`b8a75961a7adf42035abf8aa0a93f01b3e60f2e0`](https://gitlab.com/sky_airline/integraciones/microservicio/ventas/shopping-lowest-fares/-/tree/b8a75961a7adf42035abf8aa0a93f01b3e60f2e0) |
| `is-flight-selector` | `main` | [`bb405a49f7a4e49b21f14c4f71d46c14d544159e`](https://gitlab.com/sky_airline/frontends/ventas/microfrontends/is-flight-selector/-/tree/bb405a49f7a4e49b21f14c4f71d46c14d544159e) |
| `sws-air-low-fare-search` | `main` | [`9222976aac962a746fda18052f4d4d33b6c4ea09`](https://gitlab.com/sky_airline/integraciones/microservicio/ventas/sws-air-low-fare-search/-/tree/9222976aac962a746fda18052f4d4d33b6c4ea09) |
| `configuration-qa-k8s` | `master` | [`f20c2b1d1b42c2e02fe1be6a767864cc79766da7`](https://gitlab.com/sky_airline/integraciones/configuracion/configuration-qa-k8s/-/tree/f20c2b1d1b42c2e02fe1be6a767864cc79766da7) |

---

## Evidence basis

- **Direct source**: `src/microservice/user-interface/controllers/lowest-fares.controller.ts`, `calendar-read.controller.ts`, `sweep-status.controller.ts` — rutas, scopes y contratos de respuesta.
- **Direct source**: `application-core/calendar-read/calendar-read.interactor.ts`, `infraestructure/persistance/gateways/calendar-read.gateway.ts`, DTOs y `calendar-read.handler.ts` — filtros, cobertura, estados, errores y separación de bases.
- **Direct source**: `user-interface/guards/calendar-auth.guard.ts`, `infraestructure/interceptors/sabre-cache.interceptor.ts`, `AirLowFareSearchClient` — autoridad para bypass, caché, correlación y conteo Sabre.
- **QA runtime/config**: `configuration-qa-k8s/shopping-lowest-fares.yml` y `src/microservice/app.module.ts` — procedencia de flags, tiempos, Mongo e identidad scheduler.
- **Cross-repo evidence**: `is-flight-selector/src/services/shoppingLowestFares.ts` y `sws-air-low-fare-search/src/microservice/user-interface/controllers/search.controller.ts` — caller y receptor inmediato. No se infiere despliegue o QA desde estas fuentes.

---

## Position in the system

- **Called by**: `is-flight-selector` por APIM para la búsqueda de tarifas bajas.
- **I call**: `sws-air-low-fare-search` por HTTP para consultas a Sabre; ATOS mediante `@skyairline/atos-engine` para validar estaciones.
- **Persistence**: escribe/lee caché `lowests`; lee `routeCalendar`, `routeFrequency`, `sweepRuns` desde la base configurada en `SWEEP.MONGO`.
- **Scheduler boundary**: ofrece búsqueda con bypass autorizado y lecturas de proyecciones/estado. No declara un cron ni consumidores RabbitMQ en el código consultado.

---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: `@nestjs/axios` with Axios
- Database: MongoDB via Mongoose ^8.9.5, collection `lowests`
- Auth: global `CalendarAuthGuard`, derivado de `AuthCloudGuard` from `@skyairline/lib-auth`
- Config/bootstrap: `@skyairline/lib-microservice-core`
- External engine: `@skyairline/atos-engine`
- Local port: `PORT` from environment or config server

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `LowestFaresSearchInteractor` | `POST /lowest-fares/v1/search` | Validates origin/destination with ATOS, builds the Sabre low-fare payload, calls `sws-air-low-fare-search`, maps priced itineraries into carousel days and returns `code/message/currency/itineraryParts`. |
| `LowestCacheInteractor` | `SabreCacheInterceptor` around the same endpoint | Builds a cache key from route, date flexibility, passengers, currency and point of sale; stores or refreshes the response in MongoDB. |
| `CalendarReadInteractor.calendar/frequency` | GET calendario/frecuencia | Valida ruta/rango, lee proyecciones y conserva cobertura, antigüedad y moneda. |
| `CalendarReadInteractor.sweeps/sweep` | GET sweeps | Consulta registros de ejecución persistidos; no inicia, reintenta ni recupera barridos. |

---

## HTTP API

**Base path**: `/lowest-fares`.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/lowest-fares/v1/search` | `CalendarAuthGuard`, scope `read:search-low` | Búsqueda de tarifas; modo de barrido con bypass de caché solo para la identidad scheduler configurada. |
| `GET` | `/lowest-fares/v1/calendar` | Scope `read:calendar` | Proyección de días por ruta/POS/rango. |
| `GET` | `/lowest-fares/v1/calendar/frequency` | Scope `read:calendar` | Frecuencia y bitmap mensual del rango. |
| `GET` | `/lowest-fares/v1/sweeps` | Scope `read:sweeps` | Lista `sweepRuns` por inicio descendente. |
| `GET` | `/lowest-fares/v1/sweeps/:sweepId` | Scope `read:sweeps` | Detalle por identificador; 404 si no existe. |

### Request contract

Headers:

| Header | Accepted values | Use |
|--------|-----------------|-----|
| `homemarket` | `CL`, `PE`, `UY`, `OTHERS`, `BR`, `US`, `AR` | Sent to `sws-air-low-fare-search` as `homeMarket`. |
| `pointofsale` | `CL`, `PE`, `OTHERS`, `PR`, `BR`, `US`, `AR` | Part of the cache key. |

Body:

| Field | Type | Notes |
|-------|------|-------|
| `currency` | `CLP`, `USD`, `ARS`, `BRL` | Defaults to `USD` inside the interactor if absent after validation. |
| `passengerCount[]` | `{ ptc, quantity }` | `ptc` accepts `ADT`, `CHD`, `INF`; quantity is 0-9 and zero quantities are filtered before calling SWS. |
| `itineraryParts[]` | `{ origin, destination, departureDate, dateFlexibility }` | Date format is `yyyy-mm-dd`; one item means one-way, two items means return flow. |
| `goingFaresFetched[]` | booking class array | Used to filter duplicate return-day fares by already fetched going fare classes. |
| `brand` | string, optional | Passed through to the SWS low-fare request. |

### Response contract

Returns:

```ts
{
  code: number;
  message: string;
  currency: string;
  itineraryParts: Array<{
    directionInd: "OneWay" | "Return";
    resBookDesigCode: string | null;
    stops: number;
    totalDuration: number;
    origin: string;
    destination: string;
    departureDate: string;
    isAvailable: boolean;
    segments: Array<{ flightNumber, origin, destination, departureDateTime, arrivalDateTime }>;
    pricingInfo: { baseFare, taxes, baseFareWithTaxes, seatsRemaining } | null;
  }>;
}
```

Unavailable days inside the flexibility window are returned as `isAvailable: false`, empty `segments`, `pricingInfo: null` and `resBookDesigCode: null`.

### Contrato de calendario y barridos

`calendar` y `frequency` reciben `origin`, `destination`, `from`, `to` en query y `pointofsale` en headers. Se validan IATA, fechas reales, orden del rango y existencia de aeropuertos en ATOS. `MAX_CALENDAR_DAYS` limita el rango a 180 días inclusivos en el código actual; no proviene de configuración temporal.

- Calendario: `{code,message,origin,destination,range,stalestAt,frequency,coverage,days[]}`. Cada día conserva `operates`, `isAvailable`, `lowestFare`, `seatsRemaining` y `confirmed`; `coverage` es la fracción de fechas confirmadas del rango. `stalestAt` usa la observación confirmada más antigua.
- Frecuencia: `{route,currency,daysOfOperation,weeklyFrequency,label,byMonth[],exceptions,coverage,computedAt}`; la proyección debe cubrir el período solicitado y la misma moneda.
- Sin datos de ruta: 404 `Route calendar not populated yet`. Si la ruta existe pero el rango no contiene días, calendario puede devolver `days: []` y cobertura 0. Frecuencia requiere días y proyección.
- Configuración Mongo inexistente o fallo no tipado: HTTP 500, `code: -2`; la respuesta no se convierte en un calendario vacío exitoso.
- Sweep: identidad, tipo, estado, timestamps/duración, `expected/written/failed`, cobertura y métricas. **`dlqDepth` se devuelve como `run.failed`; no consulta profundidad viva de RabbitMQ.**
- Bypass: `x-cache-bypass: true`, correlación opcional `x-sweep-id`, `x-message-id`, `x-attempt`. Propaga contexto y devuelve `x-sabre-calls` cuando el cliente SWS confirma el conteo; ausencia del header no demuestra cero llamadas.

`CalendarAuthGuard` distingue credenciales inválidas (401) de identidad válida sin scope calendario/sweeps (403). Para bypass exige el nombre de aplicación configurado y ausencia de `sessionData.mail`; un pasajero autenticado no obtiene bypass por añadir el header.

---

## MongoDB database

| Collection | Main fields | Possible states |
|-----------|-------------|----------------|
| `lowests` | `first_origin`, `first_destination`, `first_date_flexibility`, `start_date`, optional second-leg fields, `passengers`, `currency`, `point_of_sale`, `data`, `expires_at`, `max_age`, `stale_while_revalidate` | No explicit business state. Expiration is calculated with `expires_at`; stale serving uses `expires_at + stale_while_revalidate`. |

Indexes are declared on route, dates, passengers, currency and point of sale fields through `@Prop({ index: true })`.

### Proyecciones del calendario

| Collection | Main fields | Possible states |
|---|---|---|
| `routeCalendar` | origin, destination, pointOfSale, currency, flightDate, lastSeenAt, lowestFare, operates, isAvailable, seatsRemaining, confirmed | `confirmed` expresa cobertura observada; disponibilidad y operación se mantienen separadas. |
| `routeFrequency` | ruta/POS/moneda, period, byDow, byMonth, exceptions, coverage, computedAt | Proyección calculada, escogida por período que cubre el rango y `computedAt` descendente. |
| `sweepRuns` | `_id`, sweepType, status, startedAt, finishedAt, expected, written, failed, coverage, daysWritten, gdsCalls, failedRoutes | Estado persistido del barrido; se devuelve sin inferir éxito funcional. |

`MongoCalendarReadGateway` usa el cliente de la conexión Mongoose para abrir la base indicada por `CALENDAR_MONGO.dbName`, separada lógicamente de la caché `lowests`. El timeout **N ms** viene de `CALENDAR_MONGO.timeoutMs`, ambos desde `SWEEP.MONGO`. La ruta/POS filtra datos con comparaciones `$eq`; el detalle de sweep usa `_id` como string. No se añadió aquí un escritor de proyecciones, consumidor RabbitMQ o scheduler.

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `sws-air-low-fare-search` | `CLIENTS.SWS_INTEGRATION_AIR_LOW_FARE_SEARCH.URL` + `.ENDPOINT` | `http://sws-air-low-fare-search-auto-deploy.sws-air-low-fare-search.svc.cluster.local:3000` + `/v1/search` | After ATOS validation and local payload build. It receives `actionType: AdvancedAirShoppingRQ`, `requestType: ADVCAL30`, `serviceTag: H2`, passengers, itinerary parts, alternate date options and optional brand. |
| ATOS station service through `@skyairline/atos-engine` | library-managed configuration | Not explicit in `shopping-lowest-fares.yml` | Called for every origin and destination before the SWS request. If origin or destination is not found, the interactor returns a data response with `code: 400` and no itineraries. |

---

## Feature Flags

| Comportamiento | Fuente en config server / QA YAML | Consumidor |
|---|---|---|
| Habilitar caché de búsqueda | `cache.cache_enabled` → `CACHE.CACHE_ENABLED` | `SabreCacheInterceptor`; el bypass autorizado omite esa caché. |
| TTL de caché **N segundos** | `cache.max_age` → `CACHE.MAX_AGE` | `LowestGateway` y `LowestCacheInteractor`. |
| Ventana stale **N segundos efectivos en el código consultado** | `cache.stale_while_revalidate` → `CACHE.STALE_WHILE_REVALIDATE` | `verifyExpiredTTL` suma el valor multiplicado por 1000 a `expires_at`; ver la divergencia de unidad en Detected problems. |
| Timeout HTTP **N ms** | `http.timeout` → `HTTPCLIENT_TIMEOUT` | `HttpConfiguration`; no es una frecuencia de barrido. |
| Base/proyección Mongo y timeout **N ms** | `SWEEP.MONGO` (objeto o JSON con `dbName`, `timeoutMs`) → `CALENDAR_MONGO` | `readCalendarMongoSettings` y `MongoCalendarReadGateway.database`. |
| Identidad que puede omitir caché | `SWEEP.AUTH.SCHEDULER_APPLICATION_NAME` → `CALENDAR_AUTH.SCHEDULER_APPLICATION_NAME` | `CalendarAuthGuard`. |

La fuente versionada es `configuration-qa-k8s/shopping-lowest-fares.yml` y el mapeo está en `src/microservice/app.module.ts`. Los valores efectivos pueden cambiar por ambiente; el documento conserva claves, unidades y consumidores, no un TTL o timeout fijo. La configuración de calendario ausente/inválida falla en las lecturas de calendario sin volver obligatorio ese bloque para la búsqueda tradicional.

---

## Environment variables

```text
PORT                         # HTTP port
APPLICATION_CONFIG_SERVER    # config server URL for lib-microservice-core
APPLICATION_ENV              # runtime environment
MONGODB_PROTOCOL             # protocol prefix used by PersistenceConfiguration
MONGODB_URI                  # base64-encoded Mongo host/path
MONGODB_USER                 # Mongo user
MONGODB_PASS                 # Mongo password
```

The repo also contains local npm registry configuration for the private Sky package registry.

---

## Main flow

```mermaid
sequenceDiagram
    participant IFS as is-flight-selector
    participant APIM as APIM
    participant SLF as shopping-lowest-fares
    participant ATOS as ATOS engine
    participant SWS as sws-air-low-fare-search
    participant MDB as Mongo lowests

    IFS->>APIM: POST /{lowest-fares}/lowest-fares/v1/search
    APIM->>SLF: POST /lowest-fares/v1/search + homemarket/pointofsale
    SLF->>MDB: Lookup cache key if CACHE.CACHE_ENABLED
    alt cache hit and not expired
        MDB-->>SLF: cached response
        SLF-->>IFS: lowest-fares carousel response
    else cache miss or expired
        SLF->>ATOS: Validate origin and destination stations
        ATOS-->>SLF: station exists / not found
        SLF->>SLF: Build AdvancedAirShoppingRQ ADVCAL30 payload
        SLF->>SWS: POST /v1/search
        SWS-->>SLF: pricedItineraries / warnings / errors
        SLF->>SLF: Pick cheapest fare per day and create unavailable days
        SLF->>MDB: Save or refresh cache document
        SLF-->>IFS: code/message/currency/itineraryParts
    end
```

### Lectura de calendario y estado

```mermaid
sequenceDiagram
    participant C as Cliente autorizado
    participant API as CalendarReadController / SweepStatusController
    participant I as CalendarReadInteractor
    participant ATOS as ATOS
    participant DB as Mongo de SWEEP.MONGO
    C->>API: GET calendar/frequency o sweeps
    API->>I: Query validada y scopes
    opt Calendario o frecuencia
        I->>ATOS: Validar aeropuertos
    end
    I->>DB: Leer routeCalendar / routeFrequency / sweepRuns
    DB-->>I: Proyecciones existentes
    alt Datos suficientes
        I-->>C: Disponibilidad, cobertura o estado persistido
    else Datos ausentes o fallo
        I-->>C: 404 / error tipado / 500
    end
```

La lectura no inicia Sabre ni recalcula proyecciones. El flujo separado `POST /search` puede usarse por un scheduler autorizado con bypass; para ese modo `AirLowFareSearchClient` desactiva sus reintentos locales de timeout y preserva fallos transitorios para que el caller decida el retry. El retry o recovery efectivo del scheduler requiere verificar su propio código y runtime.

---

## Local setup

```bash
npm install
npm run start:dev
npm test
npm run test:e2e
```

Variables and runtime config come from config server / `configuration-qa-k8s/shopping-lowest-fares.yml`. Do not copy secret values from YAML into docs.

---

## Special notes

- **Confirmado**: cliente `is-flight-selector/src/services/shoppingLowestFares.ts` → `POST /lowest-fares/v1/search`; cliente `AirLowFareSearchClient` → controller `SearchController` de SWS, versionado URI `/v1` del bootstrap; calendario lee Mongo mediante el gateway declarado.
- **Inferencia / faltante**: callers desplegados de GET calendario/frecuencia, escritor vigente de las tres proyecciones y scheduler/colas no se prueban por el nombre de sus colecciones. Este documento no equipara los proyectos `shopping-calendar-bl` o `shopping-calendar-job` con el productor del calendario dinámico sin evidencia de sus contratos.
- `sweepRuns.status`, `coverage`, `failed` y `dlqDepth` son campos de la respuesta; ninguno, por separado, demuestra QA PASS, broker vacío o recuperación de trabajo.
- El repo incluye pruebas focalizadas de HTTP, auth, gateway y contratos de búsqueda/calendario. Su presencia o un resultado local no prueban despliegue ni comportamiento compartido de QA.
- Las credenciales Mongo y de SWS se resuelven externamente. El documento registra nombres/configuración sin copiar sus valores.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|---|---|---|---|
| Medium | `dlqDepth` se deriva de `run.failed`, aunque el nombre puede interpretarse como métrica del broker. | `application-core/calendar-read/calendar-read.interactor.ts:mapSweep` | Interpretarlo como contador persistido; requerir una consulta de broker para afirmar profundidad real. |
| Medium | Caché de búsqueda conserva reglas distintas para `max_age` calculado por asientos y `expires_at` basado en configuración. | `infraestructure/persistance/gateways/lowest.gateway.ts:saveLowest` | Verificar la intención del contrato de expiración antes de interpretar TTL por asientos. |
| Medium | La búsqueda usa `date_flexibility` en un filtro que se alimenta desde DTOs con `first_date_flexibility` / `second_date_flexibility`. | `lowest.gateway.ts:findLowest`, `LowestCacheInteractor.parseLowestFaresRequestToSearchDto` | Verificar el hit/miss con la clave emitida antes de modificar el esquema de caché. |
| Medium | `app.module.ts` comenta la ventana stale en minutos, pero `verifyExpiredTTL` multiplica el valor por 1000 y lo interpreta como segundos. | `application-core/cache/use-cases/lowest-cache.interactor.ts:verifyExpiredTTL`, `app.module.ts` | Confirmar la unidad del contrato antes de cambiar configuración o conversión. |
