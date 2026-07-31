# reservation-order
> Versión: 3.3.6 | Última actualización: 23-04-2026

Microservicio NestJS que crea, consulta y actualiza órdenes de reserva una vez que la venta ya fue emitida o necesita ajustes operativos posteriores. Consolida cambios de check-in, reaccommodation, loyalty, ancillaries, BNPL y sincronización de ticketing, y delega las publicaciones de negocio a `reservation-order-publisher`.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `reservation-order-creation`, procesos internos de Contact Center y backoffice, integraciones operativas que actualizan la orden por PNR, check-in, special requests, loyalty, BNPL o reaccommodation, y el endpoint de DLQ para persistir eventos rechazados.
- **Llamo a**: `initial-sale-registry-management`, `sws-integration-retrieve-pnr`, `sws-integration-ticket-doc-details`, `reservation-order-publisher`, `servicios-ticket-management-bl` y `mail` vía clientes HTTP.
- **Downstream de mí**: `reservation-order-publisher` y sus routing keys de orden creada/actualizada, mail notifications, y procesos corporativos o públicos que consumen las actualizaciones posteriores de la orden.

---

## Stack
- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB 8.7.0 — base QA `reservation-order-qa-bd`
- HTTP: `@nestjs/axios` 2.0.0 + `axios`
- Auth: @skyairline/lib-auth 3.1.1 (JWT 10.0.3)
- Libs: @skyairline/lib-microservice-core 2.5.0, @skyairline/order-domain-lib 18.1.18

## HTTP API
**Base path:** `/v1/order`

