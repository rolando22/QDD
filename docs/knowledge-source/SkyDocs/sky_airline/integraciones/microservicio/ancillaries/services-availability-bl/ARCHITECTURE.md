# services-availability-bl
> Versión: 1.5.0 | Última actualización: 03-05-2026

Entrega la cotización de ancillaries para venta inicial, administración de reserva, web check-in y aeropuerto. Recibe el contexto de viaje, consulta disponibilidad/precios en Sabre a través de `services-availability-ms`, filtra los servicios por etapa y moneda, recalcula seguros cuando corresponde y devuelve una estructura usable por los frontends y por validaciones posteriores.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `ancillaries-availability` (HTTP `POST /v1/shopping/services`), `initial-sale-registry-management` (HTTP, validación de ancillaries).
- **Llamo a**: `services-availability-ms` (HTTP, disponibilidad Sabre), `insurance-bl` (HTTP, precio real del seguro cuando el ancillary de seguro está disponible).
- **Downstream de mí**: MongoDB `services_availability_qa_db`, colección `servicesavailabilities`, donde guarda el hash de la estructura tarifaria.


## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB via Mongoose 8.7.0, colección `servicesavailabilities`
- HTTP: `@nestjs/axios` 2.0.0 con timeout QA de 120000 ms
- Auth: sin guard activo visible en controller
- Puerto local: 3000
- Config QA: `<workspace>/configuration-qa-k8s/services-availability-bl-qa.yml`

## Use Cases

| Interactor | Trigger | Descripción |
|------------|---------|-------------|
| `ServicesAvailabilityInteractor` | `POST /v1/shopping/services` | Valida `pointOfSale`, `currency` y `stage`; consulta Sabre vía `services-availability-ms`; filtra ancillaries por etapa, código y moneda; recalcula seguros; genera un hash SHA-256 de tarifas y lo persiste. |
| `ServicesAvailabilityByHashInteractor` | `GET /v1/shopping/services/sabre/byHash?hashID=` | Recupera desde Mongo la estructura tarifaria guardada para un `hashID`; se usa para revalidar o reconstruir la cotización seleccionada. |

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/shopping/services` | Sin guard visible | Cotiza ancillaries por contexto. Para `INITIAL_SALE` requiere `itineraryParts` y `passengers`; para `MANAGE_MY_BOOKING`, `WEB_CHECK_IN`, `AIRPORT` o `EXCHANGE` acepta `pnr`, aunque el interactor solo implementa ramas para `MANAGE_MY_BOOKING` y `AIRPORT`. |
| `GET` | `/v1/shopping/services/sabre/byHash?hashID=<hash>` | Scope comentado | Devuelve `{ data }` con la tarifa persistida para el hash. El decorador `@Scopes('read:hash-services')` está comentado. |

## Base de datos MongoDB

| Colección | Campos principales | Uso |
|-----------|-------------------|-----|
| `servicesavailabilities` | `hashID (String)`, `itineraryParts[]` con segmentos, ancillaries por tramo/itinerario, pasajeros y precios | Cachea de forma idempotente la estructura tarifaria reducida. `createNonDuplicate` evita duplicar documentos con el mismo `hashID`. |

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `services-availability-ms` | `SERVICES_AVAILABILITY_MS_URI` | `http://services-availability-ms-auto-deploy.services-availability-ms.svc.cluster.local:3000` | Siempre que debe obtener disponibilidad Sabre. Usa `POST /v2/shopping/ancillaries/sabre/dc` para `INITIAL_SALE` y `GET /v1/shopping/services/sabre/dc/mto?pnr=` para `MANAGE_MY_BOOKING`/`AIRPORT`. |
| `insurance-bl` | `INSURANCE_BL_URI` | `http://insurance-bl-auto-deploy.insurance-bl.svc.cluster.local:3000` | Solo si la respuesta incluye un ancillary de seguro configurado para la etapa. Llama `POST /v1/insurance/prices` con header `homemarket=<pointOfSale>`. |

## Variables de entorno relevantes

