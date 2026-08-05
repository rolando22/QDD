# itinerary-part-detail-bl
> Version: 1.6.0 | Ultima actualizacion: 05-05-2026

Capa de negocio que prepara la busqueda de itinerarios antes de exponerla a flujos de venta, corporativo y cambio de reserva. Valida origen/destino, aplica reglas de pasajeros, obtiene promocodes corpo, llama a `search-flight-ms`, completa marcas/tarifas faltantes y conserva credenciales de sesion Sabre para que otros pasos puedan recuperar el contexto.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `exchange-bl` (HTTP `POST /v1/search/flight` para MMB/exchange), `initial-sale-registry-management` (HTTP `GET /v1/credential-store/:hash`), flujos de venta inicial que necesiten el BL de itinerary/search
- **Llamo a**: `search-flight-ms` (HTTP `POST /v1/product/search-flight`), `atos-validation-ms` (HTTP `GET /v1/RetrieveStation`), `incentives-engine` (HTTP `GET /incentives`), `brand-products-ms` (HTTP `POST /v1/products/brand`)

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB `sabre-cache-manager` en QA, colecciones `searchs` y `sabre-credential-store`
- Cache: `@nestjs/cache-manager` para brand products y Mongo para busquedas Sabre
- Mensajeria: sin consumers/publishers RabbitMQ; `@nestjs/microservices` aparece por dependencias
- Auth: `@skyairline/lib-auth` como `APP_GUARD`
- Puerto local: 3001

---

## Use Cases

| Interactor | Trigger | Descripcion |
|-----------|---------|-------------|
| `SearchFlightInteractor` | `POST /v1/search/flight?stage=IS|MMB` | Orquesta validacion de estaciones, reglas de pasajeros, llamada a `search-flight-ms`, descuentos por promocode, normalizacion de bundles/marca y puntualidad BR. |
| `FlightCacheInteractor` | `SabreCacheInterceptor` | Genera la llave de busqueda, guarda respuestas en Mongo y calcula expiracion por menor cantidad de asientos restante. |
| `SabreCredentialStoreInteractor` | `GET /v1/credential-store/:hash` y flujo con promocode | Guarda y recupera `{ x_client_id, x_session_context_id }` para que otro servicio continue una sesion Sabre usando un hash. |

---

## HTTP API

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `POST` | `/v1/search/flight?stage=IS` | `AuthCloudGuard` + scope `read:itinerary-part` | Busqueda de venta inicial. Valida estaciones por `atos-validation-ms`, reglas de CHD/INF/PET, incentivos corpo, cache y enriquecimiento de bundles. |
| `POST` | `/v1/search/flight?stage=MMB` | `AuthCloudGuard` + scope `read:itinerary-part` | Busqueda para manage booking/exchange. Propaga `x-session-context-id` a `search-flight-ms` y no ejecuta normalizacion IS. |
| `GET` | `/v1/credential-store/:hash` | `AuthCloudGuard` global; scope `read:search-flight` comentado | Recupera credenciales Sabre almacenadas por hash. |

Headers relevantes: `x-client-id`, `x-jipcc`, `x-session-context-id` y `homemarket`. Si `x-jipcc` falta o no es valido, usa `JIPCC` de config y cae a `H2DC`.

---

## Base de datos MongoDB

| Coleccion | Campos principales | Uso |
|-----------|-------------------|-----|
| `searchs` | `first_origin`, `first_destination`, `first_departure`, `second_origin`, `second_destination`, `second_departure`, `passengers`, `currency`, `point_of_sale`, `data`, `expires_at`, `max_age`, `stale_while_revalidate` | Cache de respuestas IS de busqueda para reducir llamadas a Sabre/search-flight. |
| `sabre-credential-store` | `hash`, `x_client_id`, `x_session_context_id`, `created_at` | Guarda el contexto Sabre asociado a un hash retornado cuando hay promocodes/descuento. |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuando lo llama |
|----------|----------------|-----------|-----------------|
| `search-flight-ms` | `CLIENTS.SEARCH_FLIGHT.URL` | `http://search-flight-ms-auto-deploy.search-flight-ms.svc.cluster.local:3000` | Ejecuta la busqueda real en `/v1/product/search-flight?stage=IS|MMB`. |
| `atos-validation-ms` | `CLIENTS.ATOS_VALIDATION_MS.URL` | `http://atos-validation-ms-auto-deploy.atos-validation-ms.svc.cluster.local:3000` | Valida origen y destino con `/v1/RetrieveStation?stn=<IATA>` antes de buscar en IS. |
| `incentives-engine` | `CLIENTS.INCENTIVE_ENGINE.URL` | `http://incentives-engine-auto-deploy.incentives-engine.svc.cluster.local:3000` | Genera promocode corpo cuando el request trae `corpo` y no trae `promoCodes`. |
| `brand-products-ms` | `CLIENTS.BRAND_PRODUCT_MS.URL` | `http://brand-products-ms-auto-deploy.brand-products-ms.svc.cluster.local:3000` | Obtiene marcas esperadas para completar bundles faltantes y marcar disponibilidad por fare. |

