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
  - management-payment-link-publisher-ms
  - management-payment-link-subscriber-ms
  - process-payment-link-bl
  - reservation-order-subscriber
  - reservation-order-creation
  - reservation-order-publisher
status: blocked
last_verified: 2026-09-02
---

# Flujo end-to-end — Payment Link Corporativo

Un operador crea y envía un link de cobro para un PNR corporativo. El cliente abre el link,
se autentica cuando corresponde y completa el pago en Wallet. El objetivo de negocio es que el
pago aprobado continúe hasta el procesamiento de la reserva y la creación o actualización de la
orden; ese resultado no puede declararse end-to-end porque falta el productor del evento legado.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `unknown-session-model`
- **Entrada**: envío del formulario de creación de link desde el backoffice de Wallet
- **Resultado esperado**: pago aprobado procesado y reserva representada en una orden persistida

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Creación y correo del link; lectura del link; inicio del pago; publicación de `wallet-order-settled / payment_link-is`; y, como tramo separado, consumo de `PAYMENT_LINK-IS`, procesamiento de reserva y creación de orden por Payment Link. |
| Inferencia | La configuración desplegada enlaza `reservation-order / created.order.link` con `CREATE_ORDER_LINK`; el código carga esa relación desde configuración, pero este documento no verificó un ambiente. |
| Faltante | Un productor vigente que publique el pago aprobado en `wallet-management-payment-link / PAYMENT_LINK-IS` o una transformación demostrable desde `wallet-order-settled / payment_link-is`. |
| Contradicho | El mapa histórico ubicaba la creación en `/wallet-bo/link/charge-link` y conectaba Wallet directamente con `management-payment-link-publisher-ms`; el código vigente usa `/wallet-bo/v2/link/charge-link` y no contiene esa llamada. |

## Vista general

```mermaid
flowchart TD
    A["Operador crea link"] -->|"Confirmado"| B["sky-ms-wallet-bo\ncrea y envía link"]
    B -->|"Confirmado"| C["Cliente abre link\ny se autentica"]
    C -->|"Confirmado"| D["app-retail-payment-process\ninicia pago"]
    D -->|"Confirmado"| E["sky-ms-wallet\nprocesa pago"]
    E -->|"Confirmado"| F["wallet-order-settled\npayment_link-is"]
    F -.->|"Faltante: productor o transformación"| G["wallet-management-payment-link\nPAYMENT_LINK-IS"]
    G -->|"Confirmado desde el consumidor"| H["management-payment-link-subscriber-ms"]
    H -->|"Confirmado"| I["process-payment-link-bl"]
    I -->|"Inferencia: config de ambiente"| J["reservation-order-subscriber"]
    J -->|"Confirmado por código genérico"| K["reservation-order-creation\npersiste orden"]
```

## Alcance

- **Inicio**: `saveLinkCharge(link)` desde el backoffice.
- **Fin**: orden de Payment Link persistida y notificación de orden Sabre solicitada.
- **Incluye**: creación del link, autenticación corporativa, inicio/captura/consulta del pago,
  eventos posteriores al pago, procesamiento de reserva y creación de orden.
- **No incluye**: implementación interna de cada medio de pago, detalles de Sabre, correo renderizado,
  despliegues, configuración efectiva de un ambiente ni el flujo RPP que contiene `registryId`.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `portal_wallet_back_office` | mdp | UI que solicita el link de cobro | `origin/main` / `fd60b216d2b1` |
| `sky-ms-wallet-bo` | mdp | valida, crea, persiste y envía el link | `origin/main` / `37d488707ed1` |
| `app-retail-payment-link` | mdp | resuelve el link y controla autenticación corporativa | `origin/main` / `e4f5b5bfed82` |
| `app-retail-payment-process` | mdp | inicia, captura y consulta el pago | `origin/main` / `48733dd81dcd` |
| `sky-ms-wallet` | mdp | procesa el pago y arma el evento aprobado | `origin/main` / `fd6543212af0` |
| `payment-management-publisher-ms` | mdp | publica el evento de Wallet con exchange y routing recibidos | `origin/main` / `1b125c9aae2b` |
| `management-payment-link-publisher-ms` | mdp | publicador genérico del tramo Payment Link legado | `origin/main` / `7743d408fff8` |
| `management-payment-link-subscriber-ms` | mdp | consume Payment Link y llama al procesador de reserva | `origin/main` / `8935c3cc8d08` |
| `process-payment-link-bl` | mdp | procesa la reserva y emite éxito o falla | `origin/main` / `6b24b8d7ea05` |
| `reservation-order-subscriber` | orden | traduce eventos configurados a llamadas HTTP de orden | `origin/main` / `6b20fdf916b7` |
| `reservation-order-creation` | orden | reconstruye desde Sabre y persiste la orden | `origin/main` / `39c1d36a9a5f` |
| `reservation-order-publisher` | orden | wrapper del runtime genérico configurado para publicar la notificación | `origin/main` / `9c3e2ea8d501` |

