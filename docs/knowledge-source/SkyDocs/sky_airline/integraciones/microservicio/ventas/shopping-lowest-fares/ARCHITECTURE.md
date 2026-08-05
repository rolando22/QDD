# shopping-lowest-fares
> Version: 1.1.4 | Last updated: 21-06-2026

Calcula el carrusel de tarifas mas bajas para la busqueda de vuelos de venta.
Recibe origen, destino, fechas flexibles, pasajeros y moneda; valida estaciones,
consulta a Sabre por medio de `sws-air-low-fare-search`, normaliza la respuesta
para el frontend y puede cachear el resultado por combinacion de busqueda.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `is-flight-selector` through APIM, calling `POST /lowest-fares/v1/search` from the flight carousel service.
- **I call**: `sws-air-low-fare-search` over HTTP, `POST /v1/search`, to execute the Sabre low-fare search.
- **I call**: ATOS station validation through `@skyairline/atos-engine`, once for each origin and destination in the request.
- **Persistence**: MongoDB collection `lowests`, used as an optional cache when `CACHE.CACHE_ENABLED` is enabled.

This repo is a sales BL for the low-fares carousel. It does not own shopping state; it transforms frontend search criteria into the Sabre low-fare request, returns the cheapest itinerary per day, and fills unavailable dates inside the requested flexibility window.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: `@nestjs/axios` with Axios
- Database: MongoDB via Mongoose 8.7.0, collection `lowests`
- Auth: global `AuthCloudGuard` from `@skyairline/lib-auth`
- Config/bootstrap: `@skyairline/lib-microservice-core`
- External engine: `@skyairline/atos-engine`
- Local port: `PORT` from environment or config server

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `LowestFaresSearchInteractor` | `POST /lowest-fares/v1/search` | Validates origin/destination with ATOS, builds the Sabre low-fare payload, calls `sws-air-low-fare-search`, maps priced itineraries into carousel days and returns `code/message/currency/itineraryParts`. |
| `LowestCacheInteractor` | `SabreCacheInterceptor` around the same endpoint | Builds a cache key from route, date flexibility, passengers, currency and point of sale; stores or refreshes the response in MongoDB. |

---

## HTTP API

**Base path**: `/lowest-fares`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/lowest-fares/v1/search` | Global `AuthCloudGuard`; scope decorator `read:search-low` is imported/commented and not active | Searches low fares for one-way or round-trip itinerary parts, using `homemarket` and `pointofsale` request headers. |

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

---

## MongoDB database

| Collection | Main fields | Possible states |
|-----------|-------------|----------------|
| `lowests` | `first_origin`, `first_destination`, `first_date_flexibility`, `start_date`, optional second-leg fields, `passengers`, `currency`, `point_of_sale`, `data`, `expires_at`, `max_age`, `stale_while_revalidate` | No explicit business state. Expiration is calculated with `expires_at`; stale serving uses `expires_at + stale_while_revalidate`. |

Indexes are declared on route, dates, passengers, currency and point of sale fields through `@Prop({ index: true })`.

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `sws-air-low-fare-search` | `CLIENTS.SWS_INTEGRATION_AIR_LOW_FARE_SEARCH.URL` + `.ENDPOINT` | `http://sws-air-low-fare-search-auto-deploy.sws-air-low-fare-search.svc.cluster.local:3000` + `/v1/search` | After ATOS validation and local payload build. It receives `actionType: AdvancedAirShoppingRQ`, `requestType: ADVCAL30`, `serviceTag: H2`, passengers, itinerary parts, alternate date options and optional brand. |
| ATOS station service through `@skyairline/atos-engine` | library-managed configuration | Not explicit in `shopping-lowest-fares.yml` | Called for every origin and destination before the SWS request. If origin or destination is not found, the interactor returns a data response with `code: 400` and no itineraries. |

Related QA config keys read without copying secret values:

