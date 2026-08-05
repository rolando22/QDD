# sws-air-low-fare-search
> Version: 1.3.0 | Last updated: 28-06-2026

Ejecuta la busqueda de tarifas bajas directamente contra Sabre SOAP para el
carousel de venta. Recibe criterios ya preparados por `shopping-lowest-fares`,
arma el `OTA_AirLowFareSearchRQ`, obtiene una sesion stateless de Sabre y
devuelve itinerarios tarifados normalizados para que el BL complete el calendario.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `shopping-lowest-fares` over HTTP, `POST /v1/search`, using QA service DNS `sws-air-low-fare-search-auto-deploy.sws-air-low-fare-search.svc.cluster.local:3000`.
- **I call**: `sabre-session-manager-client` to obtain a stateless Sabre access token before every SOAP request.
- **I call**: Sabre Web Services `https://webservices.cert.platform.sabre.com/H2` over SOAP, sending `OTA_AirLowFareSearchRQ` / `AdvancedAirShoppingRQ`.

This repo is the SWS integration below `shopping-lowest-fares`. It does not own
calendar rules, cache, station validation or frontend response shaping; it owns
the Sabre SOAP envelope/body build, token insertion, XML POST, XML parsing and
low-fare response normalization.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: NestJS REST controller + global `AuthCloudGuard`
- SOAP/HTTP client: Axios 1.3.5 posting XML to Sabre Web Services
- Config/bootstrap: `@skyairline/lib-microservice-core` with runtime key `sws-air-low-search`
- Sabre session: `@skyairline/sabre-session-manager-client` 1.2.0
- XML parsing: `xml2js`
- Database: no confirmed active persistence; `PersistenceConfiguration` exists but is not imported by `AppModule` or `InfraestructureModule`
- Local port: `PORT` from runtime environment

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `SearchInteractor` | `POST /v1/search` | Delegates the low-fare search to `SearchAdapterImpl`, logs Sabre no-result cases as warnings, and rethrows mapped errors for the controller filters. |

---

## HTTP API

**Base path**: `/search` with URI versioning, exposed as `/v1/search`.

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/search` | Global `AuthCloudGuard`; route scope `read:search-low` | Receives low-fare criteria from `shopping-lowest-fares`, builds the Sabre SOAP low-fare request and returns mapped priced itineraries/warnings. |

### Request contract

Headers:

| Header | Accepted values | Use |
|--------|-----------------|-----|
| `homemarket` | `AR`, `CL`, `PE`, `BR`, `US`, `OTHERS` | Selects Sabre point-of-sale accounting code and pseudo city code. Unknown values fall back to `OTHERS`. |

Body:

| Field | Type | Notes |
|-------|------|-------|
| `currency` | string | Sent as `CurrencyCode` in Sabre `PriceRequestInformation`. |
| `actionType` | `AdvancedAirShoppingRQ` or `AdvancedCalendarRQ` | Used as SOAP message service/action. |
| `passengers[]` | `{ ptc, qty }` | Each item becomes `PassengerTypeQuantity`; total qty becomes `SeatsRequested`. |
| `itineraryParts[]` | `{ origin, destination, departureDate, dateFlexibility }` | Each item becomes one `OriginDestinationInformation`; `dateFlexibility` is limited to 0-31. |
| `requestType` | `ADVCAL30` or `ADVBRD` | Sent to `IntelliSellTransaction/RequestType`. |
| `serviceTag` | `H2` or `H8` | Sent to `IntelliSellTransaction/ServiceTag`. |
| `alternateDatesProcessing.numOptionsPerAlternateDate` | number | Sent to `AlternateDatesProcessing`. |

### Response contract

Returns:

```ts
{
  warnings: Array<{ type, code, ShortText, messageClass? }>;
  pricedItineraries: Array<{
    sequenceNumber: string;
    airItinerary: {
      directionInd: string;
      originDestinationOptions: Array<{
        elapsedTime: string;
        departureCountry: string;
        arrivalCountry: string;
        flightSegment: Array<{
          departureDateTime: string;
          arrivalDateTime: string;
          flightNumber: string;
          resBookDesigCode: string;
          operatingAirlineCode: string;
          marketingAirlineCode: string;
        }>;
      }>;
    };
    airItineraryPricingInfo: {
      pricingSource: string;
      pricingSubSource: string;
      fareReturned: string;
      itinTotalFar: object;
      ptcFareBreakdowns: object;
    };
  }>;
}
```

Sabre `Errors` with `Type === "SCHEDULES"` are mapped to an empty successful
response. Other Sabre errors become `SabreNoResultsException` and the controller
returns `422`.

---

## External dependencies (HTTP/SOAP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `sabre-session-manager-client` | library-managed | Not explicit in this repo YAML | Called before every Sabre SOAP request with `fetchSessionlessToken('STATELESS')`. |
| Sabre Web Services H2 | `sabre-ws.endpoint` loaded as `SABRE_WS_ENDPOINT` | `https://webservices.cert.platform.sabre.com/H2` | Receives the XML `OTA_AirLowFareSearchRQ` body through Axios POST. |

