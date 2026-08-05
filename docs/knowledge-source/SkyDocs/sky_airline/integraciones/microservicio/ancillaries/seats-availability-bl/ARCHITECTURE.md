# seats-availability-bl
> Version: 2.1.1 | Last updated: 23-06-2026

Servicio backend que prepara la disponibilidad de asientos para venta inicial, MMB y exchange.
No consulta Sabre directamente: llama a `seats-availability-ms`, normaliza precios/asientos por moneda y tipo de avion, guarda un resumen por hash para validaciones posteriores y aplica bloqueos operativos de asientos desde Mongo.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `seats-availability` MFE (HTTP `POST /v1/shopping/seats/sabre` and `POST /v1/shopping/blockedseats/add`), `initial-sale-registry-management` (HTTP `GET /v1/shopping/seats/sabre/byHash`), `registry-ancillaries-bl` (HTTP `GET /v1/shopping/seats/sabre/byHash`).
- **I call**: `seats-availability-ms` (HTTP seat inventory for initial sale, MMB and exchange), `is-cms-app` feature flags API (HTTP flag `enable_cabina_plus`).
- **I store**: Mongo collections for reusable seat-map hashes and operationally blocked seat selections.

---

## Stack

| Area | Technology |
|------|------------|
| Runtime | Node 18 |
| Framework | NestJS 9.4 |
| HTTP | `@nestjs/axios`, REST controllers |
| Auth | `AuthCloudGuard` registered globally through `APP_GUARD` |
| Tracing | `TraceHttpInterceptor` from `@skyairline/lib-microservice-core` |
| Config | `MicroserviceCore.startConfiguration('seats-availability-bl')` plus `configuration-qa-k8s/seats-availability-bl-qa.yml` |
| Database | MongoDB through Mongoose |
| Tests | Jest with unit specs for controller, interactors, clients and gateways |

No RabbitMQ publishers/subscribers were found in source. `repo-detect` reported Kafka because `@nestjs/microservices`/dependency metadata exists, but no Kafka business handler is registered in this repo.

---

## HTTP API

| Method | Path | Handler | Purpose |
|--------|------|---------|---------|
| `POST` | `/v1/shopping/seats/sabre` | `getSabreSeatsAvailability` | Main seat-map lookup. Supports `INITIAL_SALE`, `MANAGE_MY_BOOKING` and `EXCHANGE` branches based on `context.stage`. |
| `GET` | `/v1/shopping/seats/sabre/byHash?hashID=...` | `getSeatsByHash` | Returns the persisted normalized seat summary for downstream validation/registry flows. |
| `POST` | `/v1/shopping/blockedseats/add` | `getBlockedSeats` | Persists selected/blocked seat records used to hide seats once operational thresholds are met. |

`@Scopes('write:seats')` is commented on the main `POST /v1/shopping/seats/sabre` route. The global `AuthCloudGuard` still exists, but route-level scope enforcement is not active in code.

---

## Main Flow

```mermaid
sequenceDiagram
    participant MFE as seats-availability MFE
    participant BL as seats-availability-bl
    participant MS as seats-availability-ms
    participant CMS as is-cms-app feature flags
    participant Mongo as MongoDB

    MFE->>BL: POST /v1/shopping/seats/sabre
    BL->>BL: Normalize passenger names and stage-specific request
    BL->>MS: POST/GET seat inventory endpoint by stage
    MS-->>BL: InventorySeatsResponse
    BL->>BL: Filter prices by requested currency
    BL->>Mongo: Read blocked seats by segment/flight
    BL->>CMS: GET enable_cabina_plus per segment/home market
    BL->>BL: Classify rows and mark crew/blocked seats
    BL->>Mongo: Persist hashID + compact seat summary
    BL-->>MFE: hashID + enriched seat map
```

Stage behavior:

