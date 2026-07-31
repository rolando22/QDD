# incentives-engine - Architecture

- **GitLab path**: `sky_airline/integraciones/microservicio/ventas/incentives-engine`
- **Local checkout**: `<workspace>/incentives-engine`
- **Last updated**: `2026-06-08T21:16:38-03:00`
- **Skill**: `map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

## Purpose

`incentives-engine` is the incentives and promocode decision service for initial sale/corporate flows. It exposes REST endpoints to:

- calculate the promocode that applies to a logged-in user and flight/passenger context;
- create or update benefit definitions;
- create or update benefit assignations between a business and a benefit.

The service stores benefits, benefit assignations, promocode catalog entries and discount-type catalog entries in MongoDB. It has no RabbitMQ code in this checkout.

## Runtime Profile

| Area | Evidence |
| --- | --- |
| Framework | NestJS 9, `@nestjs/platform-express`, `@nestjs/swagger` |
| Architecture | Sky Clean Architecture folders: `application-core`, `infraestructure`, `user-interface` |
| Persistence | MongoDB through Mongoose |
| Messaging | None in this checkout |
| External HTTP | `client-union-bl` for retail union-beneficiary validation |
| Config source | `MicroserviceCore.startConfiguration('incentives-engine')` and `configuration-qa-k8s/incentives-engine.yml` |
| Auth | Custom Passport strategy validating the `token` header with corporate or retail JWT secrets |

## REST API

| Method | Path | Handler | Auth / headers | Business behavior |
| --- | --- | --- | --- | --- |
| `GET` | `/incentives` | `IncentivesController.getPromocodes` | `@Scopes('read:promocodes')`, `AuthGuard(custom-jwt)`, headers `x-api-key`, `authorization`, `token` | Computes a promocode for corporate, state portal, public market or retail/union users. |
| `POST` | `/business/benefits` | `BusinessController.handleBenefit` | `@Scopes('update:benefit')`, headers `authorization`, `x-api-key` | Upserts a benefit document by `id`. Used by the subscriber/configured ingestion path. |
| `POST` | `/business/benefit-assignations` | `BusinessController.handleBenefitAssignation` | `@Scopes('write:benefit-assignation')`, headers `authorization`, `x-api-key` | Upserts the assignment between a business and a benefit. Used by the subscriber/configured ingestion path. |

### GET `/incentives` Query Shape

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `homeMarket` | enum `PE` / `CL` | Yes | Market context for caller. The current interactor mainly uses it as validated input. |
| `domesticFlight` | boolean | Yes | Selects domestic vs international discount for state portal and retail-union logic. |
| `passengers[ADT]`, `passengers[CHD]`, `passengers[INF]`, `passengers[UNN]` | numeric string | Optional inside `passengers` object | Passenger mix used to validate retail union eligibility. |
| `idBusiness` | Mongo id | Required for corporate/state/public-market branches | Business id expected in the decoded JWT `business[]`. |
| `idBenefitAssignations` | Mongo id | Optional | Assignation chosen by a company when the token is not first-purchase. |

## Main Promocode Flow

```mermaid
sequenceDiagram
    participant Caller
    participant IE as incentives-engine
    participant Mongo
    participant Union as client-union-bl

    Caller->>IE: GET /incentives + token + query
    IE->>IE: Validate token with corporate or retail secret
    alt portal corporate/stateportal
        IE->>IE: Validate idBusiness belongs to JWT business list
        alt business.fp is true
            IE->>Mongo: type = "first purchase", discount = 10
        else idBenefitAssignations provided
            IE->>Mongo: load benefitAssignation, then benefit.promocode
        else corporate with dct > 0
            IE->>Mongo: type = "tu convenio", discount = business.dct
        else stateportal
            IE->>Mongo: type = "portal estado", discount = 12 or 5
        end
    else portal publicmarket
        IE->>IE: Validate idBusiness belongs to JWT business list
        IE->>Mongo: first promocode with type = "mercado publico"
    else retail/other
        IE->>Union: GET /v1/beneficiaries/flag/{email}
        IE->>Mongo: if beneficiary and domestic one-adult-only trip, type = "sindicatos", discount = 10
    end
    IE-->>Caller: { data: { promocode } }
