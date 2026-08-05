# seats-availability-ms
> Version: 1.4.2 | Last updated: 24-06-2026

Provides seat maps and seat prices from Sabre Digital Connect for initial sale, manage-my-booking and exchange flows.
It translates Sky shopping and PNR inputs into Sabre/DC requests, obtains sessionless or session-context seat availability, and returns a normalized seat-map shape consumed by upstream booking and seat-selection services.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `seats-availability-bl` (HTTP; confirmed in its SkyDocs architecture doc and QA config as the BL downstream service).
- **I call**: Sabre Digital Connect seat shop (`/v4/dc/seats/shop`, `/v1/dc/seats/shop`), Sabre Digital Connect PNR (`/v4/dc/pnr/mto/ancillaries`, `/v4/dc/pnr`), Sabre Digital Connect MTO/exchange seat products (`/v4/dc/pnr/mto/products/seats`, `/v4/dc/pnr/exchange/products/seats`).
- **I call**: `sabre-session-manager-client` helpers to fetch sessionless tokens and issue Sabre/DC requests with session context.

This repo is the direct Sabre integration below `seats-availability-bl`; it does not own seat persistence, operational seat blocking, or the hash returned to frontends.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Database: Mongoose dependency present, but no schemas/gateways or `MongooseModule` usage confirmed in source.
- Messaging: no RabbitMQ publishers or consumers detected.
- Auth: global `AuthCloudGuard` from `@skyairline/lib-auth` 3.1.1.
- HTTP: `@nestjs/axios` 3.1.3 plus `@skyairline/sabre-session-manager-client` 1.1.7.
- Local port: `PORT` from runtime environment; `start:dev` sets `PORT=3000`.

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `SeatsAvailabilityInteractor` | `POST /v1/shopping/seats/sabre/dc` | Builds legacy Sabre/DC seat-shop payload with OAC pseudo city, segment ids and passenger details, calls Sabre `/v4/dc/seats/shop`, merges referenced segment maps and normalizes columns, prices and passenger indexes. |
| `SeatsAvailabilityStatelessInteractor` | `POST /v2/shopping/seats/sabre/dc` | Builds one stateless Sabre request per segment, optionally includes AIQ `databin`, calls Sabre `/v1/dc/seats/shop` in parallel and maps response seats/prices back to the Sky seat-map shape. |
| `SeatsAvailabilityInteractorMto` | `GET /v1/shopping/seats/sabre/dc/mto` | Gets a PNR with MTO context, reuses the returned session id to fetch MTO seat products, and normalizes rows, columns, selected seats and passenger frequent-flyer fields. |
| `SeatsAvailabilityStatelessMtoInteractor` | `POST /v2/shopping/seats/sabre/stateless/mto` | Gets a PNR without session context, derives itinerary/passengers/brand from the PNR and BRND SSR, then delegates to the stateless seat-shop interactor. |
| `SeatsAvailabilityInteractorExchange` | `GET /v1/shopping/seats/sabre/dc/exchange` | Uses an exchange session id to fetch Sabre exchange seat products and returns a normalized seat map with selected seats intentionally emptied. |
| `AddSeatsToExchangeInteractor` | `POST /v1/seats/add/sabre/dc/exchange` | Sends selected exchange seat operations to Sabre/DC with the exchange session id. |

---

## HTTP API

