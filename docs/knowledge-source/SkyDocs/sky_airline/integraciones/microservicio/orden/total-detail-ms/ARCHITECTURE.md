# total-detail-ms
> Versión: 1.2.0 | Última actualización: 04-05-2026

Servicio que obtiene desde Sabre DC el detalle consolidado de la reserva: itinerario seleccionado, pasajeros, desglose de productos y total a pagar. Lo usan los orquestadores de venta, booking y exchange para validar el monto antes de continuar con captura o compra.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `booking-management` (HTTP `POST /v1/total-detail`), `initial-sale-registry-management` (HTTP `POST /v1/total-detail`), `exchange-bl` (HTTP `POST /v1/total-detail`)
- **Llamo a**: Sabre DC (HTTP `GET /dc/products` o `GET /dc/pnr/exchange/products`)

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- HTTP: `@nestjs/axios` 2.x, `@skyairline/sabre-session-manager-client`
- Auth: `@skyairline/lib-auth` 3.1.1 con `AuthCloudGuard` global
- Config: `@skyairline/lib-microservice-core` 2.5.0, application config `total-detail-ms`
- Base de datos: dependencias Mongo/Mongoose instaladas y keys cargadas, pero sin schemas ni conexion efectiva registrada
- Package name: `ms-arquitecturabase-nestjs` en `package.json`
- Puerto local: `3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `GetTotalInteractor` | `POST /v1/total-detail` | Pide a Sabre DC el detalle de productos y total, devuelve el payload normalizado o transforma el error a la respuesta HTTP del servicio. |

---

## HTTP API

**Base path**: `/v1/total-detail`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/total-detail` | `AuthCloudGuard` global; scope `total-detail:get-full-detail` existe pero esta comentado | Retorna itinerario, total y `productBreakdowns` de la reserva asociada al `x-session-context-id`. |

Headers requeridos por el flujo: `x-client-id`, `x-session-context-id`, `x-jipcc`.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre DC | `clients.sabre.url` | `https://dc-cert.skyairline.com/v4` | Cliente unico del servicio. Propaga `x-client-id` y `X-session-context-id`. |
| Sabre DC products | `clients.sabre.total_detail.endpoint` | `/dc/products` | Flujo normal de venta/booking cuando `x-client-id` no es `pnr-information-init`. |
| Sabre DC PNR exchange products | `clients.sabre.total_detail.endpoint_pnr_products` | `/dc/pnr/exchange/products` | Variante MMB/exchange cuando `x-client-id` coincide con `client_id.client_id_mmb`. |

Callers configurados en QA:

| Caller | URL QA | Endpoint |
|--------|--------|----------|
| `booking-management` | `http://total-detail-ms-auto-deploy.total-detail-ms.svc.cluster.local:3000` | `/v1/total-detail` |
| `initial-sale-registry-management` | `https://total-detail-ms-qa.skyairline.com` | `/v1/total-detail` |
| `exchange-bl` | `http://total-detail-ms-auto-deploy.total-detail-ms.svc.cluster.local:3000` | `/v1/total-detail` |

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
client_id.client_id_mmb      # valor QA: pnr-information-init
clients.sabre.url            # base URL Sabre DC
clients.sabre.total_detail.endpoint
clients.sabre.total_detail.endpoint_pnr_products
clients.sabre.total_detail.exceptions
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ORQ as booking/registry/exchange
    participant TDM as total-detail-ms
    participant SAB as Sabre DC

    ORQ->>TDM: POST /v1/total-detail + x-session-context-id
    TDM->>TDM: valida headers x-jipcc, x-client-id, x-session-context-id
    alt x-client-id == pnr-information-init
        TDM->>SAB: GET /dc/pnr/exchange/products?jipcc=<x-jipcc>
    else venta normal
        TDM->>SAB: GET /dc/products?jipcc=<x-jipcc>
    end
    SAB-->>TDM: itineraryInformation, total, productBreakdowns
    TDM-->>ORQ: total detallado para validar monto y productos
```

En timeout `ECONNABORTED`, el cliente reintenta recursivamente mientras `numOfAttempts <= 5`; con el valor inicial `0`, puede hacer hasta seis reintentos despues del primer intento.

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/total-detail-ms.yml`.

---

## Notas especiales

- El `package.json` conserva `name: ms-arquitecturabase-nestjs`; el identificador operativo real es el directorio/remoto/config `total-detail-ms`.
- El endpoint no recibe body; todo el contexto viaja por headers y por la sesion de Sabre DC.
- El response principal expone `itineraryInformation`, `total` y `productBreakdowns`, que son datos criticos para validaciones posteriores de compra/captura.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El scope `@Scopes('total-detail:get-full-detail')` esta comentado; queda solo el guard global sin scope declarativo del endpoint. | `src/microservice/user-interface/controllers/total-detail.controller.ts` | Rehabilitar el scope o documentar explicitamente que el guard global basta para este contrato. |
| Media | Se loguean URL, endpoint, query params y errores completos de Sabre. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts` | Enmascarar datos de sesion y reducir logs a metadata no sensible. |
| Media | El YAML QA define excepciones con campos `httpCode`/`errorType`, pero el helper compara `statusCode`/`type`; si Sabre no trae exactamente esos nombres, puede caer en `Unexpected`. | `configuration-qa-k8s/total-detail-ms.yml`, `src/microservice/infraestructure/microservice-clients/http/sabre/helpers/sabre.helper.ts` | Normalizar el contrato de errores o aceptar ambas formas de campo. |
| Baja | Dependencias y configuracion Mongo estan presentes, pero el modulo de persistencia esta vacio. | `src/microservice/infraestructure/persistence/persistence.module.ts` | Remover configuracion Mongo si el servicio es stateless. |
| Baja | El nombre del paquete npm es de plantilla y no coincide con el repo. | `package.json` | Cambiarlo a `total-detail-ms` para evitar confusion en reportes y tooling. |
