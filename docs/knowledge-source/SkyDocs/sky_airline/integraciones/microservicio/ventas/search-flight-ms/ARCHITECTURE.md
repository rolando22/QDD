# search-flight-ms
> Versión: 2.0.0 | Última actualización: 03-05-2026

Ejecuta la búsqueda de vuelos contra Sabre/DC para venta inicial y administración de reserva. Recibe criterios de ruta, fecha, pasajeros y etapa, adapta el payload al formato requerido por Sabre, reusa o propaga la sesión Sabre para MMB y devuelve ofertas agrupadas por vuelo, tarifa y disponibilidad para los flujos de compra.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `booking-management` (HTTP, validación de disponibilidad), frontends o BFFs de venta que ejecutan búsqueda inicial o MMB.
- **Llamo a**: Sabre/DC `products/air/search` para `IS`; Sabre/DC `pnr/exchange/products/air/search` para `MMB`.
- **Downstream de mí**: no persiste datos en el código actual; aunque el YAML contiene configuración de cache Mongo, no hay módulo/import/schema/gateway que la use.


## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: `@nestjs/axios` 2.0.0 + `@skyairline/sabre-session-manager-client` 1.1.7
- Auth: `AuthCloudGuard` global + scope `read:search-flight`
- Base de datos: Mongoose está declarado y existe `PersistenceConfiguration`, pero no se importa `MongooseModule` ni hay schemas/gateways
- Mensajería: no se detectan consumers/publishers reales
- Puerto local: 3000
- Config QA: `<workspace>/configuration-qa-k8s/search-flight-ms.yml`

## Use Cases

| Interactor | Trigger | Descripción |
|------------|---------|-------------|
| `SearchFlightInteractor` | `POST /v1/product/search-flight?stage=IS|MMB` | Valida y muta el payload de búsqueda, llama Sabre/DC con endpoint según etapa, transforma errores Sabre a contrato interno, agrupa ofertas de venta inicial por vuelo/tarifa y adjunta alternativas de fecha cuando Sabre las entrega. |
| `HandleSearchFlightPayload` | Interno antes de llamar a Sabre | Convierte `origin/destination/departureDate` a `from/to/when`. Para `IS` agrega `additionalParameters.priceBreakdownByPassengerType=true`. Para `MMB` muta `body.searchCriteria.itineraryParts`. |
| `HandleSearchFlightResponse` | Interno para etapa distinta de `MMB` | Agrupa `unbundledOffers` por número de vuelo y salida de conexión, arma `fares[]` por `fareBasis`, calcula total por cantidad de pasajeros y conserva `shoppingBasketHashCode`, `brandId` y seats remaining. |
| `HandleAlternateDateOffer` | Interno si Sabre devuelve `unbundledAlternateDateOffers` | Toma hasta 4 alternativas por ida/vuelta y las reduce a segmento, precio base/impuestos/total y disponibilidad. |

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/product/search-flight?stage=IS` | `AuthCloudGuard` + `read:search-flight` | Búsqueda inicial. Requiere headers `x-client-id` y `x-jipcc`; no requiere `x-session-context-id`. Devuelve `X-session-context-id` en header de respuesta cuando Sabre lo entrega. |
| `POST` | `/v1/product/search-flight?stage=MMB` | `AuthCloudGuard` + `read:search-flight` | Búsqueda en administración/exchange. Requiere `x-client-id`, `x-jipcc` y normalmente `x-session-context-id`; usa el endpoint Sabre de PNR exchange. |

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre/DC search IS | `CLIENT_SABRE.BASE_URI` + `CLIENT_SABRE.IS.ENDPOINT` | `https://dc-cert.skyairline.com/v4/dc/products/air/search?jipcc=<x-jipcc>` | Cuando `stage=IS`; usa `x-client-id` y crea/recibe contexto de sesión desde `sabreDcClientWithContext`. |
| Sabre/DC search MMB | `CLIENT_SABRE.BASE_URI` + `CLIENT_SABRE.MMB.ENDPOINT` | `https://dc-cert.skyairline.com/v4/dc/pnr/exchange/products/air/search?jipcc=<x-jipcc>` | Cuando `stage=MMB`; agrega `X-session-context-id` recibido del caller. |