| Stage | Downstream call | Local transformation |
|-------|-----------------|----------------------|
| `INITIAL_SALE` | `seats-availability-ms` `POST /v2/shopping/seats/sabre/dc` | Removes unsupported passenger name characters before calling MS, restores original names afterward, requests price ranges/options, filters prices by currency and persists a hash. |
| `MANAGE_MY_BOOKING` | `seats-availability-ms` `GET /v1/shopping/seats/sabre/dc/mto?pnr=...` | Uses PNR only and returns downstream response through the same response builder. |
| `EXCHANGE` | `seats-availability-ms` `GET /v1/shopping/seats/sabre/dc/exchange?sessionID=...` | Keeps only segments matching `exchangePreviouslyPurchasedSeats`, sets returned seat prices to zero for matching currency, then persists the hash. |

---

## Use Cases

| Use case | Invoked by | What it does |
|----------|------------|--------------|
| `SeatsAvailabilityInteractor.execute` | `POST /v1/shopping/seats/sabre` | Selects the stage branch, calls `seats-availability-ms`, filters seat prices by currency, enriches seat rows with commercial group labels, applies operational blocking, persists a compact hash response, and returns `hashID` plus the enriched seat map. |
| `SeatsAvailabilityByHashInteractor.execute` | `GET /v1/shopping/seats/sabre/byHash` | Reads the stored compact seat summary by `hashID`; returns `bundle not found` when Mongo has no record. |
| `BlockedSeatsInteractor.execute` | `POST /v1/shopping/blockedseats/add` | Inserts selected blocked-seat records into Mongo for later availability suppression. |

Seat grouping is code-owned in `SEAT_DEFINITIONS` for A320, A321 and XLR. It classifies rows as `Cabina Plus`, `Primera Fila`, `Extra Espacio`, `Salida Rapida`, `Más Adelante` or `Asiento Estándar`; `enable_cabina_plus` from the CMS feature flag changes the first rows from the legacy labels to `Cabina Plus`.

---

## HTTP Dependencies

| Service | Config keys | QA destination | When used |
|---------|-------------|----------------|-----------|
| `seats-availability-ms` | `client.seats_availability.uri`, `client.seats_availability.endpoint.initial_sale`, `client.seats_availability.endpoint.mto`, `client.seats_availability.endpoint.exchange` | Kubernetes service `seats-availability-ms-auto-deploy.seats-availability-ms.svc.cluster.local:3000` | Fetches seat inventory for initial sale, MMB and exchange. |
| `is-cms-app` feature flags | `client.seats_availability.endpoint.feature_flags_cms` | QA CMS feature-flags API | Evaluates `enable_cabina_plus` by segment `activationDate` and `homeMarket`. |

Headers for the `seats-availability-ms` calls are loaded from config keys `client.seats_availability.x-api-key` and `client.seats_availability.authorization`. Values were intentionally not copied.

---

## MongoDB

| Model | Collection inferred from model | Main fields | Operations |
|-------|-------------------------------|-------------|------------|
| `SeatsAvailability` | Mongoose default for model `SeatsAvailability` | `hashID`, `seatsItineraryParts[]` with flight, origin, destination, departure, arrival, passenger and compact `{ seat, amount }` values | `createNonDuplicate`, `findByHash` |
| `BlockedSeats` | Mongoose default for model `BlockedSeats` | `origin`, `destination`, `departure`, `flightNumber`, `seatCode`, `createdAt`, `expireAt` | `insertMany`, `find` by segment/flight keys |

`BlockedSeats.expireAt` has a TTL index configured with `expires: 393000`. The default is declared as `Date`, not `Date.now`, which is unusual and should be verified before relying on expiration behavior.

---

## Configuration Surface

Source file: `configuration-qa-k8s/seats-availability-bl-qa.yml`.

