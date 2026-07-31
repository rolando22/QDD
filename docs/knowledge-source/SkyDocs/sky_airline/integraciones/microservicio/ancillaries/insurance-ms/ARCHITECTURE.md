# insurance-ms
> Version: 1.3.1 | Last updated: 27-06-2026

Emite polizas de seguro de viaje contra XCover y calcula un precio base para el
flujo de ancillaries. Recibe datos de PNR, pasajeros, tramos y asegurado desde
`insurance-bl`, transforma el payload al contrato de XCover y firma la solicitud
con credenciales configuradas en Config Server.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `insurance-bl` (HTTP `POST /insurance/prices` and `POST /insurance/policy/create`, confirmed by source, tests and QA config).
- **I call**: `XCover / Cover Genius` (HTTP `POST /x/partners/S8T5Y/instant_booking/?active_only=false`, confirmed by `client.insurance.*` config and `InsuranceClient`).
- **Persistence**: opens a MongoDB connection from `client.mongo.uri`, but no schemas, models or gateways are registered in source.

---


---

## Stack

- Runtime: Node.js 22 in `package.json` and `.nvmrc`; Docker builds with `node:22-alpine` and runs with `node:18.17.1-alpine`.
- Framework: NestJS 10.1.0.
- HTTP: `@nestjs/axios` 3.0.0 with timeout/maxRedirects from Config Server.
- Database: Mongoose 10.0.0 dependency and Mongo connection configured; no registered collections in source.
- Messaging: no RabbitMQ consumers or publishers found. `repo-detect` reports Kafka from dependency metadata only; no business handler is registered.
- Auth: global `AuthCloudGuard` provider from `@skyairline/lib-auth` 4.3.2; controllers do not declare route-level scopes.
- Config: `@skyairline/lib-microservice-core` loads Config Server namespace `insurance-ms`.
- Local port: `start:dev` sets `PORT=3001`; QA internal service is configured on port `3000`.
- Config QA: `<workspace>/configuration-qa-k8s/insurance-ms-qa.yml`.

---

## Use Cases

| Interactor | Trigger | Description |
|------------|---------|-------------|
| `PricesInsuranceInteractor` | `POST /insurance/prices` | Calculates an internal USD quote from `tripType`, `tripDuration` and passenger counts. Domestic uses 1.9 per passenger/day; international uses 4 per passenger/day. |
| `InsuranceInteractor` | `POST /insurance/policy/create` | Builds the XCover booking request: passenger counts, policy dates, flight/leg details, policy holder, insured passengers and a partner transaction id based on PNR plus current timestamp. |

---

## HTTP API

The controller does not define a local `/v1` prefix. QA Swagger metadata advertises `/v1`, while the confirmed caller `insurance-bl` is configured with `/insurance/...` endpoints.

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/insurance/prices` | Global `AuthCloudGuard`; no route scope confirmed | Returns `{ tripType, tripDuration, passengers, currency: "USD", insuranceAmount }` using fixed domestic/international rates. |
| `POST` | `/insurance/policy/create` | Global `AuthCloudGuard`; no route scope confirmed | Creates a XCover instant booking payload and forwards it to the configured XCover partner endpoint. |

---

## MongoDB database

The app loads `MONGO_URI` and registers `MongooseModule.forRootAsync`, but
`PersistenceModule` registers `MongooseModule.forFeature([])` and there are no
`*.schema.ts`, `@Schema()`, `@InjectModel()` or persistence gateways in source.
No collection ownership is confirmed in this repo.

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `XCover / Cover Genius` | `INSURANCE_CLIENT_URI` | `https://api.xcover.com` | `InsuranceClient.emitInsurance()` posts the final policy creation request. |

Endpoint configured in QA: `/x/partners/S8T5Y/instant_booking/?active_only=false`.

---

## Environment variables

