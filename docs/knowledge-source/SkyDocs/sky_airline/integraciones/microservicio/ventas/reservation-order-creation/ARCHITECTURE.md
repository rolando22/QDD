# reservation-order-creation
> Versión: 1.5.0 | Última actualización: 23-04-2026

Microservicio que transforma una reserva ya pagada o un PNR recuperado desde Sabre en una orden lista para distribución interna. También conserva los casos fallidos en una bandeja PSE para regularizarlos después, extiende time limits cuando hace falta y dispara la entrega de orden, fulfillment y comprobantes hacia los sistemas posteriores.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `reservation-order-subscriber` (HTTP hacia `/v1/reservation-order`, `/unfulfillment`, `/link`, `/link-pse`), operaciones de regularización desde contacto/backoffice (`PUT /v1/reservation-order/resolution/contact-center`)
- **Llamo a**: `sws-integration-ticket-doc-details`, `sws-integration-retrieve-pnr`, `sws-integration-update-reservation`, `initial-sale-registry-management`, `servicios-ticket-management-bl`, `reservation-order-publisher` (HTTP)
- **Downstream de mí**: `reservation-order`, `business-bookings-subscriber`, `document-manager`, `send-receipt-ms` y el pipeline de `sale-fulfillment`, todos vía `reservation-order-publisher`

---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB 8.7.0 — base QA `reservation-order-qa-bd`
- HTTP: `@nestjs/axios` 2.0.0 + `axios` 1.3.5
- Auth: `@skyairline/lib-auth` 3.1.1 (`AuthCloudGuard` global)
- Libs: `@skyairline/lib-microservice-core` 2.5.0, `@skyairline/order-domain-lib` 18.1.31
- Puerto local: `3000`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateOrderInteractor` | `POST /v1/reservation-order` | Construye la orden definitiva desde el registry, genera `orderId`, arma `ticketingDocument`, persiste en `reservation-order` y publica notificaciones downstream |
| `CreateOrderFailureInteractor` | `POST /v1/reservation-order/unfulfillment` | Guarda una orden fallida en `reservation-order-pse`, registra el error en Initial Sale Registry y puede extender el time limit del PNR |
| `RegularizeOrderInteractor` | `PUT /v1/reservation-order/resolution/contact-center` | Toma una orden PSE fallida, recupera el PNR desde Sabre, genera una nueva orden emitida, marca la anterior como regularizada y vuelve a publicar eventos |
| `CreateOrderPaymentLinkInteractor` | `POST /v1/reservation-order/link` | Reconstruye una orden a partir de un `pnr` de payment link, adjunta tributary/payment details, persiste y publica recibo Sabre si corresponde |
| `CreateOrderFailurePaymentLinkInteractor` | `POST /v1/reservation-order/link-pse` | Extiende el time limit del PNR y guarda una versión PSE sin `ticketingDocument` para regularización posterior |

---

## HTTP API

**Base path**: `/v1/reservation-order`
**Auth**: `AuthCloudGuard` en todo el controller. Solo `/link` y `/link-pse` tienen `@Scopes(...)` activos; los demás scopes están comentados.

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/reservation-order` | `AuthCloudGuard` | Crear orden final desde `registry` |
| `POST` | `/v1/reservation-order/unfulfillment` | `AuthCloudGuard` | Persistir orden fallida/PSE con `error` y actualizar registry failure |
| `PUT` | `/v1/reservation-order/resolution/contact-center` | `AuthCloudGuard` | Regularizar una orden fallida usando `orderId + pnr` |
| `POST` | `/v1/reservation-order/link` | `AuthCloudGuard` + `create:link` | Crear orden desde payment link exitoso |
| `POST` | `/v1/reservation-order/link-pse` | `AuthCloudGuard` + `create:link-pse` | Crear orden PSE desde payment link y extender time limit |

---

## RabbitMQ (indirecto)

Este repo no consume colas ni declara exchanges propios. Publica eventos de negocio haciendo `POST /publish` al servicio `reservation-order-publisher`, que es quien luego los emite a RabbitMQ.