| Key | Purpose |
|-----|---------|
| `swagger.*` | Swagger title/tag/server metadata for QA. |
| `mongo.uri` plus runtime `MONGODB_PROTOCOL`, `MONGODB_URI`, `MONGODB_USER`, `MONGODB_PASS` | Mongo connection. Source code builds the URI from base64 env pieces, while QA YAML also contains a direct `mongo.uri`. |
| `client.http.timeout` | HTTP timeout loaded into `HTTPCLIENT_TIMEOUT`. |
| `client.seats_availability.uri` | Base service URL for `seats-availability-ms`. |
| `client.seats_availability.endpoint.initial_sale` | Initial-sale inventory endpoint. |
| `client.seats_availability.endpoint.mto` | MMB/PNR inventory endpoint. |
| `client.seats_availability.endpoint.exchange` | Exchange inventory endpoint. |
| `client.seats_availability.endpoint.feature_flags_cms` | CMS feature-flag endpoint base. |
| `client.seats_availability.forbbiden_characters` | JSON list of passenger-name replacements before calling the downstream MS. |
| `client.seats_availability.seats_count_to_block` | JSON map of how many repeated block records make a seat unavailable by stage. |
| `client.seats_availability.enable_operational_seat_block` | JSON map toggling operational blocking by stage. |
| `client.seats_availability.operational_time` | Hours before departure used to decide whether to return seat cabins when operational blocking is active. |

Secrets and subscription values from QA YAML and `.env.local` were not copied.

---

## Callers And Evidence

| Caller | Evidence | Contract |
|--------|----------|----------|
| `seats-availability` MFE | `src/api/seats-availability/index.js` and existing SkyDocs doc | Calls `POST /v1/shopping/seats/sabre` to render the seat map, and its documented flow posts blocked seats after premium selection. |
| `initial-sale-registry-management` | `configuration-qa-k8s/initial-sale-registry-management.yml` and SkyDocs doc | Uses `https://seats-availability-bl-qa.skyairline.com` with endpoint `/v1/shopping/seats/sabre/byHash` when validating stored seat selections. |
| `registry-ancillaries-bl` | `configuration-qa-k8s/registry-ancillaries-bl-qa.yml` | Uses internal service URL `seats-availability-bl-auto-deploy...` with endpoint `/v1/shopping/seats/sabre/byHash`. |

---

## Tests And Coverage Signals

Unit specs exist for:

- controller happy/error branches
- `SeatsAvailabilityInteractor` stage branching, row classification, hash generation, forbidden-character replacement and response building
- `SeatsAvailabilityByHashInteractor`
- `BlockedSeatsInteractor`
- `SeatsAvailabilityClient`, `FeatureFlagClient`
- Mongo gateways

Important caveats:

- One integration-like `SeatsAvailabilityInteractor.execute` test is skipped with `xit`.
- Several controller tests mock the controller method itself instead of only mocking dependencies, so they are weak evidence for route behavior.
- Tests were not executed in this run because the fresh checkout has no `node_modules`.

---

## Detected Issues And Risks

- `@Scopes('write:seats')` is commented on the main seat-availability route; global auth exists, but route-level scope intent is disabled.
- Controller error handling does `JSON.parse(response.error)` for some paths. If the interactor returns a plain string error, this can throw a parsing error instead of the intended downstream error.
- `getSeats()` wraps caught errors with `new Error(error)`, which can collapse structured error objects to `[object Object]`.
- `airportTimezone.find(...)` is used without checking that the origin airport exists; an unknown origin can break `buildResponse` when reading `airportTimeZone.timezone`.
- Config JSON fields are parsed in the constructor without validation/fallback for malformed `forbbiden_characters` or `seats_count_to_block`.
- Mongo connection shape may drift: source code reads `MONGODB_*` env pieces, while QA YAML also defines direct `mongo.uri`.
- `BlockedSeats.expireAt` uses `default: Date`; verify whether this creates the intended TTL timestamp.
- `console.log` remains in Mongo gateways on persistence errors.
- README is still the Nest scaffold and does not describe the business flow.