## Variables de entorno relevantes

```bash
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
CLIENT_SABRE.BASE_URI
CLIENT_SABRE.AUTORIZATION.AUTH_ENDPOINT
CLIENT_SABRE.AUTORIZATION.HEADER_TOKEN
CLIENT_SABRE.AUTORIZATION.GRANT_TYPE
CLIENT_SABRE.IS.ENDPOINT
CLIENT_SABRE.MMB.ENDPOINT
CACHE.CACHE_ENABLED
CACHE.MAX_AGE
CACHE.STALE_WHILE_REVALIDATE
CACHE.MAX_AGE_PER_MIN_SEATS_REMAINING
EXCEPTIONS
```

## Flujo principal

```mermaid
sequenceDiagram
    participant Caller as Front/BFF/booking-management
    participant MS as search-flight-ms
    participant SAB as Sabre/DC

    Caller->>MS: POST /v1/product/search-flight?stage=IS|MMB
    MS->>MS: Valida headers x-client-id, x-jipcc y x-session-context-id opcional
    MS->>MS: Cambia itineraryParts origin/destination/departureDate a from/to/when
    alt stage=IS
        MS->>MS: Agrega priceBreakdownByPassengerType=true
        MS->>SAB: POST /v4/dc/products/air/search?jipcc=<x-jipcc>
        SAB-->>MS: unbundledOffers + session context + alternate dates
        MS->>MS: Agrupa ofertas por vuelo/conexión y fareBasis
        opt alternate dates
            MS->>MS: Reduce hasta 4 alternativas por ida/vuelta
        end
    else stage=MMB
        MS->>SAB: POST /v4/dc/pnr/exchange/products/air/search?jipcc=<x-jipcc> con X-session-context-id
        SAB-->>MS: bundledOffers + session context
        MS->>MS: Devuelve respuesta Sabre casi directa
    end
    MS-->>Caller: 200 + body sin xSessionContextId + header X-session-context-id
```

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables locales: `.env.local` usa `APPLICATION_CONFIG_SERVER=http://localhost:8888`, `APPLICATION_ENV=development` y valores Mongo/Rabbit locales aunque el código actual no usa Rabbit y no importa persistencia.

## Notas especiales

- El `ResponseHeaderInterceptor` mueve `xSessionContextId` del body al header `X-session-context-id`.
- El query `stage` decide el endpoint Sabre, pero el DTO solo declara `@IsString`; el enum existe (`IS`, `MMB`) pero no se usa como validación fuerte.
- `EXCEPTIONS` en YAML contiene el catálogo usado para mapear errores Sabre por `type`, `errorCode` y `status`.
- El YAML define `buttercms` y cache Mongo con feature flags, pero no se encontraron llamadas ButterCMS ni uso efectivo de cache/persistencia en `src`.

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El YAML QA contiene token ButterCMS, Basic token Sabre y credenciales Mongo en claro. | `configuration-qa-k8s/search-flight-ms.yml` | Mover secretos a Secret/ExternalSecret y dejar referencias. |
| Media | `stage` no está restringido a `IS`/`MMB`; cualquier string distinto de `MMB` cae al endpoint de IS. | `src/microservice/application-core/search/dto/search-flight-query.dto.ts:4` y `handle-mmb-request.ts:56` | Usar `@IsEnum(STAGE)` o rechazar etapas no soportadas. |
| Media | Cache/Mongo/ButterCMS aparecen configurados pero no se usan en el código actual, lo que puede crear expectativas operativas falsas. | `src/microservice/app.module.ts`, `configuration-qa-k8s/search-flight-ms.yml` | Eliminar config muerta o reactivar el módulo real con documentación de comportamiento. |
| Media | El cliente busca `headers['X-session-context-id']`; si Axios normaliza a minúsculas puede no devolver el contexto al caller. | `src/microservice/infraestructure/microservice-clients/http/sabre-client/client/sabre-connect.ts:55` | Leer también `headers['x-session-context-id']` y normalizar. |
| Baja | En errores se ejecuta `console.log('error', error)` además del logger. | `src/microservice/infraestructure/microservice-clients/http/sabre-client/client/sabre-connect.ts:64` | Remover `console.log` o reemplazar por logging estructurado sin datos sensibles. |