### Publica

| Exchange/Bus | Routing Key | Payload shape | Cuándo |
|--------------|-------------|---------------|--------|
| `reservation-order-publisher` | `NotifyOrder` | `{ message: { content: { type: 'CREATED', data: Order }}}` | Siempre que se crea o regulariza una orden final |
| `reservation-order-publisher` | `NotifyOrder.corpo` | `{ message: { content: { type: 'CREATED', origin: 'corpo' \| 'stateportal', data: Order }}}` | Solo cuando `traceability.type` es corporativo o state portal |
| `reservation-order-publisher` | `NotifyOrder.publicMarket` | `{ message: { content: { type: 'CREATED', origin: 'publicmarket', data: Order }}}` | Solo cuando la orden pertenece a `PUBLIC_MARKET` |
| `reservation-order-publisher` | `sale-fulfillment.initial-sale` | `{ message: { content: { type: 'CREATED', data: { pnr, channel, emitionDate, paymentDate, tickets[], purchaseDetail, tributaryInformation? }}}}` | Después de crear o regularizar una orden, para disparar fulfillment/contabilidad posterior |
| `reservation-order-publisher` | `sent-receipt-is` | `{ message: { content: { type: 'CREATED', data: { isCorpo, language, orderData, lastPaymentDate? }}}}` | Cuando `VALIDATION_RECEIPTS` indica que el comprobante debe seguir el flujo Initial Sale |
| `reservation-order-publisher` | `NotifyOrder.sabre.receipts` | `{ message: { content: { data: { pnr, orderData?: { traceability.channel, orderDetails.orderContact[0].email[] }}}}}` | Cuando el comprobante debe resolverse por el flujo Sabre o en payment link exitoso |

