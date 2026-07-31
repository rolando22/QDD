# insurance-bl
> Version: 1.3.1 | Last updated: 26-06-2026

Calcula y emite seguros de viaje para ancillaries. Para cotizacion recibe el itinerario y pasajeros, clasifica si el viaje es domestico o internacional, ajusta duracion minima, pide precio a `insurance-ms` y devuelve precio total y por pasajero/tramo. Para emision valida reglas de fecha y tipo de viaje antes de delegar la creacion de poliza en `insurance-ms`.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `services-availability-bl` (HTTP `POST /v1/insurance/prices`, confirmed by source and SkyDocs), `registry-ancillaries-bl` (HTTP `POST /insurance/policy/create`, inferred from QA/development config; no local source checkout confirmed).
- **I call**: `insurance-ms` (HTTP `POST /insurance/prices` and `POST /insurance/policy/create`), `aero-path-ways-ms` (HTTP `GET /v1/aeropathways`), `pricing-currencies-conversion-ms` (HTTP `GET /v1/currencies/conversion/oanda`).
- **Persistence**: opens a MongoDB connection to `insurance_qa_db`, but no source schemas, models or gateways are registered in this repo.

---


---

## Stack

- Runtime: Node.js 22 in `package.json`, Docker image `node:18-alpine`
- Framework: NestJS 10.1.0
- HTTP: `@nestjs/axios` 3.0.0 with timeout/maxRedirects from Config Server
- Database: Mongoose 10.0.2 connection configured; no registered collections in source
- Auth: global `AuthCloudGuard` provider from `@skyairline/lib-auth`
- Local port: `.env` uses `PORT=8080`; `start:dev` overrides `PORT=3000`
- Config QA: `<workspace>/configuration-qa-k8s/insurance-bl-qa.yml`

---

## Use Cases

| Interactor | Trigger | Description |
|------------|---------|-------------|
| `PricesInsuranceInteractor` | `POST /v1/insurance/prices` | Validates quote dates, obtains airport countries from `aero-path-ways-ms`, determines OW/RT and domestic/international trip type, requests base price from `insurance-ms`, converts currency if needed and returns `passengerItineraryPrice`. |
| `InsuranceInteractor` | `POST /insurance/policy/create` | Rejects multicity-like itineraries, enforces policy date windows, adjusts minimum one-way coverage days and delegates policy creation to `insurance-ms`. |

---

## HTTP API

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/insurance/prices` | Global `AuthCloudGuard` | Quotes insurance for ancillary availability. Body includes `currency`, `pointOfSale`, `itineraryParts[]` and passenger counts. Returns amount, currency, trip type, duration and per-passenger/trip price. |
| `POST` | `/insurance/policy/create` | Global `AuthCloudGuard` | Emits a travel insurance policy by forwarding validated passenger, PNR, segment and policy holder data to `insurance-ms`. |

---

## MongoDB database

The app loads `MONGO_URI` and opens `MongooseModule.forRootAsync`, but `PersistenceModule` registers `MongooseModule.forFeature([])` and there are no `*.schema.ts` or persistence gateways. No collection ownership is confirmed in this repo.

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `insurance-ms` | `INSURANCE_MS_PRICES_URI` | `http://insurance-ms-auto-deploy.insurance-ms.svc.cluster.local:3000` | `PricesInsuranceInteractor` calls `POST /insurance/prices` after deriving trip type/duration. |
| `insurance-ms` | `INSURANCE_MS_URI` | `http://insurance-ms-auto-deploy.insurance-ms.svc.cluster.local:3000` | `InsuranceInteractor` calls `POST /insurance/policy/create` to create the final policy. |
| `aero-path-ways-ms` | `AIRPORT_ROUTE_MS_URI` | `http://aero-path-ways-ms-auto-deploy.aero-path-ways-ms.svc.cluster.local:3000` | Price calculation calls `GET /v1/aeropathways` to compare origin/destination countries. |
| `pricing-currencies-conversion-ms` | `PRICING_CURRENCIES_CONVERSION_MS_URI` | `http://pricing-currencies-conversion-ms-auto-deploy.pricing-currencies-conversion-ms.svc.cluster.local:3000` | Called only when `insurance-ms` returns a currency different from the quote currency. |

---

## Environment variables

```bash
PORT
APPLICATION_CONFIG_SERVER
APPLICATION_ENV
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
MONGO_URI
INSURANCE_MS_URI
INSURANCE_MS_ENDPOINT
INSURANCE_MS_APIKEY
INSURANCE_MS_AUTHORIZATION
INSURANCE_MS_PRICES_URI
INSURANCE_MS_PRICES_ENDPOINT
INSURANCE_MS_PRICES_X_API_KEY
INSURANCE_MS_PRICES_AUTHORIZATION
AIRPORT_ROUTE_MS_URI
AIRPORT_ROUTE_MS_ENDPOINT
AIRPORT_ROUTE_MS_APIKEY
AIRPORT_ROUTE_MS_AUTHORIZARION
PRICING_CURRENCIES_CONVERSION_MS_URI
PRICING_CURRENCIES_CONVERSION_MS_ENDPOINT
```