```bash
MONGO_URI
HTTPCLIENT_TIMEOUT
SERVICES_AVAILABILITY_MS_URI
SERVICES_AVAILABILITY_MS_INITIAL_SALE_ENDPOINT
SERVICES_AVAILABILITY_MS_MTO_ENDPOINT
SERVICES_AVAILABILITY_MS_X_API_KEY
SERVICES_AVAILABILITY_MS_AUTHORIZATION
INSURANCE_BL_URI
INSURANCE_BL_ENDPOINT
BAGGAGE_CODES
SPECIAL_BAGGAGE_CODES
CABIN_INSTRUMENT_CODES
BAGGAGE_INSTRUMENT_CODES
CARRY_ON_CODES
CARRY_ON_MIA_CODES
SEAT_ASSIGNMENT_CODES
STARPASS_CODES
CABIN_PET_CODES
BAGGAGE_PET_CODES
INSURANCE_CODES
UNACCOMPANIED_MINOR_CODES
POINTS_OF_SALE
CURRENCIES
STAGES
FORBIDDEN_CHARACTERS
```

## Flujo principal

```mermaid
sequenceDiagram
    participant MFE as ancillaries-availability / caller
    participant BL as services-availability-bl
    participant MS as services-availability-ms
    participant INS as insurance-bl
    participant DB as Mongo servicesavailabilities

    MFE->>BL: POST /v1/shopping/services { context, itineraryParts/passengers or pnr }
    BL->>BL: Valida pointOfSale, currency, stage
    alt INITIAL_SALE
        BL->>BL: Limpia caracteres de nombres y remueve index antes de Sabre
        BL->>MS: POST /v2/shopping/ancillaries/sabre/dc
        MS-->>BL: Ancillaries Sabre por segmento/itinerario
        BL->>BL: Restaura index y nombres originales de pasajeros
    else MANAGE_MY_BOOKING o AIRPORT
        BL->>MS: GET /v1/shopping/services/sabre/dc/mto?pnr=
        MS-->>BL: Ancillaries Sabre para PNR
        BL->>BL: Completa groupCode y suma cantidades equivalentes entre códigos IS/MMB
    end
    BL->>BL: Filtra por stage, códigos permitidos, moneda y regla MIA
    opt Ancillary de seguro configurado
        BL->>INS: POST /v1/insurance/prices
        INS-->>BL: passengerItineraryPrice
        BL->>BL: Recalcula base, impuestos y total del seguro
    end
    BL->>BL: Construye estructura tarifaria y hash SHA-256
    BL->>DB: createNonDuplicate({ hashID, itineraryParts })
    BL-->>MFE: { hashID, itineraryParts }
```

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/services-availability-bl-qa.yml`.

## Notas especiales

- Para vuelos con origen o destino `MIA`, la selección de códigos cambia: carry-on usa `CARRY_ON_MIA_CODES` y el grupo de servicios de viaje excluye carry-on normal.
- El servicio limpia caracteres prohibidos en nombres antes de llamar a Sabre, pero reconstruye la respuesta con los nombres originales para que el caller conserve el contrato esperado.
- Si `insurance-bl` falla, el servicio no falla toda la cotización: elimina los ancillaries de seguro y responde el resto de servicios.
- El changelog indica que la versión 1.5.0 redujo exposición de detalles tecnológicos en errores, pero el `POST /v1/shopping/services` todavía incluye `request` dentro del error construido antes de lanzarlo.

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El endpoint de hash tiene `@Scopes('read:hash-services')` comentado y no se ve guard alternativo. | `src/microservice/user-interface/controllers/services-availability.controller.ts:52` | Activar guard/scope o documentar por qué el hash puede leerse sin auth. |
| Media | `WEB_CHECK_IN` y `EXCHANGE` pasan la validación DTO, pero `checkStageAndGetResponse` solo implementa `INITIAL_SALE`, `MANAGE_MY_BOOKING` y `AIRPORT`; esas etapas pueden caer en errores posteriores por respuesta indefinida. | `src/microservice/application-core/services-availability/services-availability.interactor.ts:256` | Implementar ramas faltantes o restringir `STAGES` para lo realmente soportado. |
| Media | El YAML QA contiene credenciales Mongo en claro. | `configuration-qa-k8s/services-availability-bl-qa.yml` | Mover secretos a Secret/ExternalSecret y dejar solo referencias. |
| Baja | `createNonDuplicate` no retorna el documento existente cuando el hash ya estaba creado. | `src/microservice/infraestructure/persistence/gateways/services-availability.gateway.ts:14` | Retornar el existente para facilitar trazabilidad e idempotencia explícita. |
