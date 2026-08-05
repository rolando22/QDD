# services-availability-ms
> Versión: 1.5.0 | Última actualización: 03-05-2026

Integra la cotización de ancillaries con Sabre/DC. Toma solicitudes internas de disponibilidad de servicios, arma los contratos que Sabre espera para venta inicial, administración de reserva y exchange, conserva o crea contexto de sesión cuando corresponde y devuelve una respuesta normalizada para la capa de negocio `services-availability-bl`.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `services-availability-bl` (HTTP), callers internos que todavía consuman endpoints legacy directos.
- **Llamo a**: Sabre/DC `ancillaries/shop`, Sabre/DC `pnr/mto/ancillaries`, Sabre/DC `pnr/mto/products/ancillaries`, Sabre/DC `pnr/exchange/products/ancillaries`, Sabre Airline Platform sessionless `v1/dc/ancillaries/shop`.
- **Upstream mío**: `services-availability-bl` decide qué rama usar según `stage` y luego filtra/cuenta/persiste el resultado.


## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: `@nestjs/axios` 2.0.0 + `@skyairline/sabre-session-manager-client` 1.1.7
- Base de datos: no usa schemas/gateways locales aunque declara Mongoose como dependencia
- Mensajería: no se detectan consumers/publishers reales
- Auth: sin guard visible en controller
- Puerto local: 3000
- Config QA: `<workspace>/configuration-qa-k8s/services-availability-ms-qa.yml`

## Use Cases

| Interactor | Trigger | Descripción |
|------------|---------|-------------|
| `ServicesAvailabilityInteractor` | `POST /v1/shopping/ancillaries/sabre/dc` y `POST /v1/services/sabre/dc/exchange/add` | Transforma una request interna de venta inicial al contrato legacy DC `request.context/itinerary/passengers`, llama Sabre y normaliza los `travelPartOffers` en ancillaries por segmento e itinerario. |
| `ServicesAvailabilityStatelessInteractor` | `POST /v2/shopping/ancillaries/sabre/dc` | Transforma venta inicial al contrato sessionless nuevo: segmentos `SEG-*`, pasajeros `PAX-*`, fareInfos por fare basis/brand y `clientContext` por punto de venta; luego vuelve a formato legacy esperado por `services-availability-bl`. |
| `ServicesAvailabilityMtoInteractor` | `GET /v1/shopping/services/sabre/dc/mto?pnr=` | Primero recupera PNR para obtener `X-session-context-id`, después consulta productos ancillaries MTO con esa sesión y transforma el resultado a ancillaries por segmento/itinerario. |
| `ServicesAvailabilityExchangeInteractor` | `GET /v1/shopping/services/sabre/dc/exchange?sessionID=` | Usa un `sessionID` recibido por query para cotizar ancillaries durante exchange y aplica la misma transformación que MTO. |

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/shopping/ancillaries/sabre/dc` | Sin guard visible | Cotización legacy de venta inicial contra `https://dc-cert.skyairline.com/v4/dc/ancillaries/shop?jipcc=H2DC`. |
| `POST` | `/v2/shopping/ancillaries/sabre/dc` | Sin guard visible | Cotización stateless de venta inicial contra `https://airline.api.cert.platform.sabre.com/v1/dc/ancillaries/shop`; obtiene token sessionless con `fetchSessionlessToken('STATELESS')`. |
| `GET` | `/v1/shopping/services/sabre/dc/mto?pnr=<pnr>` | Sin guard visible | Flujo MTO: obtiene PNR y luego productos ancillaries usando el header de contexto de sesión devuelto por Sabre. |
| `GET` | `/v1/shopping/services/sabre/dc/exchange?sessionID=<id>` | Sin guard visible | Cotiza ancillaries para exchange con una sesión Sabre ya existente. |
| `POST` | `/v1/services/sabre/dc/exchange/add` | Sin guard visible | Reusa el interactor legacy de venta inicial; el nombre sugiere add/exchange pero el código no llama al endpoint Sabre de add ni usa session context. |

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre/DC initial sale legacy | `SERVICES_AVAILABILITY_INITIAL_SALE_SABRE_URI` | `https://dc-cert.skyairline.com` + `/v4/dc/ancillaries/shop?jipcc=H2DC` | `POST /v1/shopping/ancillaries/sabre/dc` y `POST /v1/services/sabre/dc/exchange/add`. |
| Sabre Airline Platform stateless | `NEW_STATELESS_URI` | `https://airline.api.cert.platform.sabre.com` + `/v1/dc/ancillaries/shop` | `POST /v2/shopping/ancillaries/sabre/dc`, con bearer obtenido por session manager. |
| Sabre/DC get PNR | `GET_PNR_SABRE_URI` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/mto/ancillaries?jipcc=H2DC&pnr=` | Primer paso de MTO para recuperar datos y headers de sesión. |
| Sabre/DC MTO products | `SERVICES_AVAILABILITY_MTO_SABRE_URI` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/mto/products/ancillaries?jipcc=H2DC` | Segundo paso de MTO, usa `X-session-context-id` tomado del get PNR. |
| Sabre/DC exchange products | `SERVICES_AVAILABILITY_EXCHANGE_SABRE_URI` | `https://dc-cert.skyairline.com` + `/v4/dc/pnr/exchange/products/ancillaries?jipcc=H2DC` | Cotización de exchange usando `sessionID` de query como `X-session-context-id`. |