| Método | Endpoint | Scope | Descripción |
|--------|----------|-------|-------------|
| `POST` | `/` | create:order | Crear orden nueva |
| `POST` | `/cc` | create:order | Crear orden desde Contact Center |
| `PUT` | `/` | update:order | Actualizar por exchange event |
| `POST` | `/find-by-pnr` | — | Buscar orden por PNR |
| `POST` | `/send-to-corpo` | — | Enviar orden a área corporativo |
| `GET` | `/find-by-pnr-and-lastname` | — | Buscar por PNR + apellido |
| `GET` | `/:orderId` | read:order | Obtener orden por OrderId |
| `PUT` | `/check-in` | — | Actualizar por evento check-in |
| `PUT` | `/special-request` | update:order | Actualizar con special requests |
| `PUT` | `/ancillaries` | update:order | Agregar ancillaries |
| `PATCH` | `/update/bnpl` | update:order | Actualizar con datos BNPL |
| `PUT` | `/common` | update:order | Actualizar por PNR (genérico) |
| `PUT` | `/affected-flight` | — | Actualizar por flight affectation (IROP) |
| `POST` | `/failure` | create:order | Crear orden en caso de failure |
| `PUT` | `/reaccommodation` | — | Actualizar por reaccomodación |
| `PUT` | `/loyalty` | — | Actualizar puntos de lealtad |
| `PUT` | `/update/orderid` | — | Actualizar orden por `orderId` + `pnr` |
| `PUT` | `/documents` | — | Agregar o refrescar documentos de ticketing |
| `POST` | `/v1/dlx-events/save` | — | Guardar eventos rechazados de DLQ |

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateOrderInteractor` | `POST /v1/order` | Crea una orden estándar a partir de payload emitido y la persiste en MongoDB |
| `CreateOrderCCInteractor` | `POST /v1/order/cc` | Crea la variante de Contact Center con ajustes propios de canal |
| `CreateOrderFailureInteractor` | `POST /v1/order/failure` | Persiste una orden fallida para seguimiento posterior |
| `FindOrderByPnrInteractor` | `POST /v1/order/find-by-pnr` | Busca la orden por PNR y proyecta el detalle consolidado |
| `FindOrderByPnrLastNameInteractor` | `GET /v1/order/find-by-pnr-and-lastname` | Consulta una orden con validación adicional por apellido |
| `FindByIdInteractor` | `GET /v1/order/:orderId` | Recupera una orden por identificador interno |
| `UpdateOrderInteractor` | `PUT /v1/order` | Actualiza la orden por evento genérico |
| `UpdateOrderByCheckInInteractor` | `PUT /v1/order/check-in` | Ajusta estado y asientos luego del check-in |
| `UpdateOrderBySpecialRequestInteractor` | `PUT /v1/order/special-request` | Incorpora SSR y otros requerimientos especiales |
| `UpdateOrderByBnplInteractor` | `PATCH /v1/order/update/bnpl` | Actualiza datos BNPL posteriores a la compra |
| `UpdateOrderByReaccommodationInteractor` | `PUT /v1/order/reaccommodation` | Reescribe segmentos y datos de itinerario tras reaccommodation |
| `UpdateOrderByLoyaltyInteractor` | `PUT /v1/order/loyalty` | Sincroniza puntos o redenciones de loyalty |
| `UpdateOrderDocumentsInteractor` | `PUT /v1/order/documents` | Completa ticketing documents o los vuelve a sincronizar |
| `SaveEventInteractor` | `POST /v1/dlx-events/save` | Guarda eventos rechazados de DLQ para trazabilidad y reproceso |

## MongoDB Collections
| Colección | Campos principales |
|-----------|-------------------|
| `reservation-order` | `orderId` (unique), `bookDate`, `updateDate`, `orderStatus`, `traceability`, `orderDetails`, `passengers`, `itineraryParts`, `priceBreakdown`, `ticketingDocument`, `specialServices`, `error`, `schema_version`, `iropAffected`, `createdAt`, `updatedAt` |
| `dlx-events` | `payload`, `headers`, `createdAt`, `updatedAt` |
| `order-id` | `numeric_part`, `alphabetic_part` (contador para generar IDs) |
| `station-data` | metadata auxiliar por estación/mercado utilizada en enriquecimiento de la orden |

## RabbitMQ (indirecto)

Este repo no declara consumers Rabbit propios. Las publicaciones salen por HTTP hacia `reservation-order-publisher`, que luego emite a RabbitMQ.

| Exchange/Bus | Routing Key | Cuándo |
|--------------|-------------|--------|
| `reservation-order-publisher` | `NotifyOrder` | Creación de orden estándar |
| `reservation-order-publisher` | `NotifyOrder.corpo` | Flujos corporativos |
| `reservation-order-publisher` | `NotifyOrder.publicMarket` | Flujos public market |
| `reservation-order-publisher` | `reservation-order.orderUpdated.exchange` | Actualización de orden por exchange |
| `reservation-order-publisher` | `reservation-order.orderUpdated.check-in` | Ajuste posterior al check-in |
| `reservation-order-publisher` | `reservation-order.orderUpdated.reaccommodation` | Cambios por reaccommodation |
| `reservation-order-publisher` | `sent-receipt-is` / `NotifyOrder.sabre.receipts` | Comprobantes y recibos |
| `mail` | `mail.notify.order.created` | Notificación por correo al cliente |

## Dependencias externas (HTTP)
| Servicio | Config key URL | URL en QA | Para qué |
|----------|----------------|-----------|----------|
| `initial-sale-registry-management` | `clients.initial_sale_registry_management.url` | `http://initial-sale-registry-management-auto-deploy.initial-sale-registry-management.svc.cluster.local:3000` | Consultar y actualizar el registry de venta inicial |
| `sws-integration-retrieve-pnr` | `clients.pnr-information.url` | `http://sws-integration-retrieve-pnr-auto-deploy.sws-integration-retrieve-pnr.svc.cluster.local:3000` | Obtener datos del PNR desde Sabre |
| `sws-integration-ticket-doc-details` | `clients.sws_ticketing_documents.url` | `http://sws-integration-ticket-doc-details-auto-deploy.sws-integration-ticket-doc-details.svc.cluster.local:3000` | Crear o refrescar ticketing documents |
| `update-order-with-tickets` | `clients.update-order-with-tickets.url` | `http://sws-integration-ticket-doc-details-auto-deploy.sws-integration-ticket-doc-details.svc.cluster.local:3000` | Enriquecer la orden con tickets emitidos |
| `reservation-order-publisher` | `clients.reservation_order_publisher.url` | `http://reservation-order-publisher-auto-deploy.reservation-order-publisher.svc.cluster.local:3000/v1` | Publicar eventos de orden creada o actualizada |
| `servicios-ticket-management-bl` | `ticket_salesforce.create_ticket.url` | `http://servicios-ticket-management-bl-auto-deploy.servicios-ticket-management-bl.svc.cluster.local:3000/v1` | Crear ticket operativo en Salesforce |
| `mail` | `mail.mail_publisher.url` | `http://reservation-order-publisher-auto-deploy.reservation-order-publisher.svc.cluster.local:3000/v1` | Disparar notificaciones por email |

## Variables de entorno clave
```
MONGO_URI, MONGO_USERNAME, MONGO_PASSWORD
CLIENTS.RESERVATION_ORDER_PUBLISHER.ROUTING_KEY
CLIENTS.RESERVATION_ORDER_CORPO_PUBLISHER.ROUTING_KEY
CLIENTS.INITIAL_SALE_REGISTRY.URL
CLIENTS.GET_PNR_ENDPOINT_*
CLIENTS.TICKET_SALESFORCE.*
CLIENTS.SWS_TICKETING_DOCUMENTS.*
MAIL.MAIL_PUBLISHER.URL
```

## Notas especiales

- `update-order.force-channels` fuerza comportamiento especial para canales `CKIN`, `TBD`, `MMB`, `APP` y `SKYN`.
- El servicio persiste eventos rechazados en `dlx-events` para trazabilidad y reproceso manual.
- Las actualizaciones de documentos y de `orderId + pnr` viven en endpoints separados porque los payloads y validaciones no son equivalentes.

## Notas de desarrollo
```bash
npm run start:dev     # Puerto 3003
npm test              # @suites/unit
npx tsc --noEmit
```
- Respuesta envuelta en `MSResponse<T>` = `{data: T}` | `{error: ErrorDetail}`
- `TraceHttpInterceptor` de lib-microservice-core para trazabilidad
- `iropAffected: boolean` — marca órdenes afectadas por disrupciones operacionales
- Flag de seguridad `iropAffected` para IROP workflows
