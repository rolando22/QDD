# aero-path-ways-ms
> Versión: 2.0.1 | Última actualización: 01-05-2026

Servicio maestro de aeropuertos y rutas disponibles para los canales de venta. Entrega listas de
aeropuertos filtradas por canal/homemarket, administra aeropuertos y mantiene combinaciones origen
destino en MongoDB para que frontends y servicios de venta puedan construir flujos de búsqueda.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: MFEs de ancillaries/seats mediante `/aeropath/v1/aeropathways`, y consumidores internos que necesitan catálogo de aeropuertos o rutas.
- **Llamo a**: MongoDB Atlas `aero_pathways_qa_bd`; no tiene clientes HTTP externos activos.
- **Storage real**: colecciones `airports` y `routes`.
- **Downstream de mí**: pantallas y servicios que dependen de lista de aeropuertos/rutas para búsqueda y disponibilidad.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP server: NestJS REST
- Auth: `AuthCloudGuard` global + scopes de `@skyairline/lib-auth`; middleware adicional `x-api-key`/`authorization` solo para rutas `v1`
- Base de datos: MongoDB Atlas vía Mongoose 8.7.0
- Cache: `CacheModule` en memoria para listas de aeropuertos
- Config externa: `@skyairline/lib-microservice-core` + `ConfigurationScheduleModule`
- Puerto local: `3000` en `.env.local`

---

## Contratos HTTP

| Versión | Método | Ruta | Scope | Caso de uso |
|---------|--------|------|-------|-------------|
| v1 | `GET` | `/v1/aeropathways` | `read:get-airports` | Lista aeropuertos activos, filtrados por `channel`; query `type=all` incluye interline. |
| v1 | `POST` | `/v1/createAeropathways` | `write:aeropath` | Crea un aeropuerto en Mongo y limpia cache. |
| v1 | `PUT` | `/v1/aeropathways` | `write:aeropath` | Actualiza un aeropuerto buscando por `codes.findCode` y permitiendo cambiar a `codes.updateCode`. |
| v1 | `GET` | `/v1/getRoutesList` | `read:get-routes` | Lista rutas como pares `origin` + `destinations[]`. |
| v1 | `POST` | `/v1/aeropathways/routes` | `write:post-route` | Crea ruta nueva o agrega destinos no duplicados a una ruta existente. |
| v2 | `GET` | `/v2/airports` | `read:get-airports` | Lista aeropuertos incluyendo inactivos por diseño (`includeInactiveAirports = true`). |
| v2 | `POST` | `/v2/airports` | `write:aeropath` | Crea aeropuerto con response handler común. |
| v2 | `PATCH` | `/v2/airports/:code` | `write:aeropath` | Actualiza atributos de aeropuerto sin cambiar código, latitud ni longitud. |
| v2 | `GET` | `/v2/routes` | `read:get-routes` | Lista rutas. |
| v2 | `POST` | `/v2/routes` | `write:post-route` | Crea ruta o agrega destinos. |
| v2 | `PATCH` | `/v2/routes/:origin` | `write:post-route` | Reemplaza destinos de una ruta existente. |

---

## Modelo de Datos

### `airports`

| Campo | Uso |
|-------|-----|
| `code` | Código IATA de 3 letras. |
| `shortDescription`, `longDescription` | Nombres a mostrar. |
| `country`, `city`, `currency`, `zone` | Datos comerciales/geográficos. |
| `active` | Permite ocultar aeropuertos en v1 y en filtros normales. |
| `lat`, `lng` | Coordenadas. |
| `source` | Define si el aeropuerto entra en listas `sky` o `interline`. |
| `countryPriority`, `codePriority` | Se calculan también por agregación para ordenar la respuesta. |

### `routes`

| Campo | Uso |
|-------|-----|
| `origin` | ObjectId a `Airport`. |
| `destinations[]` | ObjectIds a `Airport`; se popula antes de responder. |

---

## Flujo Principal: Consulta de Aeropuertos

```mermaid
sequenceDiagram
    participant Caller as Front/servicio caller
    participant API as aero-path-ways-ms
    participant Cache as CacheModule
    participant DB as Mongo airports

    Caller->>API: GET /v1/aeropathways (channel, homemarket, type?)
    API->>API: Valida headers y scopes
    API->>Cache: get key por interline/channel/includeInactive
    alt cache miss
        API->>DB: aggregate airports source sky/interline
        DB-->>API: airports ordenados por país/código
        API->>API: Filtra active=false salvo v2 includeInactive
        API->>API: Aplica bloqueos por channel
        API->>Cache: set resultado con TTL
    end
    API-->>Caller: { code, message, airports[] }
```

---

## Flujo Principal: Mantención de Rutas