## Lectura por fases

### Fase 1 — Se crea y distribuye el link

- **Entrada**: datos del cobro, PNR, canal, mercado, destinatario y monto.
- **Componente**: `portal_wallet_back_office` — `src/api/request/link.js:saveLinkCharge`.
- **Comportamiento**: envía `POST /wallet-bo/v2/link/charge-link`.
- **Salida**: `sky-ms-wallet-bo` genera un link con etapa `CHARGE`, lo persiste mediante su cliente
  CRUD y solicita el correo al destinatario.
- **Evidencia**: `Confirmado` — cliente y ruta del servidor coinciden; el caso de uso valida campos,
  genera la URL, guarda el link y llama a `SendPaymentLinkUsecase`.

### Fase 2 — El cliente abre el link

- **Entrada**: URL recibida por el cliente.
- **Componente**: `app-retail-payment-link` — `src/api/api-wallet.request.ts:getPaymenFromLink`
  y `src/AppRetailPaymentLink.vue`.
- **Comportamiento**: consulta `POST /wallet/link/get-by-url`, identifica canales corporativos y
  redirige a login cuando falta una sesión corporativa.
- **Salida**: datos del link cargados en el store de pago o navegación a login corporativo.
- **Evidencia**: `Confirmado` — el frontend emite la ruta y `sky-ms-wallet/routes/wallet.ts`
  registra el receptor `getLinkFromUrl`.

### Fase 3 — Se inicia y observa el pago

- **Entrada**: selección de medio de pago y datos del cobro.
- **Componente**: `app-retail-payment-process` — `src/api/wallet-ms.requests.ts`.
- **Comportamiento**: inicia el pago con `POST /v2/wallet/payment`; según el medio puede ejecutar
  captura y consulta `GET /wallet/payment/status/:paymentId`.
- **Salida**: operación de Wallet creada, capturada o consultada.
- **Evidencia**: `Confirmado` — las rutas cliente coinciden con `sky-ms-wallet/routes/wallet-v2.ts`
  y `sky-ms-wallet/routes/wallet.ts`.

### Fase 4 — Wallet publica el pago aprobado

- **Entrada**: pago liquidado cuyo `payment.metadata.link` identifica Payment Link.
- **Componente**: `sky-ms-wallet` —
  `application/usecases/payment-management-publisher/PublishPaymentProcessUseCase.ts` y
  `application/services/payment-management-publisher/requests/payment-process.ts`.
- **Comportamiento**: normaliza `IS` y `WEB-IS` a `payment_link-is`, arma un evento
  `paymentApproved` y llama `POST /publish/payment-process`.
- **Salida**: `payment-management-publisher-ms` publica en el exchange configurado por
  `EXCHANGE_ORDER_SETTLED`, con routing key `payment_link-is`.
- **Evidencia**: `Confirmado` — el caller, el controlador receptor y el emisor Rabbit aceptan los
  mismos campos `exchange`, `routingKey`, `eventName` y `data`.

### Fase 5 — Queda abierto el salto al procesador de Payment Link

- **Entrada**: `wallet-order-settled / payment_link-is`.
- **Componente**: límite entre `payment-management-publisher-ms` y
  `management-payment-link-subscriber-ms`.
- **Comportamiento**: no se encontró código vigente que transforme o replique este evento hacia
  `wallet-management-payment-link / PAYMENT_LINK-IS`.
- **Salida**: continuidad end-to-end no demostrada.
- **Evidencia**: `Faltante` — el consumidor de destino existe, pero su productor no aparece en los
  repositorios vigentes revisados.