## Variables de entorno relevantes

```bash
HTTPCLIENT_TIMEOUT
NEW_STATELESS_URI
NEW_STATELESS_ENDPOINT
BRAND_CODES
FARE_BASIS_CODES
OAC
SERVICES_AVAILABILITY_INITIAL_SALE_SABRE_URI
SERVICES_AVAILABILITY_INITIAL_SALE_SABRE_ENDPOINT
SERVICES_AVAILABILITY_INITIAL_SALE_SABRE_JIPCC
SERVICES_AVAILABILITY_MTO_SABRE_URI
SERVICES_AVAILABILITY_MTO_SABRE_ENDPOINT
SERVICES_AVAILABILITY_MTO_SABRE_JIPCC
SERVICES_AVAILABILITY_EXCHANGE_SABRE_URI
SERVICES_AVAILABILITY_EXCHANGE_SABRE_ENDPOINT
SERVICES_AVAILABILITY_EXCHANGE_SABRE_JIPCC
GET_PNR_SABRE_URI
GET_PNR_SABRE_ENDPOINT
GET_PNR_SABRE_JIPCC
```

## Flujo principal

```mermaid
sequenceDiagram
    participant BL as services-availability-bl
    participant MS as services-availability-ms
    participant SM as sabre-session-manager-client
    participant SAB as Sabre/DC

    alt Venta inicial stateless
        BL->>MS: POST /v2/shopping/ancillaries/sabre/dc
        MS->>MS: Construye SEG/PAX/IP/fareInfos y OAC por pointOfSale
        MS->>SM: fetchSessionlessToken("STATELESS")
        SM-->>MS: accessToken
        MS->>SAB: POST /v1/dc/ancillaries/shop
        SAB-->>MS: offers + ancillaries + passengers
        MS->>MS: Reconvierte a formato legacy por segmento/portion
        MS-->>BL: { itineraryParts[] }
    else MTO por PNR
        BL->>MS: GET /v1/shopping/services/sabre/dc/mto?pnr=
        MS->>SAB: GET /v4/dc/pnr/mto/ancillaries
        SAB-->>MS: PNR + headers con X-session-context-id
        MS->>SAB: GET /v4/dc/pnr/mto/products/ancillaries
        SAB-->>MS: ancillaries y ancillaryGroups
        MS->>MS: Match por travelPart Segment/ItineraryPart
        MS-->>BL: { itineraryParts[] }
    else Exchange
        BL->>MS: GET /v1/shopping/services/sabre/dc/exchange?sessionID=
        MS->>SAB: GET /v4/dc/pnr/exchange/products/ancillaries
        SAB-->>MS: ancillaries y ancillaryGroups
        MS-->>BL: { itineraryParts[] }
    end
```

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/services-availability-ms-qa.yml`.

## Notas especiales

- `POST /v2/shopping/ancillaries/sabre/dc` es el camino que usa `services-availability-bl` para `INITIAL_SALE` según su YAML QA; el endpoint legacy v1 sigue publicado.
- El stateless interactor usa OAC por `pointOfSale`; si falta el país, cae a `CL`.
- El flujo MTO depende de que `GetPnrClient` reciba el header `X-session-context-id`; el código lo busca con esa capitalización exacta.
- El response normalizado usa `availableInventory ?? 999`, por lo que ausencia de inventario desde Sabre se interpreta como disponibilidad alta.

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | Los endpoints no tienen guard visible y exponen cotización Sabre por PNR/sessionID. | `src/microservice/user-interface/controllers/services-availability.controller.ts` | Agregar guard/API key o documentar que el aislamiento se resuelve fuera del servicio. |
| Alta | Los errores de Sabre agregan `sabreCookies` al detalle devuelto/logueado. | `src/microservice/application-core/services-availability/uses-cases/services-availability.interactor.ts`, `services-availability-mto.interactor.ts`, `services-availability-exchange.interactor.ts` | No propagar cookies/session headers en errores de API ni logs. |
| Media | `POST /v1/services/sabre/dc/exchange/add` no usa el flujo exchange ni session context; llama al interactor legacy de venta inicial. | `src/microservice/user-interface/controllers/services-availability.controller.ts:79` | Confirmar si el endpoint está vigente; si es exchange real, usar cliente/contexto de exchange. |
| Media | `GetAncillariesClient` lee `responseHeaders['X-session-context-id']`; en Axios/Node los headers suelen normalizarse a minúsculas. | `src/microservice/infraestructure/microservice-clients/http/get-ancillaries-mto.client.ts:25` | Leer ambas variantes o normalizar headers antes de usarlos. |
| Media | `availableInventory` faltante se convierte en `999`, lo que puede ocultar falta de inventario real. | `services-availability-mto.interactor.ts`, `services-availability-exchange.interactor.ts`, `services-availability-stateless.interactor.ts` | Usar un valor semántico explícito o preservar `undefined` y dejar que el BL/caller decida. |