```mermaid
sequenceDiagram
    participant Caller as Admin/caller
    participant API as aero-path-ways-ms
    participant A as Mongo airports
    participant R as Mongo routes

    Caller->>API: POST /v2/routes { origin, destinations[] }
    API->>A: findByCode(origin)
    API->>A: findByCode(destinations)
    API->>R: findRouteByOrigin(origin)
    alt ruta existe
        API->>R: agrega solo destinos nuevos
    else ruta no existe
        API->>R: crea route con origin y destinations
    end
    API-->>Caller: route
```

---

## Reglas de Negocio

- `GET /v1/aeropathways` solo devuelve aeropuertos activos; `GET /v2/airports` fuerza inclusión de inactivos.
- `type=all` permite incluir aeropuertos con `source` `sky` e `interline`; sin ese query solo incluye `sky`.
- El filtro por canal usa `headers.channel` en mayúscula para la key de cache, pero compara contra la lista de bloqueos importada.
- Los canales bloqueados reales en código son `PORTALESTADO` y `PUBLICMARKET`; si no hay match de canal, retorna la lista sin bloquear.
- Crear ruta valida que el origen exista, que todos los destinos existan y que el origen no esté dentro de destinos.
- Si se crea una ruta para un origen ya existente, se agregan solo destinos nuevos; si todos ya existen, responde conflicto.
- `PATCH /v2/routes/:origin` reemplaza la lista completa de destinos por los códigos enviados.
- Cualquier create/update de aeropuerto limpia toda la cache.

---

## Configuración QA Relevante

| Config | Valor QA / Uso |
|--------|----------------|
| `swagger.server` | `https://aero-path-ways-ms-qa.skyairline.com/v1` |
| `env.mongodb_aero_pathways_uri` | Mongo Atlas QA para `aero_pathways_qa_bd` |
| `env.mongodb_aero_pathways_db` | `aero_pathways_qa_bd` |
| `env.airports_blocked_dto` | JSON de aeropuertos bloqueados por canal en config server |
| `env.routes_blocked_dto` | JSON de rutas bloqueadas por canal en config server, pero no se consume en código actual |
| `env.airports_cache_ttl` | `300000` |
| `.env.local MONGODB_URI` | Base64 de host/db usado por `PersistenceConfiguration` en desarrollo |

---

## Persistencia y Operaciones

| Gateway | Operaciones principales |
|---------|-------------------------|
| `AirportGateway` | `findAll(interline)`, `findByCode`, `findByCodes`, `create`, `update`, `updateByCode`. |
| `RouteGateway` | `findAll`, `create`, `findRoute`, `findRouteByOrigin`, `addDestinationsToRoute`, `updateDestinations`. |

`AirportGateway.findAll` usa agregación para filtrar `source` y ordenar con `countryOrder`/`codeOrderByCountry`.
`RouteGateway.findAll` popula `origin` y `destinations`, y el caso de uso ordena destinos con `destinationOrder`.

---

## Notas Especiales y Riesgos Detectados

| Severidad | Nota | Evidencia | Recomendación |
|-----------|------|-----------|---------------|
| Alta | El YAML QA expone usuario y password de Mongo Atlas en texto plano dentro de `env.mongodb_aero_pathways_uri`. | `configuration-qa-k8s/aero-path-ways-ms.yml` | Mover credenciales a secretos y dejar en config server solo referencias. |
| Media | `env.airports_blocked_dto` está configurado, pero `GetAeropathWays` usa el arreglo importado `airports_blocked_dto`; cambios de config server no aplican sin deploy. | `get-airport-list.ts`, `airports-blocked.ts` | Leer y parsear `BLOCKED_AIRPORTS_DTO` desde `ConfigService` o eliminar la config no usada. |
| Media | `routes_blocked_dto` existe en QA pero no hay uso en los casos de ruta. | YAML QA y `rg routes_blocked` | Confirmar si el bloqueo de rutas debe aplicarse; hoy se documenta como config inactiva. |
| Media | Middleware `AuthMessageMiddleware` exige `x-api-key` y `authorization` solo para `v1`; v2 queda con `AuthCloudGuard` global y scopes, sin ese check adicional. | `app.module.ts`, `user-interface.module.ts` | Validar si v2 debe replicar la misma exigencia operacional de headers. |
| Baja | Hay `console.log` en cache y gateway de consulta, incluido `[DB QUERY] findAll ejecutado`. | `AeropathwaysCacheService`, `AirportGateway` | Reemplazar por logger estructurado o bajar ruido operativo. |

---

## Lecturas Realizadas

- `README.md`: plantilla GitLab sin contexto de negocio.
- `configuration-qa-k8s/aero-path-ways-ms.yml`: Mongo, bloqueos por canal y cache TTL.
- Controllers: `aero-path-ways.controller.ts`, `routes.controller.ts`, `v2/airports.controller.ts`, `v2/routes.controller.ts`.
- Casos de uso: list/create/update aeropuertos, list/create/update rutas, cache.
- Persistencia: schemas `airports`, `routes`; gateways `AirportGateway`, `RouteGateway`.
- Auth/config: `AuthMessageMiddleware`, `AuthCloudGuard` global, `PersistenceConfiguration`, `.env.local`.
