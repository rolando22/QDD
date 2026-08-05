# services-seat-detail-ms
> Version: 1.1.2 | Last updated: 21-06-2026

Confirma asientos seleccionados dentro de una reserva en curso. Antes de enviar la seleccion final, consulta el estado disponible de asientos en Sabre usando el mismo contexto de sesion y luego publica la operacion de seleccion contra Sabre DC.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `booking-management` (HTTP `POST /v1/seat-details/add`) during booking creation when `additionalServices.seatOperations` exists.
- **I call**: Sabre DC products seats API (HTTP `GET /v4/dc/products/seats?jipcc=<JIPCC>` and `POST /v4/dc/products/seats?jipcc=<JIPCC>`) through `@skyairline/sabre-session-manager-client`.

This service is a validation/commit step in the initial sale booking chain. It does not own the shopping cart or registry state; it uses the Sabre session credentials propagated by `booking-management` and returns Sabre's seat operation result.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Database: MongoDB configured through `mongo.uri`, `mongo.username`, `mongo.password`; no schemas/gateways are registered in source.
- Messaging: none confirmed in source.
- Auth: `@skyairline/lib-auth` 3.1.1 with global `AuthCloudGuard`; endpoint scope `seats:add`.
- HTTP client: `@skyairline/sabre-session-manager-client` 1.1.7 over Sabre DC.
- Local port: `PORT` from runtime environment; `start:dev` uses `PORT=3000`.

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `AddSeatsInteractor` | `POST /v1/seat-details/add` | Checks Sabre seat availability for the current session, removes the temporary `seatInf` field from each operation, and sends the final seat assignment request to Sabre. If `seatOperations` is absent/null, it returns `{ code: 0, message: "Ok." }` after the availability check. |

---

## HTTP API

**Base path**: `/v1/seat-details`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/seat-details/add` | Global `AuthCloudGuard`, `@Scopes('seats:add')`, headers `Authorization`, `x-api-key`, `x-client-id`, `x-session-context-id` | Adds selected seats to the active Sabre booking context. Request body is `{ seatOperations: [...] }`. |

**Required headers**

| Header | Used for |
|--------|----------|
| `x-client-id` | Forwarded to Sabre session manager as the client identifier. |
| `x-session-context-id` | Forwarded to Sabre session manager to keep the same Sabre conversation/session. |
| `Authorization` | Required by `AuthCloudGuard`; documented in Swagger. |
| `x-api-key` | Required by the caller contract; documented in Swagger. |

---

## Payload

### Request body

```ts
{
  seatOperations: Array<{
    seatCode: string;
    selectedSegment: {
      origin: string;       // 3-letter airport code
      destination: string;  // 3-letter airport code
      departure: string;
    };
    passengerIndex: number; // min 1 in DTO validation
    seatInf?: object;       // removed before calling Sabre
  }>;
}
```

`seatOperations` must be unique by `passengerIndex`, `seatCode`, `origin`, `destination`, and `departure`.

### Success response

```ts
{
  code: number;
  message: string;
  seatOperationResults: Array<{
    seatOperation: Array<{
      seatCode: string;
      selectedSegment: { origin: string; destination: string; departure: string };
      passengerIndex: number;
    }>;
    successful: boolean;
  }>;
}
```

---

## External dependencies (HTTP)

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| Sabre DC products seats | `CLIENTS.SABRE.URL` | `https://dc-cert.skyairline.com` | Reads current available/selected seats before adding seats, then posts the selected `seatOperations`. |

| Operation | Config key endpoint | Endpoint in QA | Notes |
|-----------|---------------------|----------------|-------|
| Get seats | `CLIENTS.SABRE.GET_SEATS.ENDPOINT` | `/v4/dc/products/seats` | Called before every add-seat request. Appends `?jipcc=<CLIENTS.SABRE.JIPCC>`. |
| Add seats | `CLIENTS.SABRE.ADD_SEATS.ENDPOINT` | `/v4/dc/products/seats` | Called only when `seatOperations` exists. Appends `?jipcc=<CLIENTS.SABRE.JIPCC>`. |

The QA config file is `configuration-qa-k8s/seat-details-ms.yml`. Secret values from YAML are intentionally not copied here.

---

## MongoDB database

Mongo configuration is loaded into `MONGO_URI`, `MONGO_USERNAME`, and `MONGO_PASSWORD`, but `PersistenceModule` has `MongooseModule.forFeature` commented out and no schema/gateway files exist. No source-confirmed collection is owned by this repo.

---

## Error Handling

