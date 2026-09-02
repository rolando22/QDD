---
type: cross-repository-flow
flow_id: payment-link-corpo
owner_domain: mdp
participating_domains:
  - mdp
  - corporativo
  - orden
repositories:
  - portal_wallet_back_office
  - sky-ms-wallet-bo
  - app-retail-payment-link
  - app-retail-payment-process
  - sky-ms-wallet
  - payment-management-publisher-ms
  - reservation-order-subscriber
  - reservation-order
  - reservation-order-publisher
  - business-bookings-subscriber
  - management-payment-link-publisher-ms
  - management-payment-link-subscriber-ms
  - process-payment-link-bl
  - reservation-order-creation
  - configuration-development-k8s
  - configuration-qa-k8s
  - configuration-tsts-k8s
status: draft
last_verified: 2026-09-02
---

# Flujo end-to-end — Payment Link Corporativo

Un operador crea y envía un link de cobro para un PNR corporativo. El cliente abre el link,
se autentica cuando corresponde y paga en Wallet. El flujo principal verificado en código y en la
configuración base crea la orden corporativa directamente desde `wallet-order-settled`; no necesita
transformar el evento al contrato legado `PAYMENT_LINK-IS`.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `unknown-session-model`
- **Entrada**: envío del formulario de creación de link desde el backoffice de Wallet
- **Resultado esperado**: pago aprobado, orden corporativa persistida y propagación solicitada a
  Business Bookings

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Creación y envío del link; lectura y autenticación; pago; publicación `wallet-order-settled / payment_link-is`; binding base a `CREATE_ORDER_CC`; `POST /v1/order/cc`; persistencia de la orden; publicación solicitada de `NotifyOrder.corpo`; y consumo por `business-bookings-subscriber`. |
| Inferencia | El runtime de cada ambiente carga sin reemplazos la configuración versionada y el contenedor genérico `reservation-order-publisher` publica el routing key recibido. |
| Faltante | Identidad desplegada y prueba runtime por ambiente; receptor HTTP final de Business Bookings; decisión de retiro o soporte del camino legado en mayúsculas. |
| Contradicho | El mapa histórico conectaba Wallet directamente con `wallet-management-payment-link / PAYMENT_LINK-IS`. El Wallet vigente publica `wallet-order-settled / payment_link-is`; además, las configuraciones base, QA, TSTS y Stage no declaran el mismo binding para `CREATE_ORDER_CC`. |

## Vista general

```mermaid
flowchart TD
    A["Operador crea link"] -->|"Confirmado"| B["sky-ms-wallet-bo\ncrea y envía"]
    B -->|"Confirmado"| C["app-retail-payment-link\nvalida y autentica"]
    C -->|"Confirmado"| D["app-retail-payment-process\ninicia o captura"]
    D -->|"Confirmado"| E["sky-ms-wallet\nliquida pago"]
    E -->|"Confirmado"| F["payment-management-publisher-ms"]
    F -->|"wallet-order-settled\npayment_link-is"| G["reservation-order-subscriber\nCREATE_ORDER_CC"]
    G -->|"POST /v1/order/cc"| H["reservation-order\npersiste PAID / EMITTED"]
    H -->|"NotifyOrder.corpo"| I["business-bookings-subscriber"]
    I -->|"Confirmado hasta cliente HTTP"| J["Business Bookings"]
```

## Alcance

- **Inicio**: `saveLinkCharge(link)` desde el backoffice.
- **Fin**: orden corporativa persistida y solicitud HTTP de alta o actualización enviada por
  `business-bookings-subscriber`.
- **Incluye**: creación del link, autenticación corporativa, inicio/captura/consulta del pago,
  publicación posterior al pago, creación de orden, propagación corporativa y ramas de error.
- **No incluye**: implementación interna de cada gateway, detalles Sabre, entrega efectiva de correo,
  despliegue actual, respuesta del servicio Business Bookings ni el flujo RPP con `registryId`.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `portal_wallet_back_office` | mdp | UI que solicita el link de cobro | `origin/main` / `fd60b216d2b1` |