**Base path**: controller has no base prefix; endpoints include their full versioned paths.

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/shopping/seats/sabre/dc` | Global `AuthCloudGuard`; no local scope decorator confirmed | Legacy initial-sale seat availability through Sabre/DC `/v4/dc/seats/shop`. |
| `POST` | `/v2/shopping/seats/sabre/dc` | Global `AuthCloudGuard`; no local scope decorator confirmed | Stateless initial-sale seat availability through Sabre/DC `/v1/dc/seats/shop`, one request per segment. |
| `GET` | `/v1/shopping/seats/sabre/dc/mto?pnr=...` | Global `AuthCloudGuard`; no local scope decorator confirmed | Manage-my-booking seat availability by PNR and Sabre session context. |
| `POST` | `/v2/shopping/seats/sabre/stateless/mto` | Global `AuthCloudGuard`; no local scope decorator confirmed | Manage-my-booking stateless seat availability by PNR plus point-of-sale/currency context. |
| `GET` | `/v1/shopping/seats/sabre/dc/exchange?sessionID=...` | Global `AuthCloudGuard`; no local scope decorator confirmed | Exchange seat availability by Sabre session context. |
| `POST` | `/v1/seats/add/sabre/dc/exchange` | Global `AuthCloudGuard`; no local scope decorator confirmed | Adds selected seats to an exchange session in Sabre/DC. |

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| Sabre DC initial-sale seat shop | `client.sabre.seats_availability.initial_sale.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/seats/shop` | Legacy initial-sale seat availability. |
| Sabre DC stateless seat shop | `client.sabre.seats_availability_stateless.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v1/dc/seats/shop` | v2 initial-sale and stateless MTO seat availability. |
| Sabre DC MTO PNR | `client.sabre.get_pnr.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/mto/ancillaries` | Resolves PNR and Sabre session id before MTO seat lookup. |
| Sabre DC PNR without context | `client.sabre.get_pnr_without_context.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr` | Resolves PNR data for stateless MTO transformation. |
| Sabre DC MTO seats | `client.sabre.seats_availability.mto.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/mto/products/seats` | Fetches seat products for manage-my-booking after PNR lookup. |
| Sabre DC exchange seats | `client.sabre.seats_availability.exchange.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/exchange/products/seats` | Fetches exchange seat products by session id. |
| Sabre DC add seats exchange | `client.sabre.add_seats.exchange.uri` + `.endpoint` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/exchange/products/seats` | Adds selected exchange seats by session id. |
| Sabre session manager | library call `fetchSessionlessToken` / `sabreDcClientWithContext` | Not a direct URL in repo config | Issues sessionless tokens and context-aware Sabre requests. |

`client.oac` contains market-specific pseudo city/accounting/station/databin configuration. Values were intentionally not copied; only the config surface is documented.

---

## Environment variables

```text
PORT                                      # HTTP port; local dev uses 3000
APPLICATION_CONFIG_SERVER                 # Config-server URL used by lib-microservice-core
APPLICATION_ENV                           # Runtime environment name
HTTPCLIENT_TIMEOUT                        # Loaded from client.http.timeout; QA value is 120000
SEATS_AVAILABILITY_INITIAL_SALE_URI       # Sabre DC legacy seat-shop base URL
SEATS_AVAILABILITY_INITIAL_SALE_ENDPOINT  # Sabre DC legacy seat-shop endpoint
SEATS_AVAILABILITY_INITIAL_SALE_JIPCC     # Sabre DC JIPCC for initial sale
SEATS_AVAILABILITY_MTO_URI                # Sabre DC MTO seat products base URL
SEATS_AVAILABILITY_MTO_ENDPOINT           # Sabre DC MTO seat products endpoint
SEATS_AVAILABILITY_EXCHANGE_URI           # Sabre DC exchange seat products base URL
SEATS_AVAILABILITY_EXCHANGE_ENDPOINT      # Sabre DC exchange seat products endpoint
GET_PNR_URI                               # Sabre DC MTO PNR base URL
GET_PNR_ENDPOINT                          # Sabre DC MTO PNR endpoint
GET_PNR_WITHOUT_CONTEXT_URI               # Sabre DC PNR base URL without context
GET_PNR_WITHOUT_CONTEXT_ENDPOINT          # Sabre DC PNR endpoint without context
ADD_SEATS_EXCHANGE_URI                    # Sabre DC add-seat exchange base URL
ADD_SEATS_EXCHANGE_ENDPOINT               # Sabre DC add-seat exchange endpoint
OAC                                       # Market OAC mapping; values not copied
SEATS_AVAILABILITY_STATELESS_INITIAL_SALE_URI
SEATS_AVAILABILITY_STATELESS_INITIAL_SALE_ENDPOINT
SEATS_AVAILABILITY_STATELESS_BLOCK_CODES
SEATS_AVAILABILITY_STATELESS_UNAVAILABLE_SEAT_CODES
SEATS_AVAILABILITY_STATELESS_ENABLE_AIQ
```