```text
http.timeout
http.maxRedirects
client.sws-integration-air-low-fare-search.uri
client.sws-integration-air-low-fare-search.endpoint
client.sws-integration-air-low-fare-search.x_api_key
client.sws-integration-air-low-fare-search.authorization
cache.cache_enabled
cache.max_age
cache.stale_while_revalidate
cache.database.uri
cache.database.user
cache.database.pass
```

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

---

## Caller evidence

`is-flight-selector` builds the APIM URL with `VUE_APP_API_SKYAIRLINE_BASE_URI`, `VUE_APP_API_LOWEST_FARES` and `/lowest-fares/v1/search`. It sends `homemarket`, `pointOfSale`, `channel: WEB`, optional token, `Ocp-Apim-Subscription-Key`, passenger counts, itinerary parts, currency and `goingFaresFetched`. The result feeds the Pinia carousel store and dispatches `shoppingLowestFaresService`.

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

- The README is still the GitLab scaffold. The useful business description comes from code, changelog, QA config and caller evidence.
- The package has `kafkajs` transitively or by detection signal, but no Kafka/RabbitMQ publisher or consumer was found in `src`. Runtime behavior is HTTP + Mongo cache.
- `cache.cache_enabled` is `false` in QA YAML at the time of this run. The Mongo cache code is still wired and will execute if that flag is enabled.
- The SWS client treats `NO FLIGHT SCHEDULES FOR LEG` as an empty successful SWS response only when the downstream error shape is `errors: ["NO FLIGHT SCHEDULES FOR LEG"]`.
- `sws-air-low-fares-search` in the original backlog appears to correspond to runtime repo/service spelling `sws-air-low-fare-search` (singular `fare`) in QA config and Sky skill discovery references. This run did not mark that repo analyzed.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | Secret-like values are tracked locally in `.env.local`, and `.npmrc` is tracked with private registry token material. | `.env.local`, `.npmrc` | Rotate affected secrets/tokens if these files were committed remotely; keep only placeholders or local ignored files. |
| High | QA config contains API key, authorization and Mongo credentials. They were not copied into this document, but the config surface is sensitive. | `configuration-qa-k8s/shopping-lowest-fares.yml` | Store sensitive values in the secret manager/K8s secret path and keep YAML docs/config free of literal credentials. |
| Medium | The endpoint has a global `AuthCloudGuard`, but the specific `@Scopes("read:search-low")` guard is commented. | `src/microservice/user-interface/controllers/lowest-fares.controller.ts:31` | Confirm whether APIM/global auth is enough; otherwise restore the route-level scope. |
| Medium | Cache query uses `date_flexibility`, but `parseLowestFaresRequestToSearchDto()` fills `first_date_flexibility` / `second_date_flexibility`; the query may not match that field consistently. | `src/microservice/infraestructure/persistance/gateways/lowest.gateway.ts:114` | Align cache key fields with the schema and parser to avoid duplicate or missed cache hits. |
| Medium | `saveLowest()` computes `resultTTL = max_age * seatsNumber` but `expires_at` uses only `CACHE.MAX_AGE * 1000`, not `resultTTL`; stale behavior may not match the intended seat-sensitive TTL. | `src/microservice/infraestructure/persistance/gateways/lowest.gateway.ts:28-39` | Use one TTL rule consistently, or document why `max_age` and `expires_at` intentionally differ. |
| Medium | `getTodaySeatsAvailableNumber()` returns `30` on any parsing error, inflating cache TTL when the response shape is unexpected. | `src/microservice/application-core/cache/use-cases/lowest-cache.interactor.ts` | Return a conservative fallback or log enough context to diagnose malformed responses. |
| Low | Client logs include downstream URL/endpoint and cache logs include full cache keys. | `AirLowFareSearchClient`, `SabreCacheInterceptor` | Keep operational logs, but avoid exposing sensitive route/search details if logs are broadly accessible. |
| Low | The e2e test still expects `GET /` => `Hello World!`, but the service only exposes the low-fares controller plus library health checks. | `acceptance-test/app.e2e-spec.ts` | Replace scaffold e2e coverage with `POST /lowest-fares/v1/search` and healthcheck expectations. |