### Fase 6 — El tramo legado procesa la reserva

- **Entrada**: evento en la queue `wallet-management-payment-link` con routing key
  `PAYMENT_LINK-IS` y sin `registryId`.
- **Componente**: `management-payment-link-subscriber-ms` —
  `src/microservice/user-interface/rabbit-mq/rabbit-mq.subscriber.ts`.
- **Comportamiento**: deriva la etapa `IS` y llama `POST /reservation` en
  `process-payment-link-bl`. Si existe `registryId`, retorna sin llamar a ese servicio porque el
  flujo RPP se delega fuera de este mapa.
- **Salida**: solicitud de procesamiento de reserva con PNR y detalles de pago.
- **Evidencia**: `Confirmado` — decorator, interactor y cliente HTTP coinciden.

### Fase 7 — Se emite el resultado de la reserva

- **Entrada**: reserva procesada por `process-payment-link-bl`.
- **Componente**: `process-payment-link-bl` —
  `src/microservice/application-core/reservation/use-cases/reservation.interactor.ts` y
  `src/microservice/application-core/services/payment-link.service.ts`.
- **Comportamiento**: en éxito publica el evento de creación de orden; en error publica tanto el
  evento de pago fallido como el de creación fallida.
- **Salida**: evento Rabbit configurado por `RESERVATION_ORDER_*` o `WALLET_ORDER_SETTLED_*`.
- **Evidencia**: `Confirmado` para la decisión del código; `Inferencia` para los nombres efectivos
  de exchange/routing porque dependen de configuración de ambiente.

### Fase 8 — Se crea la orden de Payment Link

- **Entrada**: evento configurado como `CREATE_ORDER_LINK`.
- **Componente**: `reservation-order-subscriber` —
  `src/microservice/infraestructure/rabbitmq/services/rabbitmq.service.ts`.
- **Comportamiento**: resuelve URL, endpoint y método desde configuración y reenvía
  `serializedMessage.data` a `reservation-order-creation`.
- **Salida**: `POST /v1/reservation-order/link` cuando la configuración mantiene el contrato
  esperado.
- **Evidencia**: `Inferencia` — ambos extremos implementan el caso de uso, pero falta verificar los
  valores efectivos de la configuración cargada.

### Fase 9 — La orden queda persistida

- **Entrada**: DTO de reserva recibido en `/v1/reservation-order/link`.
- **Componente**: `reservation-order-creation` —
  `src/microservice/application-core/order/create/interactors/create-order-paymentlink.interactor.ts`.
- **Comportamiento**: recupera el PNR desde Sabre, incorpora datos de pago y trazabilidad
  corporativa cuando existen, persiste la orden y solicita una notificación con el routing key
  configurado para orden Sabre.
- **Salida**: documento en la colección `reservation-order` y llamada a
  `reservation-order-publisher`.