| `sky-ms-wallet-bo` | mdp | valida, crea, persiste y envía el link | `origin/main` / `37d488707ed1` |
| `app-retail-payment-link` | mdp | resuelve el link y controla autenticación corporativa | `origin/main` / `e4f5b5bfed82` |
| `app-retail-payment-process` | mdp | inicia, captura y consulta el pago | `origin/main` / `48733dd81dcd` |
| `sky-ms-wallet` | mdp | procesa el pago y arma el evento aprobado | `origin/main` / `fd6543212af0` |
| `payment-management-publisher-ms` | mdp | publica el envelope de pago en RabbitMQ | `origin/main` / `1b125c9aae2b` |
| `reservation-order-subscriber` | orden | consume el evento y lo traduce a una llamada HTTP | `origin/main` / `6b20fdf916b7` |
| `reservation-order` | orden | crea o reemplaza la orden corporativa y publica sus eventos | `origin/main` / `33bb6a854f64` |
| `reservation-order-publisher` | orden | wrapper del runtime genérico de publicación | `origin/main` / `9c3e2ea8d501` |
| `business-bookings-subscriber` | corporativo | registra la reserva corporativa fuera de BNPL | `origin/main` / `3f361322cfbb` |
| `configuration-development-k8s` | plataforma | contrato base y variantes QA/Stage del subscriber | `origin/master` / `9d12cf10fb7d` |
| `configuration-qa-k8s` | plataforma | configuración QA alternativa | `origin/master` / `ca8af3d6c872` |
| `configuration-tsts-k8s` | plataforma | configuración TSTS alternativa | `origin/master` / `bee3a599d2ec` |
| `management-payment-link-publisher-ms` | mdp | publicador genérico del camino legado | `origin/main` / `7743d408fff8` |
| `management-payment-link-subscriber-ms` | mdp | consumidor del evento legado en mayúsculas | `origin/main` / `8935c3cc8d08` |
| `process-payment-link-bl` | mdp | procesamiento legado y emisión `created.order.link` | `origin/main` / `6b24b8d7ea05` |
| `reservation-order-creation` | orden | creación de orden del camino legado | `origin/main` / `39c1d36a9a5f` |

## Lectura por fases

### Fase 1 — Se crea y distribuye el link

- **Entrada**: datos del cobro, PNR, canal, mercado, destinatario y monto.
- **Componente**: `portal_wallet_back_office` — `src/api/request/link.js:saveLinkCharge`.
- **Comportamiento**: envía `POST /wallet-bo/v2/link/charge-link`.
- **Salida**: `sky-ms-wallet-bo` genera un link con etapa `CHARGE`, lo persiste mediante su cliente
  CRUD y solicita el correo al destinatario.
- **Evidencia**: `Confirmado` — cliente y ruta coinciden; `CreateChargeLinkUseCase` valida, genera,
  guarda y llama a `SendPaymentLinkUsecase`.

### Fase 2 — El cliente abre el link

- **Entrada**: URL recibida por el cliente.
- **Componente**: `app-retail-payment-link` — `src/api/api-wallet.request.ts:getPaymenFromLink`
  y `src/AppRetailPaymentLink.vue`.
- **Comportamiento**: consulta `POST /wallet/link/get-by-url`, identifica el canal corporativo y
  redirige a login cuando falta una sesión válida.
- **Salida**: contexto cargado en el store de pago o navegación a login con `isCorpo=true`.
- **Evidencia**: `Confirmado` — el frontend y `sky-ms-wallet/routes/wallet.ts` implementan ambos
  extremos de la consulta.

### Fase 3 — Se inicia y liquida el pago

- **Entrada**: contexto del link y medio de pago elegido.
- **Componente**: `app-retail-payment-process` — `src/api/wallet-ms.requests.ts`; `sky-ms-wallet` —
  `routes/wallet-v2.ts` y `BaseSettleOrderUseCase.ts`.
- **Comportamiento**: inicia con `POST /v2/wallet/payment`; según el gateway captura y consulta el
  estado. Una vez confirmado, Wallet ejecuta las tareas post-settle.
- **Salida**: pago persistido y listo para publicación.
- **Evidencia**: `Confirmado` — rutas cliente/servidor y orquestación post-settle coinciden.

### Fase 4 — Wallet publica el pago aprobado

- **Entrada**: pago cuyo `payment.metadata.link` identifica Payment Link.
- **Componente**: `sky-ms-wallet` — `PublishPaymentProcessUseCase.ts` y
  `requests/payment-process.ts`.