| Source | Behavior |
|--------|----------|
| Sabre known response | `SabreHelper` maps configured Sabre exception tuples by `type`, `errorCode`, and `status` into internal codes such as validation, not found, business logic, or unexpected. |
| Network/timeout Axios error | `RetryHTTPInterceptor` retries up to 3 times for configured internet error domains, then returns HTTP 504 with code `-10`. |
| Sabre business/application error | `RetryHTTPInterceptor` converts `responseException.error.code` to an HTTP status using `ControllerHelper`; `BusinessLogic` and `Unexpected` currently map to HTTP `460`. |
| Controller-level error response | `SeatDetailsController` throws `HttpException` when the interactor returns `{ error: ... }`. |

---

## Main flow

```mermaid
sequenceDiagram
    participant BKG as booking-management
    participant SSD as services-seat-detail-ms
    participant SAB as Sabre DC products seats

    BKG->>SSD: POST /v1/seat-details/add { seatOperations } + session headers
    SSD->>SAB: GET /v4/dc/products/seats?jipcc=<JIPCC>
    SAB-->>SSD: seatsItineraryParts, selectedSeats

    alt seatOperations missing/null
        SSD-->>BKG: { code: 0, message: "Ok." }
    else seatOperations present
        SSD->>SSD: remove temporary seatInf from every operation
        SSD->>SAB: POST /v4/dc/products/seats?jipcc=<JIPCC> { seatOperations }
        SAB-->>SSD: seatOperationResults
        SSD-->>BKG: { code, message, seatOperationResults }
    end
```

---

## Source Structure

```text
src/microservice/
├── main.ts                                      # starts MicroserviceCore app as seat-details-ms
├── app.module.ts                                # loads config from MicroserviceCore
├── user-interface/
│   ├── controllers/seat-details.controller.ts   # POST /v1/seat-details/add
│   └── decorators/request-headers.decorator.ts  # validates required headers
├── application-core/seats/add/
│   ├── interactors/add-seats.interactor.ts      # availability check + add seats call
│   └── dto/add-seats.dto.ts                     # request/response validation contracts
└── infraestructure/
    ├── microservice-clients/http/sabre/         # Sabre DC client, helper and response types
    ├── microservice-clients/interceptors/       # retry/error mapping interceptor
    └── persistence/persistence.module.ts        # currently no registered schemas
```

---

## Local setup

```bash
npm install
npm run start:dev   # PORT=3000, APPLICATION_CONFIG_SERVER=http://localhost:8888
npm test
npm run build
```

Runtime configuration comes from `configuration-qa-k8s/seat-details-ms.yml` through `@skyairline/lib-microservice-core`.

---

## Special Notes

- The public repo name is `services-seat-detail-ms`, but runtime/config identity is `seat-details-ms`.
- `booking-management` is the confirmed caller in source and SkyDocs. Its QA config points `CLIENTS.SEAT_DETAILS.URL` to `http://services-seat-detail-ms-auto-deploy.services-seat-detail-ms.svc.cluster.local:3000` and endpoint `/v1/seat-details/add`.
- `HomeController` exists in source, but `UserInterfaceModule` only registers `SeatDetailsController`; `HomeController` is not active unless the module is changed.
- README is still the NestJS starter template and does not describe the business contract.

---

## Detected Problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | `SabreClient` catches non-Axios errors and then returns `undefined`, so `AddSeatsInteractor` can continue with an undefined Sabre response and may fail later with a less useful error. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts` | Throw a normalized `HttpException` or typed error for every catch path. |
| Medium | `HTTPCLIENT_TIMEOUT` is read from config but ignored; timeout is hardcoded to `100000`. | `src/microservice/infraestructure/configuration/http.configuration.ts` | Use the configured timeout, with an explicit default if the config is absent. |
| Medium | Product logs print full request headers and seat payloads, including session context IDs. | `SabreClient._getAvailableSeats`, `SabreClient._addSeatsToBooking`, `AddSeatsInteractor.execute`, `SeatDetailsController.addSeats` | Redact sensitive/session headers and avoid logging full payloads in normal runtime. |
| Medium | `seatInf` is deleted by mutating the incoming payload. | `AddSeatsInteractor.deleteSeatsInf` | Return a copied payload without `seatInf` to avoid side effects in callers/tests. |
| Low | `PersistenceModule` keeps Mongo/Mongoose scaffolding but has no registered schemas or gateways. | `src/microservice/infraestructure/persistence/persistence.module.ts` | Remove unused persistence setup or add the missing collection ownership if it is expected. |