- **Evidencia**: `Confirmado` — controlador, interactor, gateway y cliente del publisher coinciden.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `portal_wallet_back_office` | `POST /wallet-bo/v2/link/charge-link` | `sky-ms-wallet-bo` | crea y envía el link | Confirmado: `src/api/request/link.js` + `routes/link/index.ts` |
| `app-retail-payment-link` | `POST /wallet/link/get-by-url` | `sky-ms-wallet` | recupera el link por URL | Confirmado: `src/api/api-wallet.request.ts` + `routes/wallet.ts` |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-ms-wallet` | inicia el pago | Confirmado: `src/api/wallet-ms.requests.ts` + `routes/wallet-v2.ts` |
| `sky-ms-wallet` | `POST /publish/payment-process` | `payment-management-publisher-ms` | solicita publicación del pago | Confirmado: request de Wallet + `payment-process.controller.ts` |
| Productor no identificado | `POST /publish/reservation` | `management-payment-link-publisher-ms` | publicaría el evento Payment Link | Faltante: el receptor existe, no el caller vigente |
| `management-payment-link-subscriber-ms` | `POST /reservation` | `process-payment-link-bl` | procesa la reserva pagada | Confirmado: interactor + clientes/controlador |
| `reservation-order-subscriber` | ruta configurada para `CREATE_ORDER_LINK` | `reservation-order-creation` | crea la orden desde Payment Link | Inferencia: receptor `/v1/reservation-order/link`; falta config efectiva |
| `reservation-order-creation` | endpoint configurado del publisher | `reservation-order-publisher` | solicita notificación de orden Sabre | Confirmado en el cliente emisor; faltante en destino porque el repo solo fija una imagen genérica |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `payment_link-is` | consumidores fuera de este mapa | propaga `paymentApproved` | Confirmado en productor; no es el contrato del subscriber legado |
| Productor no identificado | `wallet-management-payment-link` / `PAYMENT_LINK-IS` | `wallet-management-payment-link` / `management-payment-link-subscriber-ms` | dispara procesamiento de reserva | Faltante en productor; confirmado en consumidor |
| `process-payment-link-bl` | valores `RESERVATION_ORDER_EXCHANGE` / `RESERVATION_ORDER_SUCCESS_ROUTING_KEY` | binding configurado / `reservation-order-subscriber` | solicita creación de orden | Inferencia: publicación y consumidor genérico confirmados, valores de ambiente faltantes |
| `process-payment-link-bl` | valores de falla configurados | consumidores configurados | informa falla de procesamiento | Confirmado en productor; consumidores de ambiente no verificados |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-link` | `/:language/:homeMarket/login?isCorpo=true` | login corporativo | exige sesión para el canal corporativo | Confirmado: `AppRetailPaymentLink.vue` |
| `app-retail-payment-link` | store `paymentLink` | `app-retail-payment-process` | entrega contexto de link, canal y montos al pago | Confirmado en consumidor del store; no se afirma orden de montaje del root-config |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-wallet-bo` | store de links vía `ms-wallet-crud` | crea el link de etapa `CHARGE` | link nuevo → disponible para envío | `CreateChargeLinkUseCase:exec` |
| `sky-ms-wallet` | pago Wallet | crea/consulta/captura | creado → resultado del gateway | rutas Wallet y llamadas del frontend; detalle por gateway fuera de alcance |
| `process-payment-link-bl` | log de Payment Link | registra resultado | procesamiento → `SUCCESS` o `ERROR` | `ReservationInteractor:execute` |
| `reservation-order-creation` | `reservation-order` | crea documento | inexistente → orden Payment Link persistida | `CreateOrderPaymentLinkInteractor:execute` |

## Happy path

1. El operador envía el cobro y `sky-ms-wallet-bo` crea, persiste y envía el link.
2. El cliente abre el link, completa la autenticación corporativa y el frontend carga sus datos.
3. `app-retail-payment-process` inicia el pago en `sky-ms-wallet`.
4. Wallet publica `paymentApproved` en `wallet-order-settled / payment_link-is`.
5. La continuidad al evento `wallet-management-payment-link / PAYMENT_LINK-IS` queda bloqueada por
   falta de productor verificable.
6. Si ese evento existe, el subscriber llama a `process-payment-link-bl`, que procesa la reserva.
7. Con la configuración esperada, se crea y persiste la orden de Payment Link.

## Flujos alternativos y errores

### Link inválido o sesión corporativa ausente

- **Se origina en**: `app-retail-payment-link` — `src/AppRetailPaymentLink.vue`.
- **Propagación**: una respuesta inválida impide cargar el contexto; una sesión ausente redirige a
  login con `isCorpo=true`.
- **Resultado observable**: error del link o pantalla de login.
- **Evidencia**: `Confirmado` — ramas explícitas del componente.

### Fallo al procesar la reserva

- **Se origina en**: `process-payment-link-bl` — `ReservationInteractor:execute`.
- **Propagación**: publica los eventos configurados de pago fallido y creación de orden fallida;
  además registra el estado `ERROR`.
- **Resultado observable**: la orden de éxito no se publica y quedan eventos de compensación.
- **Evidencia**: `Confirmado` para las llamadas; `Inferencia` para el routing efectivo del ambiente.

### Evento RPP con `registryId`

- **Se origina en**: `management-payment-link-subscriber-ms` — `RabbitMQSubscriber:managePaymentLink`.
- **Propagación**: para etapa `IS` retorna sin invocar `process-payment-link-bl`.
- **Resultado observable**: este camino no crea la orden mediante el tramo legado documentado aquí.
- **Evidencia**: `Confirmado` — condición explícita; el consumidor RPP responsable está fuera de
  alcance.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| link creado y correo solicitado | `sky-ms-wallet-bo` | respuesta `Link created` y resultado del envío | Confirmado por código, no por runtime |
| pago iniciado y consultable | `sky-ms-wallet` | endpoints de creación/captura/status | Confirmado por contrato, no por runtime |
| evento `paymentApproved` publicado | `payment-management-publisher-ms` | envelope Rabbit emitido | Confirmado por código, no por runtime |
| reserva procesada | `process-payment-link-bl` | respuesta HTTP y log `SUCCESS`/`ERROR` | Confirmado solo si llega el evento legado |
| orden Payment Link persistida | `reservation-order-creation` | documento `reservation-order` | Bloqueado end-to-end por salto faltante y config no verificada |

## Gaps y preguntas abiertas

- [ ] Identificar el productor actual de `wallet-management-payment-link / PAYMENT_LINK-IS` o
  demostrar la transformación desde `wallet-order-settled / payment_link-is`.
- [ ] Verificar en una fuente de configuración vigente que éxito y falla de `process-payment-link-bl`
  usan los bindings esperados por `reservation-order-subscriber`.
- [ ] Verificar el endpoint y routing key efectivos usados por `reservation-order-publisher` después
  de crear una orden Payment Link.
- [ ] Separar en otro mapa el flujo RPP con `registryId`, que el subscriber actual delega sin llamar
  a `process-payment-link-bl`.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `portal_wallet_back_office` | `origin/main` / `fd60b216d2b1` | `src/api/request/link.js:saveLinkCharge` | ruta vigente del backoffice |
| `sky-ms-wallet-bo` | `origin/main` / `37d488707ed1` | `routes/link/index.ts`; `application/usecases/link/CreateChargeLinkUseCase.ts` | receptor, persistencia y envío del link |
| `app-retail-payment-link` | `origin/main` / `e4f5b5bfed82` | `src/api/api-wallet.request.ts`; `src/AppRetailPaymentLink.vue` | lookup y autenticación corporativa |
| `app-retail-payment-process` | `origin/main` / `48733dd81dcd` | `src/api/wallet-ms.requests.ts` | inicio, captura y estado del pago |
| `sky-ms-wallet` | `origin/main` / `fd6543212af0` | `routes/wallet.ts`; `routes/wallet-v2.ts`; `PublishPaymentProcessUseCase.ts`; `requests/payment-process.ts` | endpoints y publicación `payment_link-is` |
| `payment-management-publisher-ms` | `origin/main` / `1b125c9aae2b` | `payment-process.controller.ts`; `publish-create-payment-process.interactor.ts`; `rabbit.emiter.ts` | publicación genérica de pago |
| `management-payment-link-publisher-ms` | `origin/main` / `7743d408fff8` | `payment-link-publisher.controller.ts`; `publish-payment-link.interactor.ts`; `rabbit-mq.publisher.ts` | receptor y publicador genérico legado |
| `management-payment-link-subscriber-ms` | `origin/main` / `8935c3cc8d08` | `rabbit-mq.subscriber.ts`; `payment-link-reservation.interactor.ts`; `process-payment-link-bl.client.ts` | binding y llamada al procesador |
| `process-payment-link-bl` | `origin/main` / `6b24b8d7ea05` | `reservation.interactor.ts`; `payment-link.service.ts` | éxito, error y publicación posterior |
| `reservation-order-subscriber` | `origin/main` / `6b20fdf916b7` | `app.module.ts`; `rabbitmq.service.ts` | consumo dinámico y reenvío HTTP |
| `reservation-order-creation` | `origin/main` / `39c1d36a9a5f` | `order.controller.ts`; `create-order-paymentlink.interactor.ts`; `reservation-order-publisher.client.ts` | creación, persistencia y notificación de orden |
| `reservation-order-publisher` | `origin/main` / `9c3e2ea8d501` | `Dockerfile`; inventario del repositorio | wrapper de `event-publisher`; no expone el contrato interno de publicación |

## Notas manuales

El documento reemplaza el mapa histórico solo como fuente QDD versionada; no copia URLs de ambiente,
credenciales ni payloads sensibles. La automatización de creación o actualización queda fuera de
alcance por decisión explícita: cada refresh requiere una solicitud manual y nueva verificación.