- **Comportamiento**: arma `pnr`, canal, mercado, `paymentDetails`, datos tributarios y
  `orderManager`; normaliza las etapas `IS` y `WEB-IS` a `payment_link-is`; llama
  `POST /publish/payment-process`.
- **Salida**: `payment-management-publisher-ms` publica `paymentApproved` en el exchange configurado
  para `wallet-order-settled` con routing key `payment_link-is`.
- **Evidencia**: `Confirmado` — caller, controlador receptor y emisor Rabbit comparten
  `exchange`, `routingKey`, `eventName` y `data`.

### Fase 5 — El subscriber deriva directamente a Contact Center

- **Entrada**: `wallet-order-settled / payment_link-is`.
- **Componente**: `reservation-order-subscriber` — `app.module.ts`, `rabbitmq.config.ts` y
  `rabbitmq.service.ts`.
- **Comportamiento**: la configuración base asigna el binding a `CREATE_ORDER_CC`; el subscriber
  resuelve el endpoint y reenvía `event.data` al servicio `reservation-order`.
- **Salida**: `POST /v1/order/cc` con los datos producidos por Wallet.
- **Evidencia**: `Confirmado` en código y `configuration-development-k8s` base. `Contradicho` para
  una afirmación multiambiente: QA, TSTS y Stage versionados usan routing keys distintos.

### Fase 6 — Se crea la orden corporativa

- **Entrada**: `CreateOrderCCPayloadDTO` con PNR, canal y detalles de pago.
- **Componente**: `reservation-order` — `OrderController:createCC` y
  `CreateOrderCCInteractor:execute`.
- **Comportamiento**: busca una orden previa y el PNR en Sabre, obtiene documentos de ticket,
  reemplaza una orden BNPL si existe, marca `EMITTED` y `PAID`, agrega trazabilidad corporativa y
  persiste en `reservation-order`.
- **Salida**: orden corporativa creada; publicación general y `NotifyOrder.corpo` solicitadas.
- **Evidencia**: `Confirmado` — endpoint, DTO, interactor, gateway y cliente publisher coinciden.

### Fase 7 — Se propaga a Business Bookings

- **Entrada**: evento `reservation-order / NotifyOrder.corpo`.
- **Componente**: `business-bookings-subscriber` — `RegisterReservationInteractor:rpcHandler`.
- **Comportamiento**: valida el mensaje; si es corporativo y no BNPL, invoca
  `BusinessBookingsClient.createReservationDocument`.
- **Salida**: solicitud HTTP al endpoint configurado de alta o actualización de reserva.
- **Evidencia**: `Confirmado` hasta el cliente HTTP. El receptor final y el efecto persistido no se
  verificaron en este refresh.

### Fase 8 — El camino legado queda separado

- **Entrada**: `wallet-management-payment-link / PAYMENT_LINK-IS`.
- **Componente**: `management-payment-link-subscriber-ms` y `process-payment-link-bl`.
- **Comportamiento**: para eventos sin `registryId`, llama `POST /reservation`; el procesador puede
  publicar `reservation-order / created.order.link`, que `reservation-order-subscriber` deriva a
  `reservation-order-creation /v1/reservation-order/link` según configuración.
- **Salida**: una orden creada por el camino legado.
- **Evidencia**: `Confirmado` desde el consumidor hacia adelante. `Faltante` — no se encontró un
  caller vigente de `management-payment-link-publisher-ms` que conecte este camino con Wallet.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `portal_wallet_back_office` | `POST /wallet-bo/v2/link/charge-link` | `sky-ms-wallet-bo` | crea y envía el link | Confirmado: caller y route |
