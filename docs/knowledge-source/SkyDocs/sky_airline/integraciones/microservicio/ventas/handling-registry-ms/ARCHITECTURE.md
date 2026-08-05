# handling-registry-ms
> Version: 1.3.8 | Ultima actualizacion: 05-05-2026

Adaptador que permite crear un registro de venta inicial desde el payload legado del selector de vuelos. Convierte `bundleSelected` y datos corpo/promocode en el contrato esperado por `initial-sale-registry-management`, calcula estructuras de precio y aplica una regla de menores antes de delegar la creacion real del registry.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `is-flight-selector` (HTTP `POST /v1/registry-create` via API base/APIM), frontends que todavia envian `bundleSelected` en formato legado
- **Llamo a**: `initial-sale-registry-management` (HTTP `POST /v1/registry/create`)

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB aparece como dependencia, pero no hay schemas/gateways ni conexion local usada en el codigo actual
- Mensajeria: sin consumers/publishers RabbitMQ/Kafka locales
- Auth: `@skyairline/lib-auth` como `APP_GUARD`
- Puerto local: 3001

---

## Use Cases

| Interactor | Trigger | Descripcion |
|-----------|---------|-------------|
| `CreateRegistryInteractor` | `POST /v1/registry-create` | Transforma el body legado, valida menores sin adulto en vuelos internacionales y llama a `initial-sale-registry-management` con headers comerciales y de sesion. |

---

## HTTP API

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `POST` | `/v1/registry-create` | `AuthCloudGuard` global; scope `write:post-registry` comentado | Recibe `bundleSelected`, `promoCodes`, `domesticFlight` y `corpoDetail`; devuelve la respuesta de creacion de registry envuelta con `code: 0` si fue exitosa. |

Headers requeridos/propagados:

```text
homemarket     # AR, CL, PE, BR, US, OTHERS
pointofsale    # CL, US; Express lo recibe en minuscula aunque el front envie pointOfSale
channel        # corpo, retail o app
token          # token retail/corpo opcional, se reenvia a registry
hash           # hash de tarifa opcional, se reenvia como hashfare
```

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuando lo llama |
|----------|----------------|-----------|-----------------|
| `initial-sale-registry-management` | `CLIENTS.INITIAL_SALE_REGISTRY_MANAGEMENT.URL` | `http://initial-sale-registry-management-auto-deploy.initial-sale-registry-management.svc.cluster.local:3000` | Despues de transformar y validar el payload, llama `POST /v1/registry/create`. |

---

## Variables de entorno

```text
APPLICATION_CONFIG_SERVER
APPLICATION_ENV
PORT
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
CLIENTS.INITIAL_SALE_REGISTRY_MANAGEMENT.URL
CLIENTS.INITIAL_SALE_REGISTRY_MANAGEMENT.ENDPOINT
CLIENTS.INITIAL_SALE_REGISTRY_MANAGEMENT.AUTH
CLIENTS.INITIAL_SALE_REGISTRY_MANAGEMENT.X_API_KEY
CHILDREN_MAX_PAX
PET_MAX
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FS as is-flight-selector
    participant HND as handling-registry-ms
    participant REG as initial-sale-registry-management

    FS->>HND: POST /v1/registry-create { bundleSelected, promoCodes?, corpoDetail?, domesticFlight }
    HND->>HND: transforma bundleSelected a unbundleOffers, passengers, priceBreakdown y shoppingFare
    HND->>HND: valida CHD sin ADT; si es internacional falla, si es domestico mueve CHD a UNN
    HND->>REG: POST /v1/registry/create con homemarket, pointOfSale, channel, token, hashfare
    REG-->>HND: registry creado o error
    HND-->>FS: { code: 0, message, ...registry }
```

---

## Transformacion principal

`HandleRequest.transformOldBundleToNewData` convierte cada `bundleSelected[]` en:

- `unbundleOffers[]`: oferta compatible con el contrato nuevo, incluyendo `shoppingBasketHashCode`, `brandId`, `itineraryPart`, `total`, `taxes`, `fare` y flags de oferta.
- `passengers[]`: lista `{ type, quantity }` para `ADT`, `CHD`, `INF`, `UNN` desde `queryParams`.
- `priceBreakdown`: totales de tarifa, impuestos, descuento y detalle por pasajero/segmento.
- `shoppingFare`: pares origen/destino/fecha; agrega retorno si `flightType === 'RT'`.
- `corpoDetail`, `promocodes`, `domesticFlight` e `isCache` se preservan desde el request.

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/handling-registry-ms.yml`.

---

## Notas especiales

- El README es el template inicial de GitLab; la informacion real sale del codigo y del YAML QA.
- El swagger YAML conserva la descripcion `Microservicio Pricing Fares BL`, que no coincide con el rol real del repo.
- `is-flight-selector` arma el body con `bundleSelected`, usa `hash` recibido del flujo anterior y decide `channel` como `app`, `corpo` o `retail`.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El scope `write:post-registry` esta comentado en el endpoint que crea registros. | `handling-registry.controller.ts` | Rehabilitar scope o documentar por que el guard global alcanza. |
| Media | El retry por timeout vuelve a llamar `handleCreateRegistryExecution` sin `channel`, `token` ni `hashFare`; el segundo intento puede crear registry con headers incompletos. | `initial-sale-registry-management-ms.client.ts` | Pasar todos los argumentos en el retry. |
| Media | `console.log(result)` imprime la respuesta completa de creacion de registry. | `initial-sale-registry-management-ms.client.ts` | Remover o sanitizar logs de PII/compra. |
| Media | `HandleValidationOfChildPax.isDomestic` destructura aeropuertos sin validar si el codigo existe en el mock. | `handle-validation-of-child-pax.ts` | Retornar error controlado cuando `originAirport` o `destinationAirport` sean `undefined`. |
| Baja | `PET_MAX` esta configurado pero no se usa en la validacion actual. | `app.module.ts`, `handle-validation-of-child-pax.ts` | Aplicar la regla o retirar la variable para evitar falsa expectativa operativa. |