Caller-side QA evidence:

```text
configuration-qa-k8s/shopping-lowest-fares.yml
client.sws-integration-air-low-fare-search.uri
client.sws-integration-air-low-fare-search.endpoint
client.sws-integration-air-low-fare-search.x_api_key
client.sws-integration-air-low-fare-search.authorization
```

Own runtime QA evidence:

```text
configuration-qa-k8s/sws-air-low-search.yml
http.timeout
http.maxRedirects
sabre-ws.endpoint
```

Secret-like caller values were not copied into this document.

---

## Environment variables

```text
PORT                         # HTTP port used by Nest listen()
APPLICATION_CONFIG_SERVER    # config server URL for lib-microservice-core
APPLICATION_ENV              # runtime environment
HTTPCLIENT_TIMEOUT           # loaded from http.timeout
SABRE_WS_ENDPOINT            # loaded from sabre-ws.endpoint
```

---

## Main flow

```mermaid
sequenceDiagram
    participant SLF as shopping-lowest-fares
    participant SWS as sws-air-low-fare-search
    participant SSM as sabre-session-manager-client
    participant SAB as Sabre Web Services H2

    SLF->>SWS: POST /v1/search + homemarket + low-fare criteria
    SWS->>SSM: fetchSessionlessToken("STATELESS")
    SSM-->>SWS: accessToken
    SWS->>SWS: Build MessageHeader + OTA_AirLowFareSearchRQ XML
    SWS->>SAB: SOAP POST to sabre-ws.endpoint
    SAB-->>SWS: OTA_AirLowFareSearchRS XML
    SWS->>SWS: xml2js parse + map warnings/pricedItineraries
    SWS->>SWS: Filter operating airline codes H2/H8
    SWS-->>SLF: warnings + pricedItineraries
```

---

## Local setup

```bash
npm install
npm run start:dev
npm test
npm run test:e2e
```

Runtime config comes from `configuration-qa-k8s/sws-air-low-search.yml` or the
configured config server. The README is still the GitLab scaffold.

---

## Special notes

- Backlog alias resolved: pending name `sws-air-low-fares-search` maps to source repo `sws-air-low-fare-search` at `sky_airline/integraciones/microservicio/ventas/sws-air-low-fare-search`.
- Runtime/config name differs from repo name: `MicroserviceCore.startConfiguration('sws-air-low-search')` reads `configuration-qa-k8s/sws-air-low-search.yml`.
- `shopping-lowest-fares-development.yml` points to `https://sws-air-low-fare-search-qa.skyairline.com`, while QA points to the Kubernetes service DNS. Both indicate the same downstream service but different ingress style.
- No RabbitMQ publisher/subscriber was found in source.
- No active Mongo schema/gateway was found. `persistence.configuration.ts` exists, but it is not wired into the imported modules in the current source.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | SOAP request logs include the full Sabre XML body, which can expose route/search details and the inserted Sabre security token in application logs. | `src/microservice/infraestructure/soap-clients/soap-client.ts:13` | Remove body logging or redact security/header fields before logging. |
| Medium | Any error while fetching token, posting SOAP, receiving non-200, or parsing the response is collapsed into `SabreSoapWSException("Unable to get response from Sabre")`; the controller then returns a generic 500, so callers lose actionable downstream context. | `src/microservice/infraestructure/soap-clients/get-air-low-fare-search.client.ts:51` | Preserve a sanitized error code/category for Sabre/session/parse failures. |
| Medium | `SessionToken` is instantiated but never used; the actual call uses static `fetchSessionlessToken('STATELESS')`. | `src/microservice/infraestructure/soap-clients/get-air-low-fare-search.client.ts:17` | Remove the unused field or use one consistent session-client abstraction. |
| Medium | Vendor preferences include fixed airlines `H2`, `AR`, `H8`, `G3`, but the adapter later filters response segments to only `H2` and `H8`. | `src/microservice/infraestructure/soap-clients/body/get-advanced-air-shopping.soap-body.ts:84` | Confirm whether AR/G3 are intentionally requested but discarded, or align request and response filters. |
| Medium | Passenger `ptc`, `qty`, `currency`, `origin`, `destination` and `departureDate` have weak format/range validation beyond non-empty/basic type checks. | `src/microservice/user-interface/dtos/search.dto.ts:18` | Add explicit allowed PTC/currency/IATA/date validation before building XML. |
| Low | `http.maxRedirects` is present in QA config but not loaded by `AppModule`; `HttpConfiguration` reads it, but that factory is not wired into the active module tree. | `src/microservice/app.module.ts:11` | Either wire the HTTP factory or remove unused config to avoid false operational assumptions. |