```

Important branch behavior:

- Corporate and state portal tokens are identified by `portal` values `corporate` or `stateportal`.
- Public market tokens use `portal = publicmarket`.
- Retail/other users only get a union promocode when `client-union-bl` returns a truthy beneficiary flag, `domesticFlight` is true, and passenger mix is exactly `ADT=1`, `CHD=0`, `INF=0`, `UNN=0`.
- If no rule matches, the response is successful with an empty promocode string.

## Benefit Maintenance Flow

`POST /business/benefits` and `POST /business/benefit-assignations` are upsert-style endpoints:

1. The manager interactor first tries to read the document by the payload `id`.
2. If the document exists, it updates only the provided updatable fields.
3. If it does not exist, it validates the required fields and creates a new Mongo document with `_id = payload.id`.

For benefits, segment origins/destinations are uppercased before persistence. For assignations, `business` and `benefit` are stored as Mongo `ObjectId`, and dates are parsed from ISO strings.

## Persistence

| Collection | Schema | Key fields | Used by |
| --- | --- | --- | --- |
| `benefits` | `Benefit` | `_id`, `ancillaries`, `segments[]`, `promocode`, `deleted`, `is_active`, timestamps | Benefit upsert and assigned-benefit promocode lookup. |
| `benefitAssignations` | `BenefitAssignation` | `_id`, `business`, `benefit`, `start_date`, `end_date`, timestamps | Resolves selected business benefit into the referenced benefit/promocode. |
| `promocodes` | `Promocodes` | `_id`, `promocode`, `discount`, `type`, `flight_type`, timestamps | Catalog used by promocode calculation. |
| `types` | `TypesDiscounts` | `_id`, `name`, timestamps | Catalog of discount types. |

Gateway operations are intentionally small: `findById`, `create`, `findByIdAndUpdate`, plus promocode lookup by `type + discount` or first by `type`.

## External Dependencies

| Dependency | Real service / URL in QA | Config keys | How it is used |
| --- | --- | --- | --- |
| `client-union-bl` | `http://client-union-bl-auto-deploy.client-union-bl.svc.cluster.local:4000` | `client.client_union_bl.uri`, `client.client_union_bl.endpoints.get-flag-beneficiary-by-email` | `GET /v1/beneficiaries/flag/{email}` to check whether a retail user is a union beneficiary. |
| MongoDB Atlas | `incentives_engine_qa_bd` in `configuration-qa-k8s/incentives-engine.yml` | `mongo.uri` transformed into `MONGODB_*` env by platform config | Stores benefits/promocodes/type catalogs. Secret material is present in the YAML and should not be copied into tickets or logs. |

Discount percentages from QA config:

| Config path | Value | Used for |
| --- | --- | --- |
| `incentives.discount-percentages.first-purchase` | `10` | Corporate first-purchase discount lookup. |
| `incentives.discount-percentages.domestic-flight` | `12` | State portal domestic discount lookup. |
| `incentives.discount-percentages.international-flight` | `5` | State portal international discount lookup. |
| `incentives.discount-percentages.unions` | `10` | Retail union discount lookup. |

## Callers And Neighboring Services

| Caller / neighbor | Evidence | Interaction |
| --- | --- | --- |
| `initial-sale-registry-management` | Local client `IncentivesEngineClient`, QA config `CLIENTS.SERVICES_INCENTIVES.URI/ENDPOINT` | Calls `GET /incentives` while creating a sale registry when request has token and no explicit promocodes. Adds returned promocode to the registry if successful. |
| `itinerary-part-detail-bl` | `IncentiveEngineInterceptor` and `IncentiveEngineyClient`, SkyDocs and QA config | Calls `GET /incentives` for corpo search-flight requests when `corpo` data is present and request has no `promoCodes`, then injects the returned promocode into the request body. |
| `incentives-engine-subscriber` | QA YAML only; no local source checkout in this run | Configured to call `POST /business/benefits` and `POST /business/benefit-assignations` against this service. Treat as immediate neighbor inferred from config, not source-verified code. |
| `client-union-bl` | Local HTTP client and QA config | Called by this service for retail/union branch. |

## Configuration Notes

- `README.md` is still the GitLab scaffold and does not describe the service.
- `git pull origin main` failed during this run with `Permission denied (publickey)`, so this document reflects the local checkout state from `main`.
- `configuration-qa-k8s/incentives-engine-subscriber.yml` describes a separate subscriber runtime that writes to the business endpoints. The subscriber source checkout was not available in this run, so its RabbitMQ behavior was not source-mapped here.
- `configuration-qa-k8s/incentives-engine.yml` contains credential-like values for MongoDB, JWT and service-to-service headers. Keep docs sanitized and avoid copying secrets.

## Human-Useful Summary

If you are tracing why a booking/search flow did or did not receive a promocode, start at `GetPromocodesInteractor.execute()`:

1. Decode which `portal` branch the token takes.
2. For corporate/state/public-market, verify `idBusiness` belongs to the token's `business[]`.
3. Check whether the branch looks up `first purchase`, assigned `benefit.promocode`, `tu convenio`, `portal estado`, `mercado publico`, or `sindicatos`.
4. For retail union cases, verify `client-union-bl` response and passenger mix; otherwise an empty promocode is expected.