---

## Main flow

```mermaid
sequenceDiagram
    participant SAV as services-availability-bl
    participant BL as insurance-bl
    participant AIR as aero-path-ways-ms
    participant INS as insurance-ms
    participant FX as pricing-currencies-conversion-ms

    SAV->>BL: POST /v1/insurance/prices { currency, pointOfSale, itineraryParts, passengers }
    BL->>BL: Validates 48h minimum, max 4 months from today and max 30 trip days
    BL->>AIR: GET /v1/aeropathways
    AIR-->>BL: airports with country by IATA code
    BL->>BL: Derives OW/RT, domestic/international and tripDuration
    BL->>INS: POST /insurance/prices { tripType, tripDuration, passengers }
    INS-->>BL: { insuranceAmount, currency, passengers }
    opt Quote currency differs
        BL->>FX: GET /v1/currencies/conversion/oanda?from=&to=&amount=
        FX-->>BL: { convertedAmount }
    end
    BL->>BL: Calculates passengerItineraryPrice
    BL-->>SAV: { tripType, tripDuration, insuranceAmount, currency, passengerItineraryPrice }
```

Policy emission flow:

```mermaid
sequenceDiagram
    participant REG as registry-ancillaries-bl (inferred by config)
    participant BL as insurance-bl
    participant INS as insurance-ms

    REG->>BL: POST /insurance/policy/create { pnr, policyHolder, insured, segments }
    BL->>BL: Rejects multicity, validates 48h-14 month window and 365 day coverage cap
    BL->>BL: Adjusts one-way minimum coverage days: international >=5, domestic >=2
    BL->>INS: POST /insurance/policy/create
    INS-->>BL: Created policy response
    BL-->>REG: { data }
```

---

## Local setup

```bash
npm install
npm run start:dev
npm test
```

Variables: see `<workspace>/configuration-qa-k8s/insurance-bl-qa.yml`.

---

## Special notes

- The README is still the Nest starter scaffold; business behavior is only visible in code, changelog and QA config.
- `services-availability-bl` treats `insurance-bl` as optional during services quotation: if the price call fails, it removes insurance ancillaries and returns the rest of services.
- The quote endpoint receives a `homemarket` header from `services-availability-bl`, but the controller declares `@Param('homemarket')`; the value is not used by the interactor.
- `insurance-ms` auth and API key values are loaded in config but not sent by `InsuranceMsClient`; both calls currently use empty options/headers.
- QA YAML contains literal Mongo and service credential values. They were not copied into this document beyond service URLs and config keys.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | `InsuranceMsClient` reads `INSURANCE_MS_AUTHORIZARION`, but `AppModule` defines `INSURANCE_MS_AUTHORIZATION`; the typo means the auth value is undefined. It also does not send auth/api-key headers to `insurance-ms`. | `src/microservice/infraestructure/microservice-clients/http/insurances-ms.client.ts` | Align config key names and send the required headers or remove dead config if downstream no longer requires them. |
| High | `AirportRouteMsClient` embeds a fixed Cloudflare `Cookie` value in source code. | `src/microservice/infraestructure/microservice-clients/http/airport-route-ms.client.ts` | Remove fixed cookie and move any required gateway credential to managed config/secret. |
| Medium | `getInsurancePrices` controller uses `JSON.parse(response.error.message)` without a guard; non-JSON errors can become unhandled 500s unrelated to the original downstream failure. | `src/microservice/user-interface/controllers/insurance.controller.ts` | Normalize interactor errors as structured objects or wrap parse failures. |
| Medium | `PricingCurrenciesConversionMsClient` declares auth/api-key fields but never initializes or sends them; catch block logs full error and throws `new Error(error)`. | `src/microservice/infraestructure/microservice-clients/http/pricing-currencies-conversion-ms.client.ts` | Use configured headers if required, avoid raw `console.log`, and preserve error message/status safely. |
| Medium | Mongoose connection and Mongo QA credentials exist, but no schema/gateway uses persistence. | `src/microservice/infraestructure/persistence/persistence.module.ts` | Remove unused Mongo connection or add the missing persistence owner if intended. |
| Low | Runtime version drifts between `package.json` (`node: 22`) and Docker (`node:18-alpine`). | `package.json`, `Dockerfile` | Align build/runtime version to the deployed support target. |