> Routing keys QA reales tomados de `configuration-qa-k8s/reservation-order-creation.yml`.

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|------------------|
| `reservation-order` | `orderId`, `bookDate`, `updateDate`, `traceability`, `orderDetails`, `passengers[]`, `itineraryParts[]`, `priceBreakdown[]`, `ticketingDocument`, `specialServices[]`, `warningMessages[]`, `reservationOrderStatus`, `regularized`, `changelog[]`, `createdAt`, `updatedAt` | `reservationOrderStatus.lastStatusValue`: `COMPLETED`, `PARTIAL`, `FAILED` |
| `reservation-order-pse` | `orderId`, `traceability`, `orderDetails`, `passengers[]`, `itineraryParts[]`, `priceBreakdown[]`, `ticketingDocument`, `error`, `reservationOrderStatus`, `regularized`, `changelog[]`, `createdAt`, `updatedAt` | `orderDetails.statusOrder`: `unfulfill`, luego `emitted` si se regulariza. `reservationOrderStatus.lastStatusValue` nace en `FAILED` |
| `order-id` | `numeric_part`, `alphabetic_part[]` | Sin estado; contador monotónico para generar IDs como `bbbb000001` |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `sws-integration-ticket-doc-details` | `CLIENTS.SWS_TICKETING_DOCUMENTS.URL` | `http://sws-integration-ticket-doc-details-auto-deploy.sws-integration-ticket-doc-details.svc.cluster.local:3000` | Obtener `ticketingDocument` para creación normal, payment link y regularización |
| `sws-integration-retrieve-pnr` | `CLIENTS.PNR_INFORMATION.URL` | `http://sws-integration-retrieve-pnr-auto-deploy.sws-integration-retrieve-pnr.svc.cluster.local:3000` | Recuperar el PNR desde Sabre para payment link y regularizaciones |
| `sws-integration-update-reservation` | `CLIENTS.SWS_INTEGRATION_UPDATE_RESERVATION.URI` | `http://sws-integration-update-reservation-auto-deploy.sws-integration-update-reservation.svc.cluster.local:3000` | Extender `time limit` del PNR en flujos PSE |
| `initial-sale-registry-management` | `CLIENTS.INITIAL_SALE_REGISTRY.URL` | `http://initial-sale-registry-management-auto-deploy.initial-sale-registry-management.svc.cluster.local:3000` | Marcar el registry original como fallido (`PATCH /v1/registry/failure`) |
| `reservation-order-publisher` | `CLIENTS.RESERVATION_ORDER_PUBLISHER.URL` | `http://reservation-order-publisher-auto-deploy.reservation-order-publisher.svc.cluster.local:3000/v1` | Delegar todas las publicaciones a RabbitMQ (`POST /publish`) |
| `servicios-ticket-management-bl` | `TICKET_SALESFORCE.CREATE_TICKET.URL` | `http://servicios-ticket-management-bl-auto-deploy.servicios-ticket-management-bl.svc.cluster.local:3000/v1` | Crear ticket Salesforce cuando hay emisión parcial o failure handling |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ROS as reservation-order-subscriber
    participant ROC as reservation-order-creation
    participant PNR as sws-retrieve-pnr
    participant DOC as sws-ticketing-documents
    participant REG as initial-sale-registry-management
    participant MDB as MongoDB
    participant PUB as reservation-order-publisher

    alt Creación normal
        ROS->>ROC: POST /v1/reservation-order { registry }
        ROC->>DOC: POST /v1/ticketing/document
        DOC-->>ROC: ticketingDocument
        ROC->>MDB: save reservation-order
        ROC->>PUB: POST /publish (NotifyOrder, sale-fulfillment.initial-sale, receipts)
    else Failure / unfulfillment
        ROS->>ROC: POST /v1/reservation-order/unfulfillment { registry, error }
        ROC->>MDB: save reservation-order-pse
        ROC->>REG: PATCH /v1/registry/failure
    end

    alt Regularización posterior
        ROS->>ROC: PUT /v1/reservation-order/resolution/contact-center { orderId, pnr }
        ROC->>PNR: GET /pnr?pnr=... (v1 o v2 segun flujo)
        ROC->>DOC: POST /v1/ticketing/document
        ROC->>MDB: save nueva reservation-order + mark PSE regularized
        ROC->>PUB: POST /publish (NotifyOrder, sale-fulfillment.initial-sale, receipts)
    end
```

---

## Setup local

```bash
npm install
npm run start:dev   # puerto 3000
npm test
npm run build
```

Variables y valores de referencia: ver `configuration-qa-k8s/reservation-order-creation.yml` y `.env.local`.

---

## Notas especiales

- **No habla RabbitMQ directamente**: toda publicación sale por `ReservationOrderPublisherClient`, que encapsula la llamada HTTP al publisher central.
- **`VALIDATION_RECEIPTS` define el destino del comprobante**: si el `homeMarket` coincide con la config, el flujo va por `sent-receipt-is`; si no, cae en `NotifyOrder.sabre.receipts`.
- **Payment link reescribe trazabilidad**: `/link` y `/link-pse` fuerzan `channel = IS_PAYMENT_LINK`, inyectan `homemarket`, `orderManager` y `corporate_info` dentro de la orden reconstruida desde Sabre.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | `httpClient.timeout` existe en config, pero no se aplica al `HttpModule` | `src/microservice/infraestructure/configuration/http.configuration.ts` | Incluir `timeout` en `createHttpOptions()` para que los retries no dependan del default de Axios |
| Media | La variante `handleObtainingPnrInformationVersion1()` ignora la config y hardcodea `'/v1/pnr'` | `src/microservice/infraestructure/microservice-clients/http/get-pnr/client/retrieve-pnr.client.ts` | Unificar la versión del endpoint bajo ConfigService o documentar explícitamente por qué existe el bypass |
| Media | Tres endpoints sensibles quedaron sin scope fino porque los `@Scopes(...)` están comentados | `src/microservice/user-interface/controllers/order.controller.ts` | Confirmar si la protección por rol sigue siendo necesaria y reactivar scopes si el caller ya envía claims compatibles |