```bash
PORT
APPLICATION_CONFIG_SERVER
APPLICATION_ENV
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
MONGO_URI
INSURANCE_CLIENT_URI
INSURANCE_CLIENT_ENDPOINT
INSURANCE_CLIENT_X_API_KEY
INSURANCE_CLIENT_API_SECRET
```

---

## Main flow

```mermaid
sequenceDiagram
    participant SAV as services-availability-bl
    participant BL as insurance-bl
    participant MS as insurance-ms
    participant XC as XCover

    SAV->>BL: POST /v1/insurance/prices { itineraryParts, passengers, currency }
    BL->>BL: Derives tripType and tripDuration
    BL->>MS: POST /insurance/prices { tripType, tripDuration, passengers }
    MS->>MS: amount = fixedRate[tripType] * passengerTotal * tripDuration
    MS-->>BL: { currency: "USD", insuranceAmount }
    BL-->>SAV: Quote normalized for ancillary display

    BL->>MS: POST /insurance/policy/create { pnr, segments, insured, policyHolder }
    MS->>MS: Builds XCover request, partner_transaction_id and flight payload
    MS->>XC: POST /x/partners/S8T5Y/instant_booking/?active_only=false
    XC-->>MS: Policy booking response
    MS-->>BL: { data: policy response }
```

---

## Local setup

```bash
npm install
npm run start:dev
npm test
```

Variables: see `<workspace>/configuration-qa-k8s/insurance-ms-qa.yml`.

---

## Special notes

- The README is still the Nest starter scaffold; business behavior is only visible in code, QA config and tests.
- QA YAML contains literal Mongo, JWT and XCover credential values. They were not copied into this document beyond config key names and non-secret service destinations.
- `homemarket` is accepted by `InsuranceController.create()` and passed to `InsuranceInteractor.execute()`, but the interactor does not use it.
- `InsuranceDTO` defines `policy_holder`, while `buildInsuranceRequest()` sends `policyholder`. This may be intentional for XCover, but it does not match the local DTO field spelling.
- `DateTime.fromISO()` returns Luxon objects in `buildFlightsPayload()`; Axios serialization should be verified against the exact XCover date format expected in production.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | `emitInsurance()` assumes all client failures have `error.response.data`; network or config errors without `response` become a secondary `TypeError` and lose the original cause. | `src/microservice/application-core/insurance/uses-cases/insurance.interactor.ts:34` | Guard `error.response?.data` and preserve status/message in a normalized error object. |
| High | QA config stores literal Mongo/JWT/XCover secrets. | `configuration-qa-k8s/insurance-ms-qa.yml` | Move secrets to Kubernetes secrets or external secret manager; keep only references in config. |
| Medium | `buildAuthHeader()` signs one `Date` value, but `emitInsurance()` sends a new `Date` header created separately. If the second rolls over, the signature can mismatch the sent date. | `src/microservice/infraestructure/microservice-clients/http/insurance.client.ts:26` and `:32` | Build one UTC date string and use it both for signature and request header. |
| Medium | `buildFlightsPayload()` assumes `flight.legs` always exists before reading `.length`; a caller sending segments without `legs` can crash before XCover. | `src/microservice/application-core/insurance/uses-cases/insurance.interactor.ts:41` | Default `legs` to `[]` or guard with `Array.isArray(flight.legs)`. |
| Medium | `PricesInsuranceInteractor` indexes fixed prices by `tripType`; runtime validation should block invalid values, but direct/internal calls can produce `NaN` without an explicit guard. | `src/microservice/application-core/insurance/uses-cases/prices-insurance.interactor.ts:18` | Validate the rate exists before calculating and return a controlled `BadRequestException`. |
| Medium | Mongo is connected but no schema/gateway uses persistence. | `src/microservice/infraestructure/persistence/persistence.module.ts:5` | Remove the unused Mongo connection or add the intended persistence owner. |
| Low | Docker builds with Node 22 but production stage runs Node 18.17.1 while `package.json`/`.nvmrc` declare Node 22. | `Dockerfile`, `package.json`, `.nvmrc` | Align build and runtime Node versions to the supported deployment target. |