| `app-retail-payment-link` | `POST /wallet/link/get-by-url` | `sky-ms-wallet` | recupera el link | Confirmado: caller y route |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-ms-wallet` | inicia el pago | Confirmado: caller y route |
| `sky-ms-wallet` | `POST /publish/payment-process` | `payment-management-publisher-ms` | solicita publicación | Confirmado: request y controller |
| `reservation-order-subscriber` | `POST /v1/order/cc` | `reservation-order` | crea orden corporativa | Confirmado en config base y receptor |
| `reservation-order` | endpoint genérico `/publish` | `reservation-order-publisher` | solicita eventos de orden | Confirmado en caller/config; runtime interno inferido por imagen genérica |
| `business-bookings-subscriber` | endpoint configurado de reserva | Business Bookings | crea o actualiza reserva corporativa | Confirmado hasta caller; receptor faltante |
| `management-payment-link-subscriber-ms` | `POST /reservation` | `process-payment-link-bl` | procesa camino legado | Confirmado; no pertenece al camino principal vigente |
| `reservation-order-subscriber` | `POST /v1/reservation-order/link` | `reservation-order-creation` | crea orden del camino legado | Confirmado en TSTS/base; QA contiene un `use_case` divergente |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `payment_link-is` | `reservation-order` / `reservation-order-subscriber` | selecciona `CREATE_ORDER_CC` | Confirmado en configuración base; no uniforme entre ambientes |
| `reservation-order-publisher` | `reservation-order` / `NotifyOrder.corpo` | `create-order` / `business-bookings-subscriber` | registra reserva corporativa | Confirmado en caller, config y consumidor; implementación del wrapper inferida |
| Productor no identificado | `wallet-management-payment-link` / `PAYMENT_LINK-IS` | `wallet-management-payment-link` / `management-payment-link-subscriber-ms` | inicia camino legado | Faltante en productor; confirmado en consumidor |
| `process-payment-link-bl` | `reservation-order` / `created.order.link` | `reservation-order` / `reservation-order-subscriber` | selecciona `CREATE_ORDER_LINK` | Confirmado en código y config; QA tiene `CREATE_ORDER_LINK_testing` |

#### Variantes versionadas de `CREATE_ORDER_CC`

| Fuente | Exchange / routing key | Endpoint | Estado |
|---|---|---|---|
| `configuration-development-k8s:reservation-order-subscriber.yml` | `wallet-order-settled / payment_link-is` | `/v1/order/cc` | Confirmado como contrato base |
| `configuration-development-k8s:reservation-order-subscriber-stage.yml` | `reservation-order / created.order.contact` | `/v1/order/cc` | Contradicho respecto del contrato base |
| `configuration-development-k8s:reservation-order-subscriber-qa.yml` | `reservation-order / created.order.contactccc` | `/v1/order/cc-tst` | Contradicho; valores de prueba |
| `configuration-qa-k8s:reservation-order-subscriber.yml` | `reservation-order / created.order.contact` | `/v1/order/cc` | Contradicho respecto del contrato base |
| `configuration-tsts-k8s:reservation-order-subscriber.yml` | `reservation-order / created.order.contactccc` | `/v1/order/cc-tst` | Contradicho; valores de prueba |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-link` | `/:language/:homeMarket/login?isCorpo=true` | login corporativo | exige sesión para el canal | Confirmado: `AppRetailPaymentLink.vue` |
| `app-retail-payment-link` | store `paymentLink` | `app-retail-payment-process` | entrega link, canal y montos | Confirmado en consumidor del store; root-config fuera de alcance |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-wallet-bo` | store de links vía `ms-wallet-crud` | crea link | nuevo → etapa `CHARGE` disponible | `CreateChargeLinkUseCase:exec` |
| `sky-ms-wallet` | pago Wallet | crea, captura y actualiza | pendiente → resultado del gateway | rutas y `BaseSettleOrderUseCase` |
| `sky-ms-wallet` | link asociado | actualiza después del settle | activo → estado `2` | `BaseSettleOrderUseCase:exec` |
| `reservation-order` | `reservation-order` | reemplaza BNPL previo y crea | inexistente/reservada → `EMITTED` y `PAID` | `CreateOrderCCInteractor:execute` |
| `reservation-order-creation` | `reservation-order` | crea por camino legado | inexistente → orden Payment Link | `CreateOrderPaymentLinkInteractor:execute` |

## Happy path

1. El operador envía el cobro y `sky-ms-wallet-bo` crea, persiste y envía el link.
2. El cliente abre el link, completa la autenticación corporativa y carga el contexto.
3. `app-retail-payment-process` inicia o captura el pago en `sky-ms-wallet`.
4. Wallet publica `paymentApproved` en `wallet-order-settled / payment_link-is`.
5. La configuración base de `reservation-order-subscriber` selecciona `CREATE_ORDER_CC`.
6. El subscriber reenvía `event.data` a `reservation-order /v1/order/cc`.
7. `reservation-order` obtiene datos Sabre, persiste la orden `EMITTED`/`PAID` y solicita
   `NotifyOrder.corpo`.
8. `business-bookings-subscriber` consume el evento corporativo y llama a Business Bookings.

## Flujos alternativos y errores

### Falla después de confirmar el pago en el gateway

- **Se origina en**: `sky-ms-wallet` — `BaseSettleOrderUseCase:exec`.
- **Propagación**: marca error Wallet, persiste el pago y puede iniciar retry de captura; no revierte
  pagos parciales porque el gateway ya confirmó.
- **Resultado observable**: pago que requiere reconciliación o reintento de publicación.
- **Evidencia**: `Confirmado` — rama `post-settle` explícita.

### Falla al crear la orden corporativa

- **Se origina en**: `reservation-order` — `CreateOrderCCInteractor:execute`.
- **Propagación**: devuelve un envelope `error`; el controller lo convierte en error HTTP.
- **Resultado observable**: no se confirma la creación de la orden.
- **Evidencia**: `Confirmado` — interactor y controller.

### Falla del subscriber sin DLQ habilitada

- **Se origina en**: `reservation-order-subscriber` — `RabbitMQService:handleRetryOrDlq`.
- **Propagación**: cuando el binding no declara `hasDlq`, registra warning y hace `ack` sin retry.
- **Resultado observable**: el evento no vuelve a procesarse automáticamente.
- **Evidencia**: `Confirmado` para el comportamiento de código y el contrato base de
  `CREATE_ORDER_CC` sin `hasDlq`; runtime no verificado.

### Datos de `orderManager` con formas distintas

- **Se origina en**: `sky-ms-wallet` — `PublishPaymentProcessUseCase:exec`.
- **Propagación**: Wallet emite `documentNumber` y `documentType` planos, mientras
  `reservation-order` lee `orderManager.document.number` y `.type`.
- **Resultado observable**: nombre, email y teléfono se conservan, pero documento puede quedar vacío.
- **Evidencia**: `Contradicho` — productor, DTO y helper no comparten la misma forma.

### Falla al propagar a Business Bookings

- **Se origina en**: `business-bookings-subscriber` — `RegisterReservationInteractor:rpcHandler`.
- **Propagación**: captura la excepción y registra error sin relanzarla.
- **Resultado observable**: la orden ya existe, pero el alta corporativa puede quedar ausente.
- **Evidencia**: `Confirmado` en el subscriber; reintento del cliente HTTP depende de configuración.

### Evento legado o RPP

- **Se origina en**: `management-payment-link-subscriber-ms`.
- **Propagación**: sin `registryId` ejecuta el procesador legado; con `registryId` y etapa `IS`
  retorna para delegar el RPP fuera de este mapa.
- **Resultado observable**: el camino legado puede crear una orden por `created.order.link`; RPP no
  lo hace mediante ese consumidor.
- **Evidencia**: `Confirmado` desde el consumidor; productor legado y consumidor RPP fuera de alcance.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| link creado y correo solicitado | `sky-ms-wallet-bo` | respuesta `Link created` y llamada de envío | Confirmado por código |
| pago aprobado publicado | `payment-management-publisher-ms` | envelope Rabbit `paymentApproved` | Confirmado por código |
| orden corporativa persistida | `reservation-order` | documento con estados `EMITTED` y `PAID` | Confirmado por código/config base |
| evento corporativo solicitado | `reservation-order` | llamada al publisher con `NotifyOrder.corpo` | Confirmado hasta el wrapper |
| alta/actualización corporativa solicitada | `business-bookings-subscriber` | llamada del cliente HTTP | Confirmado hasta el caller |
| funcionamiento en un ambiente concreto | despliegue | identidad, config cargada y correlación runtime | Faltante |

## Gaps y preguntas abiertas

- [ ] Determinar qué archivo de `reservation-order-subscriber` carga cada ambiente desplegado y
  alinear `payment_link-is`, `created.order.contact` y los valores de prueba `contactccc`/`cc-tst`.
- [ ] Corregir o retirar `CREATE_ORDER_LINK_testing` en la configuración QA; no coincide con el caso
  que el subscriber deriva a `URL_CREATION`.
- [ ] Alinear `orderManager`: Wallet emite campos de documento planos y `reservation-order` espera
  el objeto `document`.
- [ ] Verificar el runtime genérico de `reservation-order-publisher` y el receptor HTTP final de
  Business Bookings.
- [ ] Definir si `wallet-management-payment-link / PAYMENT_LINK-IS` continúa soportado; si no,
  retirar publisher/subscriber/procesador y bindings legados.
- [ ] Crear un mapa separado para RPP con `registryId`; el subscriber legado lo delega explícitamente.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `portal_wallet_back_office` | `origin/main` / `fd60b216d2b1` | `src/api/request/link.js:saveLinkCharge` | ruta vigente del backoffice |
| `sky-ms-wallet-bo` | `origin/main` / `37d488707ed1` | `routes/link/index.ts`; `CreateChargeLinkUseCase.ts` | creación, persistencia y envío |
| `app-retail-payment-link` | `origin/main` / `e4f5b5bfed82` | `api-wallet.request.ts`; `AppRetailPaymentLink.vue` | lookup y autenticación |
| `app-retail-payment-process` | `origin/main` / `48733dd81dcd` | `wallet-ms.requests.ts` | inicio, captura y estado |
| `sky-ms-wallet` | `origin/main` / `fd6543212af0` | `routes/wallet*.ts`; `BaseSettleOrderUseCase.ts`; `PublishPaymentProcessUseCase.ts`; `payment-process.ts` | post-settle, payload y `payment_link-is` |
| `payment-management-publisher-ms` | `origin/main` / `1b125c9aae2b` | `payment-process.controller.ts`; interactor; `rabbit.emiter.ts` | publicación Rabbit genérica |
| `reservation-order-subscriber` | `origin/main` / `6b20fdf916b7` | `app.module.ts`; `rabbitmq.config.ts`; `rabbitmq.service.ts` | carga de bindings y reenvío HTTP |
| `reservation-order` | `origin/main` / `33bb6a854f64` | `order.controller.ts`; `create-order-cc.interactor.ts`; `create-order.helper.ts`; publisher client | contrato CC, persistencia y publicación corporativa |
| `reservation-order-publisher` | `origin/main` / `9c3e2ea8d501` | `Dockerfile`; inventario del repo | wrapper de `event-publisher`, sin contrato interno visible |
| `business-bookings-subscriber` | `origin/main` / `3f361322cfbb` | `register-reservation.interactor.ts`; `business-bookings.client.ts` | consumo corpo y llamada HTTP |
| `configuration-development-k8s` | `origin/master` / `9d12cf10fb7d` | archivos `reservation-order-subscriber*.yml`; `reservation-order.yml` | contrato base y variantes QA/Stage |
| `configuration-qa-k8s` | `origin/master` / `ca8af3d6c872` | `reservation-order-subscriber.yml`; `process-payment-link-bl.yml` | bindings QA y eventos legados |
| `configuration-tsts-k8s` | `origin/master` / `bee3a599d2ec` | `reservation-order-subscriber.yml`; `process-payment-link-bl.yml` | bindings TSTS y eventos legados |
| `management-payment-link-publisher-ms` | `origin/main` / `7743d408fff8` | controller, interactor y publisher | receptor genérico legado sin caller localizado |
| `management-payment-link-subscriber-ms` | `origin/main` / `8935c3cc8d08` | subscriber, interactor y cliente HTTP | consumo legado y bypass RPP |
| `process-payment-link-bl` | `origin/main` / `6b24b8d7ea05` | `reservation.interactor.ts`; `payment-link.service.ts` | procesamiento y eventos legados |
| `reservation-order-creation` | `origin/main` / `39c1d36a9a5f` | `order.controller.ts`; `create-order-paymentlink.interactor.ts` | creación del camino legado |

## Notas manuales

Este mapa no copia URLs de ambientes, credenciales ni payloads sensibles. La ruta principal es una
conclusión de código y configuración versionada, no evidencia de despliegue o ejecución. La creación
y actualización del documento continúan siendo manuales; no hay scheduler ni detección automática
de obsolescencia.