---

## Variables de entorno

```text
APPLICATION_CONFIG_SERVER
APPLICATION_ENV
PORT
JIPCC
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
CACHE.CACHE_ENABLED
CACHE.MAX_AGE
CACHE.STALE_WHILE_REVALIDATE
CACHE.DB_URI
CACHE.DB_USERNAME
CACHE.DB_PASSWORD
CACHE.MAX_AGE_PER_MIN_SEATS_REMAINING
FLIGHT_CACHE_TTL
FLIGHT_CACHE_MAX
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Caller as Front/BL caller
    participant ITI as itinerary-part-detail-bl
    participant ATOS as atos-validation-ms
    participant INC as incentives-engine
    participant SFM as search-flight-ms
    participant BR as brand-products-ms
    participant DB as Mongo cache

    Caller->>ITI: POST /v1/search/flight?stage=IS
    ITI->>DB: busca cache por ruta/fecha/pax
    alt cache vigente sin promocode
        DB-->>ITI: respuesta cacheada
        ITI-->>Caller: itinerarios + isCache
    else cache ausente o vencida
        ITI->>ATOS: GET /v1/RetrieveStation?stn=origin/destination
        ITI->>ITI: valida CHD/INF/PET y stage
        opt request corpo sin promoCodes
            ITI->>INC: GET /incentives
            INC-->>ITI: promocode
        end
        ITI->>SFM: POST /v1/product/search-flight?stage=IS
        SFM-->>ITI: itineraryParts + x-session-context-id
        ITI->>BR: POST /v1/products/brand
        ITI->>ITI: completa bundles faltantes, normaliza airlineCode y puntualidad BR
        ITI->>DB: guarda search y opcional credential-store
        ITI-->>Caller: itinerarios normalizados + hash opcional
    end
```

Para `stage=MMB`, el servicio no ejecuta validacion de estaciones ni normalizacion de bundles: pasa el request a `search-flight-ms` con `x-session-context-id` y devuelve la respuesta.

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/itinerary-part-detail-bl.yml`.

---

## Notas especiales

- El YAML conserva metadatos `princing-fares-bl`, pero el repo y deployment actual son `itinerary-part-detail-bl`.
- `initial-sale-registry-management` apunta al endpoint `/v1/credential-store/`, no al search principal, para recuperar contexto Sabre por hash.
- `exchange-bl` configura este servicio como `client.itinerary_part` para busquedas MMB en `/v1/search/flight`.
- `CACHE.CACHE_ENABLED=false` en QA no desactiva la escritura de cache: el interceptor evita servir cache, pero igualmente guarda respuestas IS.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `CredentialStoreController` tiene el scope `read:search-flight` comentado; queda solo el guard global sin scope especifico para leer credenciales Sabre. | `credential-store.controller.ts` | Rehabilitar scope o documentar un scope equivalente. |
| Alta | `HandleBundle` consulta `brand-products-ms` con `bookingDate: '2025-03-31'` hardcodeado y genera fares faltantes con montos `11111` y hash `1234567`. | `handle-bundle.ts` | Mover fecha/montos a regla explicita o evitar objetos ficticios en respuesta productiva. |
| Media | `SearchGateway.updateSearchData` recibe `timePerMinSeatsRemaining` pero calcula `expires_at` usando `CACHE.MAX_AGE`, no el max age dinamico. | `search.gateway.ts` | Usar el valor dinamico en `expires_at` o renombrar el comportamiento. |
| Media | `HandleValidationOfChildPax.isDomestic` destructura aeropuertos sin validar si existen en el mock local. | `handle-validation-of-child-pax.ts` | Manejar aeropuerto no encontrado antes de leer `country`. |
| Baja | Hay logs de errores HTTP completos y secretos operativos en YAML QA (`x_api_key`, `authorization`, ButterCMS/Mongo). | clients/YAML QA | Sanitizar logs y mover secretos a secret manager. |
