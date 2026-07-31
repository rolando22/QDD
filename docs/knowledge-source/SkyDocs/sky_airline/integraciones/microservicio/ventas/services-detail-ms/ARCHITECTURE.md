# services-detail-ms
> Versión: 1.1.0 | Última actualización: 04-05-2026

Servicio que agrega ancillaries a una reserva en Sabre DC durante el flujo de booking. Antes de escribir los ancillaries, puede consultar la disponibilidad vigente para refrescar el contexto de la sesion y luego manda la seleccion recibida hacia Sabre.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `booking-management` (HTTP `POST /v1/ancillaries/add`, configurado como `service_details` en QA)
- **Llamo a**: Sabre DC (HTTP `GET/POST /dc/products/ancillaries`)
- **Alias/config runtime**: el repo se llama `services-detail-ms`, pero arranca la configuracion remota con `ancillary-details-ms` y el YAML QA se llama `ancillary-details-ms.yml`.

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- HTTP: `@nestjs/axios` 2.x, `@skyairline/sabre-session-manager-client`
- Auth: `@skyairline/lib-auth` 3.1.1 con `AuthCloudGuard` global y scope `ancillaries:add`
- Config: `@skyairline/lib-microservice-core` 2.5.0, application config `ancillary-details-ms`
- Base de datos: dependencias Mongo/Mongoose instaladas y keys cargadas, pero el `PersistenceModule` no registra schemas ni conexion efectiva
- Puerto local: `3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `AddAncillariesInteractor` | `POST /v1/ancillaries/add` | Valida si debe refrescar disponibilidad de ancillaries, elimina `ancInfo` del payload por compatibilidad temporal y envia la seleccion a Sabre DC. |

---

## HTTP API

**Base path**: `/v1`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/ancillaries/add` | `AuthCloudGuard` global + `@Scopes('ancillaries:add')` | Agrega ancillaries a la reserva Sabre usando `x-client-id`, `x-session-context-id` y `x-jipcc`. |

El repo tambien contiene `HomeController`, pero no esta registrado en `UserInterfaceModule`; no forma parte de la API expuesta por la aplicacion.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre DC | `clients.sabre.url` | `https://dc-cert.skyairline.com/v4` | Cliente unico del servicio. Se invoca con `X-session-context-id` y `x-client-id` propagados desde el caller. |
| Sabre DC ancillaries | `clients.sabre.get_ancillaries.endpoint` | `/dc/products/ancillaries` | Antes de agregar ancillaries, salvo cuando `x-jipcc` es `H2TS`. |
| Sabre DC ancillaries | `clients.sabre.add_ancillaries.endpoint` | `/dc/products/ancillaries` | Para persistir `ancillaryOperations` en la reserva. |

`booking-management` usa en QA `http://services-detail-ms-auto-deploy.services-detail-ms.svc.cluster.local:3000` con endpoint `/v1/ancillaries/add`.

---

## Variables de entorno y config

```text
PORT                         # puerto HTTP
APPLICATION_CONFIG_SERVER    # config-server usado por lib-microservice-core
APPLICATION_ENV              # ambiente
mongo.uri                    # cargado como MONGO_URI, sin uso persistente efectivo
mongo.username               # credencial Mongo cargada
mongo.password               # credencial Mongo cargada
httpClient.timeout           # timeout del HttpModule
httpClient.maxRedirects      # redirects del HttpModule
clients.sabre.url            # base URL Sabre DC
clients.sabre.get_ancillaries.endpoint
clients.sabre.get_ancillaries.exceptions
clients.sabre.add_ancillaries.endpoint
clients.sabre.add_ancillaries.exceptions
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BKG as booking-management
    participant SVC as services-detail-ms
    participant SAB as Sabre DC

    BKG->>SVC: POST /v1/ancillaries/add { ancillaryOperations[] }
    SVC->>SVC: valida headers x-jipcc, x-client-id, x-session-context-id
    alt x-jipcc distinto de H2TS
        SVC->>SAB: GET /dc/products/ancillaries?jipcc=<x-jipcc>
        SAB-->>SVC: ancillaries disponibles y contexto actualizado
    end
    SVC->>SVC: elimina ancInfo de cada ancillaryOperation
    alt payload sin ancillaryOperations
        SVC-->>BKG: { code: 0, message: "Ok.", data: "ok" }
    else payload con ancillaries
        SVC->>SAB: POST /dc/products/ancillaries?jipcc=<x-jipcc>
        SAB-->>SVC: ancillaryOperationResults[]
        SVC-->>BKG: { code: 0, ancillaryOperationResults[] }
    end
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: el runtime remoto usa `configuration-qa-k8s/ancillary-details-ms.yml`, aunque el repo local se llama `services-detail-ms`.

---

## Notas especiales

- El config key real es `ancillary-details-ms`; buscar solo `services-detail-ms.yml` no encuentra el YAML QA.
- `x-jipcc = H2TS` salta la llamada previa de disponibilidad y va directo a agregar ancillaries.
- Los errores de Sabre se normalizan con listas JSON configuradas en `clients.sabre.*.exceptions` y se mapean a codigos internos `Validation`, `NotFound`, `BusinessLogic`, `TimeOut`, etc.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | `validateHeaders` existe pero esta comentado en las dos llamadas Sabre; la validacion real queda repartida entre el decorator y los headers opcionales. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts` | Definir una sola validacion obligatoria y usarla antes de llamar Sabre. |
| Media | Se loguean URL, headers concatenados y payload de ancillaries. Puede exponer datos de sesion o compra en logs. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts`, `src/microservice/application-core/ancillaries/add/interactors/add-ancillaries.interactor.ts` | Reducir logs a IDs no sensibles o trazas estructuradas con masking. |
| Baja | Dependencias y configuracion Mongo estan presentes, pero no hay schemas, gateways ni `MongooseModule` registrado. | `src/microservice/infraestructure/persistence/persistence.module.ts` | Remover la dependencia/config o conectar explicitamente la persistencia si se necesita. |
| Baja | `HomeController` contiene endpoints de prueba, pero no esta registrado en el modulo de interfaz. | `src/microservice/user-interface/controllers/home.controller.ts` | Eliminarlo o registrarlo solo si cumple un proposito operativo. |