---

## Main flow

```mermaid
sequenceDiagram
    participant BL as seats-availability-bl
    participant MS as seats-availability-ms
    participant SSM as sabre-session-manager-client
    participant DC as Sabre Digital Connect

    BL->>MS: POST /v2/shopping/seats/sabre/dc
    MS->>MS: Build one stateless request per segment with OAC and passenger/fare data
    MS->>SSM: fetchSessionlessToken("STATELESS")
    SSM-->>MS: access token
    MS->>DC: POST /v1/dc/seats/shop
    DC-->>MS: seatMaps + offer prices or errors
    MS->>MS: Filter unavailable/block codes and map prices by passenger/seat
    MS-->>BL: normalized seatsItineraryParts + messages + selectedSeats
```

For legacy initial sale, the same caller uses `POST /v1/shopping/seats/sabre/dc`; the service builds a Sabre `/v4/dc/seats/shop` payload, fetches a token with the configured JIPCC and returns the normalized seat-map shape.

For MTO/exchange, the service first obtains or receives a Sabre session id, then calls the corresponding `/v4/dc/pnr/.../products/seats` endpoint through `sabreDcClientWithContext`.

---

## Local setup

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: see `configuration-qa-k8s/seats-availability-ms-qa.yml`; this document intentionally lists only config keys and service destinations.

---

## Special notes

- The README is still the NestJS starter scaffold; the business role comes from controller/interactor/client code and QA config.
- `AuthCloudGuard` is registered as a global guard, but the controller does not declare route-level scopes or roles.
- The package includes `@nestjs/mongoose` and `mongoose`, but no source-level Mongo schema, gateway or module registration was found.
- The v2 stateless flow has the most business logic: it splits itinerary segments, builds Sabre client context from OAC, optionally sends `databin`, filters unavailable/block codes from config and maps offer prices by passenger reference.
- `SeatsAvailabilityStatelessMtoInteractor` derives `brandId` from PNR SSR code `BRND`; the request DTO uses `brandID`, while the interactor returns `brandId`. This may be intentional via plain object handling, but the naming drift is worth keeping visible.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | `SeatsAvailabilityClient` logs the sessionless token object to stdout. | `src/microservice/infraestructure/microservice-clients/http/seats-availability.client.ts` | Remove token logging or mask it before production output. |
| Medium | Several controller branches run `JSON.parse(response.error)` without fallback; malformed/non-JSON error strings can turn downstream failures into a secondary parsing failure. | `src/microservice/user-interface/controllers/seats-availability.controller.ts` | Reuse the guarded parse pattern used by `SeatsAvailabilityShopNew`. |
| Medium | OAC and stateless block/unavailable-code config are parsed/used as strings without schema validation; malformed config can fail at runtime or make `includes` checks behave unexpectedly. | `src/microservice/application-core/seats-availability/uses-cases/seats-availaiblity-stateless.interactor.ts` | Parse once with validation and convert block-code config to arrays before matching. |
| Medium | `addSeatsToExchange` validates `exchangeBaseURI` but then builds the request with `addSeatsExchangeBaseURI`; a missing add-seat base URL is not checked directly. | `src/microservice/infraestructure/microservice-clients/http/sabre-seats.client.ts` | Validate `addSeatsExchangeBaseURI` before building the add-seat URI. |
| Medium | `buildItineraryParts` returns `brandId`, while the stateless request DTO and Sabre builder read `brandID`; stateless MTO can lose brand data if no later mapping normalizes the field. | `src/microservice/application-core/seats-availability/uses-cases/seats-availability-stateless-mto.interactor.ts` | Align field casing or add an explicit adapter before delegating to stateless seat shop. |
| Low | Some seat-row transformations mutate Sabre response objects while formatting rows/columns. | `src/microservice/application-core/seats-availability/uses-cases/*mto*.interactor.ts` | Prefer immutable mapping to reduce cross-branch side effects in shared response fixtures. |
