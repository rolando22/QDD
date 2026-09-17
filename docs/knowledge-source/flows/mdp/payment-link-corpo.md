---
type: cross-repository-flow
flow_id: payment-link-corpo
owner_domain: mdp
participating_domains:
  - mdp
  - corporativo
  - venta-inicial
  - orden
repositories:
  - portal_wallet_back_office
  - sky-ms-wallet-bo
  - app-retail-payment-link
  - app-retail-payment-process
  - sky-wallet-api
  - sky-ms-wallet
  - payment-management-publisher-ms
  - business-movements
  - initial-sale-registry-management
  - management-payment-link-publisher-ms
  - management-payment-link-subscriber-ms
  - process-payment-link-bl
  - reservation-order-subscriber
  - reservation-order
  - reservation-order-creation
  - reservation-order-publisher
  - business-bookings-subscriber
  - configuration-development-k8s
  - configuration-qa-k8s
status: blocked
last_verified: 2026-09-02
---

# Flujo end-to-end — Payment Link Corporativo

Un operador crea y envía un link de cobro para un PNR corporativo. El cliente abre el link,
se autentica cuando corresponde y paga en Wallet. En QA y Stage, el procesamiento posterior espera
el pipeline legado `PAYMENT_LINK-IS`; el productor vigente de ese evento no aparece en los
repositorios revisados, por lo que el flujo completo permanece bloqueado a nivel de evidencia.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `unknown-session-model`
- **Entrada**: envío del formulario de creación de link desde el backoffice de Wallet
- **Resultado esperado**: pago aprobado, movimiento corporativo registrado y procesamiento de
  reserva completado en QA y Stage

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Creación y envío del link; lectura y autenticación; pago; publicación `wallet-order-settled / payment_link-is`; consumo por `business-movements`; skip explícito en `initial-sale-registry-management` para corporativo sin `registryId`; handler legado de `PAYMENT_LINK-IS`; procesamiento de reserva y publicación activa de `created.order.link`. |
| Inferencia | El runtime de QA y Stage carga exactamente las configuraciones versionadas y ejecuta los consumidores encontrados en código. |
| Faltante | Productor y exchange vigentes de `PAYMENT_LINK-IS` hacia la queue `wallet-management-payment-link`; caller de `sendEventToPublish`; continuidad hacia `created.order.contact`, orden corporativa y Business Bookings; identidad desplegada y correlación runtime. |
| Contradicho | El mapa histórico afirmaba una llamada directa de Wallet a `management-payment-link-publisher-ms`, pero Wallet publica mediante `payment-management-publisher-ms`. Si se reactiva `created.order.contact`, el payload `orderManager` tampoco coincide con la forma que lee `reservation-order`. |

## Vista general

```mermaid
flowchart TD
    A["Operador crea link"] -->|"Confirmado"| B["Cliente abre y paga"]
    B -->|"Confirmado"| C["sky-ms-wallet"]
    C -->|"wallet-order-settled\npayment_link-is"| D["Evento de pago vigente"]
    D -->|"Confirmado en código"| BM["business-movements\nregistra PAID"]
    D -->|"Confirmado en código"| RPP["initial-sale-registry-management\nskip corpo sin registryId"]
    D -.->|"Productor y exchange faltantes"| E["PAYMENT_LINK-IS\nqueue wallet-management-payment-link"]
    E -->|"Handler confirmado"| F["management-payment-link-subscriber-ms"]
    F -->|"POST /reservation"| G["process-payment-link-bl"]
    G -->|"created.order.link"| I["reservation-order-creation\n/v1/reservation-order/link"]
    G -.->|"Método sin caller"| H["created.order.contact\n/v1/order/cc"]
    H -.->|"No demostrado"| J["NotifyOrder.corpo\nBusiness Bookings"]
```

## Alcance

- **Inicio**: `saveLinkCharge(link)` desde el backoffice.
- **Fin confirmado**: movimiento corporativo `PAID` solicitado a persistencia por
  `business-movements`; el procesamiento de reserva queda condicionado al salto legado faltante.
- **Incluye**: código vigente y configuración versionada de QA y Stage para creación del link,
  autenticación, pago, procesamiento posterior, creación de orden y ramas de error.
- **No incluye**: ambientes fuera de QA y Stage, implementación interna de gateways, detalles Sabre,
  entrega efectiva de correo, despliegue actual, receptor final de Business Bookings ni el flujo RPP
  con `registryId`.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `portal_wallet_back_office` | mdp | UI que solicita el link de cobro | `origin/main` / `fd60b216d2b1` |
| `sky-ms-wallet-bo` | mdp | valida, crea, persiste y envía el link | `origin/main` / `37d488707ed1` |
| `app-retail-payment-link` | mdp | resuelve el link y controla autenticación corporativa | `origin/main` / `e4f5b5bfed82` |
| `app-retail-payment-process` | mdp | inicia, captura y consulta el pago contra la superficie pública `/wallet` | `origin/main` / `48733dd81dcd` |
| `sky-wallet-api` | mdp | fachada pública que reenvía `/v2/wallet/payment` a `sky-ms-wallet` | `main` / `eeb260581935` |
| `sky-ms-wallet` | mdp | procesa el pago y arma el evento aprobado | `origin/main` / `fd6543212af0` |
| `payment-management-publisher-ms` | mdp | publica el evento de Wallet en RabbitMQ | `origin/main` / `1b125c9aae2b` |
| `business-movements` | corporativo | consume el pago y registra el movimiento `PAID` | `origin/main` / `6d508adeb513` |
| `initial-sale-registry-management` | venta inicial | consume el evento y omite corporativo sin `registryId` | `origin/main` / `10ebdcdddcf3` |
| `management-payment-link-publisher-ms` | mdp | publica eventos genéricos del pipeline legado | `origin/main` / `7743d408fff8` |
| `management-payment-link-subscriber-ms` | mdp | consume `PAYMENT_LINK-IS` y llama al procesador | `origin/main` / `8935c3cc8d08` |
| `process-payment-link-bl` | mdp | procesa la reserva, emite `created.order.link` y conserva un publicador sin caller | `origin/main` / `6b24b8d7ea05` |
| `reservation-order-subscriber` | orden | deriva eventos de orden hacia servicios HTTP | `origin/main` / `6b20fdf916b7` |
| `reservation-order` | orden | crea la orden corporativa del evento de contacto | `origin/main` / `33bb6a854f64` |
| `reservation-order-creation` | orden | crea la orden del evento `created.order.link` | `origin/main` / `39c1d36a9a5f` |
| `reservation-order-publisher` | orden | wrapper genérico de publicación posterior | `origin/main` / `9c3e2ea8d501` |
| `business-bookings-subscriber` | corporativo | registra la reserva corporativa fuera de BNPL | `origin/main` / `3f361322cfbb` |
| `configuration-development-k8s` | plataforma | configuración versionada de Stage | `origin/master` / `9d12cf10fb7d` |
| `configuration-qa-k8s` | plataforma | configuración versionada de QA | `origin/master` / `ca8af3d6c872` |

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
- **Evidencia**: `Confirmado` — el frontend y la superficie `/wallet/link/get-by-url` coinciden.
  El hop APIM hacia `sky-wallet-api` (y de ahí a `sky-ms-wallet`) es el mismo que el checkout
  retail; no hay llamada directa del MFE al adapter de pasarela.

### Fase 3 — Se inicia y liquida el pago

- **Entrada**: contexto del link y medio de pago elegido.
- **Componente**: `app-retail-payment-process` — `src/api/wallet-ms.requests.ts`; `sky-wallet-api`
  — `routes/wallet/wallet-v2.ts`; `sky-ms-wallet` — `routes/wallet-v2.ts` y `BaseSettleOrderUseCase.ts`.
- **Comportamiento**: inicia con `POST /v2/wallet/payment` contra la superficie pública `/wallet`;
  `sky-wallet-api` reenvía a `sky-ms-wallet`. Según el gateway captura y consulta el estado. Una
  vez confirmado, Wallet ejecuta las tareas post-settle.
- **Salida**: pago persistido y listo para publicación.
- **Evidencia**: `Confirmado` callers y orquestación post-settle. El binding APIM del segmento
  `/wallet` permanece inferido; ver `mdp/retail-checkout-payment.md`.

### Fase 4 — Wallet publica el pago aprobado

- **Entrada**: pago cuyo `payment.metadata.link` identifica Payment Link.
- **Componente**: `sky-ms-wallet` — `PublishPaymentProcessUseCase.ts` y
  `requests/payment-process.ts`.
- **Comportamiento**: arma `pnr`, canal, mercado, `paymentDetails`, datos tributarios y
  `orderManager`; normaliza `IS`/`WEB-IS` a `payment_link-is`; llama
  `POST /publish/payment-process`.
- **Salida**: `payment-management-publisher-ms` publica `paymentApproved` en
  `wallet-order-settled / payment_link-is`.
- **Evidencia**: `Confirmado` — caller, controlador receptor y emisor Rabbit comparten
  `exchange`, `routingKey`, `eventName` y `data`.

### Fase 5 — El evento vigente tiene dos consumidores confirmados en código

- **Entrada**: `wallet-order-settled / payment_link-is`.
- **Componente**: `business-movements` e `initial-sale-registry-management`.
- **Comportamiento**: `business-movements` valida el mensaje, obtiene el perfil corporativo y
  solicita persistir un movimiento `PAID`. `initial-sale-registry-management` reconoce el routing
  key, pero retorna sin procesarlo cuando el canal es corporativo y falta `registryId`.
- **Salida**: movimiento corporativo solicitado a persistencia y no-op explícito en el consumidor
  de venta inicial.
- **Evidencia**: `Confirmado` en código. La ejecución y persistencia efectivas en QA o Stage no se
  verificaron.

### Fase 6 — Queda abierto el salto al pipeline legado

- **Entrada**: `wallet-order-settled / payment_link-is`.
- **Componente**: límite entre `payment-management-publisher-ms` y
  `management-payment-link-subscriber-ms`.
- **Comportamiento**: no se encontró código vigente que publique o transforme el evento hacia el
  routing key `PAYMENT_LINK-IS` de la queue `wallet-management-payment-link`. El consumidor declara
  `exchange: ''`, por lo que tampoco confirma el exchange de entrada.
- **Salida**: continuidad al procesamiento de reserva no demostrada.
- **Evidencia**: `Faltante` — el productor termina en minúsculas; el siguiente handler confirmado
  comienza en mayúsculas, en otra queue y sin exchange identificado.

### Fase 7 — El pipeline legado procesa la reserva

- **Entrada**: `PAYMENT_LINK-IS` sin `registryId` en la queue `wallet-management-payment-link`.
- **Componente**: `management-payment-link-subscriber-ms` y `process-payment-link-bl`.
- **Comportamiento**: el subscriber deriva etapa `IS` y llama `POST /reservation`. El procesador
  ejecuta las operaciones de reserva y Sabre.
- **Salida**: resultado de procesamiento y eventos posteriores de orden.
- **Evidencia**: `Confirmado` desde el consumidor hacia adelante. Si el evento contiene `registryId`,
  el subscriber retorna porque ese caso se delega al flujo RPP.

### Fase 8 — El procesador publica un camino activo de orden

- **Entrada**: reserva procesada por `process-payment-link-bl`.
- **Componente**: `ReservationInteractor:execute` y `PaymentLinkService`.
- **Comportamiento**: al finalizar con éxito llama `publishEventCreateOrder` y publica
  `reservation-order / created.order.link`. En error publica `created.order.link.failure` y
  `wallet-order-settled / payment-link-error`.
- **Salida**: evento de creación o falla.
- **Evidencia**: `Confirmado` en el caller y en configuración QA. Stage confirma el consumidor, pero
  no se localizó la configuración Stage del exchange emisor de `process-payment-link-bl`.

### Fase 9 — La rama corporativa de contacto no está activa

- **Entrada potencial**: `created.order.contact`.
- **Componente**: `ReservationManagementSabreMSClient:sendEventToPublish`,
  `reservation-order-subscriber`, `reservation-order` y `business-bookings-subscriber`.
- **Comportamiento**: el método que arma `created.order.contact` existe, y QA/Stage tienen el
  consumidor hacia `POST /v1/order/cc`, pero `origin/main@6b24b8d7ea05` no invoca ese método.
- **Salida**: la orden corporativa `EMITTED`/`PAID` y `NotifyOrder.corpo` no forman parte del camino
  vigente demostrado.
- **Evidencia**: `Faltante` desde el caller; los contratos downstream existen de forma aislada.

### Fase 10 — Se crea la orden de Payment Link

- **Entrada**: `created.order.link`.
- **Componente**: `reservation-order-subscriber` y `reservation-order-creation`.
- **Comportamiento**: Stage deriva el evento a `POST /v1/reservation-order/link`. QA declara
  `CREATE_ORDER_LINK_testing`, que no coincide con el caso cargado por el subscriber.
- **Salida**: contrato downstream de creación disponible en Stage.
- **Evidencia**: consumidor y endpoint `Confirmados` en Stage; exchange del productor y ejecución
  runtime `Faltantes`. Configuración QA `Contradicha`.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `portal_wallet_back_office` | `POST /wallet-bo/v2/link/charge-link` | `sky-ms-wallet-bo` | crea y envía el link | Confirmado: caller y route |
| `app-retail-payment-link` | `POST /wallet/link/get-by-url` | `sky-wallet-api` → `sky-ms-wallet` | recupera el link | Confirmado caller y routes; APIM Inferencia |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-wallet-api` → `sky-ms-wallet` | inicia el pago | Confirmado caller, proxy y route v2; APIM Inferencia |
| `sky-ms-wallet` | `POST /publish/payment-process` | `payment-management-publisher-ms` | publica el pago vigente | Confirmado: request y controller |
| Caller no identificado | `POST /publish/reservation` | `management-payment-link-publisher-ms` | iniciaría el evento legado | Faltante: receptor existe, caller vigente no localizado |
| `management-payment-link-subscriber-ms` | `POST /reservation` | `process-payment-link-bl` | procesa la reserva | Confirmado: interactor y receptor |
| Método sin caller vigente | `POST /publish/reservation` | `management-payment-link-publisher-ms` | publicaría `created.order.contact` | Faltante: cliente y receptor existen, caller no localizado en el SHA citado |
| `reservation-order-subscriber` | `POST /v1/order/cc` | `reservation-order` | crearía orden corporativa | Contrato downstream confirmado; no alcanzado desde este flujo |
| `reservation-order-subscriber` | `POST /v1/reservation-order/link` | `reservation-order-creation` | crea orden Payment Link | Confirmado en Stage; bloqueado por config QA |
| `business-bookings-subscriber` | endpoint configurado de reserva | Business Bookings | crearía o actualizaría reserva corporativa | Downstream existente; no alcanzado desde este flujo |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `payment_link-is` | `CORP-BusinessMovement` / `business-movements` | registra movimiento `PAID` | Confirmado en código; runtime QA/Stage faltante |
| `payment-management-publisher-ms` | `wallet-order-settled` / `payment_link-is` | `initialSale-payment-queue` / `initial-sale-registry-management` | omite corpo sin `registryId` | Confirmado en código; runtime QA/Stage faltante |
| Productor no identificado | exchange no confirmado / `PAYMENT_LINK-IS` | `wallet-management-payment-link` / `management-payment-link-subscriber-ms` | iniciaría procesamiento legado | Queue, routing key y handler confirmados; productor/exchange faltantes |
| Método sin caller vigente | `reservation-order` / `created.order.contact` | `reservation-order` / `reservation-order-subscriber` | seleccionaría `CREATE_ORDER_CC` | Config consumidor confirmada en QA/Stage; publicación faltante |
| `process-payment-link-bl` | `reservation-order` / `created.order.link` | `reservation-order` / `reservation-order-subscriber` | selecciona creación Payment Link | Confirmado en QA; Stage confirma el consumidor, falta config del productor y diverge el `use_case` |
| `reservation-order-publisher` | `reservation-order` / `NotifyOrder.corpo` | `create-order` / `business-bookings-subscriber` | registraría reserva corporativa | Downstream existente; no alcanzado desde este flujo |

#### Divergencia de configuración entre QA y Stage

| Caso | QA | Stage | Efecto |
|---|---|---|---|
| `CREATE_ORDER_CC` | `created.order.contact` → `/v1/order/cc` | `created.order.contact` → `/v1/order/cc` | Sin divergencia |
| `CREATE_ORDER_LINK` | `use_case: CREATE_ORDER_LINK_testing` | `use_case: CREATE_ORDER_LINK` | QA no coincide con el nombre que `AppModule` carga ni con el branch que selecciona `URL_CREATION` |
| Endpoint de link | `/v1/reservation-order/link` | `/v1/reservation-order/link` | Sin divergencia |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-link` | `/:language/:homeMarket/login?isCorpo=true` | login corporativo | exige sesión para el canal | Confirmado: `AppRetailPaymentLink.vue` |
| `app-retail-payment-link` | store `paymentLink` | `app-retail-payment-process` | entrega link, canal y montos | Confirmado en consumidor; root-config fuera de alcance |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-wallet-bo` | store de links vía `ms-wallet-crud` | crea link | nuevo → etapa `CHARGE` disponible | `CreateChargeLinkUseCase:exec` |
| `sky-ms-wallet` | pago Wallet | crea, captura y actualiza | pendiente → resultado del gateway | rutas y `BaseSettleOrderUseCase` |
| `sky-ms-wallet` | link asociado | actualiza después del settle | activo → estado `2` | `BaseSettleOrderUseCase:exec` |
| `business-movements` | movimientos corporativos | crea | pago aprobado → `PAID` | `RegisterMovementInteractor:execute`; runtime no verificado |
| `process-payment-link-bl` | log Payment Link | registra procesamiento | procesamiento → `SUCCESS` o `ERROR` | `ReservationInteractor:execute` |
| `reservation-order` | `reservation-order` | reemplazaría BNPL previo y crearía | inexistente/reservada → `EMITTED` y `PAID` | Código downstream; caller `created.order.contact` faltante |
| `reservation-order-creation` | `reservation-order` | crea por `created.order.link` | inexistente → orden Payment Link | `CreateOrderPaymentLinkInteractor:execute` |

## Happy path

1. El operador crea el cobro y `sky-ms-wallet-bo` persiste y envía el link.
2. El cliente abre el link, completa la autenticación corporativa y carga el contexto.
3. `app-retail-payment-process` inicia o captura el pago en `sky-ms-wallet`.
4. Wallet publica `paymentApproved` en `wallet-order-settled / payment_link-is`.
5. `business-movements` consume el evento y solicita persistir el movimiento `PAID`.
6. `initial-sale-registry-management` consume el mismo evento y lo omite cuando es corporativo sin
   `registryId`.
7. La continuidad hacia `PAYMENT_LINK-IS` en la queue `wallet-management-payment-link` no está
   demostrada para QA o Stage.
8. Si ese mensaje llega, el subscriber legado llama a `process-payment-link-bl`; al finalizar, este
   publica `created.order.link`.
9. El contrato downstream de Stage derivaría `created.order.link` a `reservation-order-creation`,
   pero falta confirmar el exchange del productor; QA queda bloqueado por `CREATE_ORDER_LINK_testing`.

## Flujos alternativos y errores

### Falla después de confirmar el pago en el gateway

- **Se origina en**: `sky-ms-wallet` — `BaseSettleOrderUseCase:exec`.
- **Propagación**: marca error Wallet, persiste el pago y puede iniciar retry de captura; no revierte
  pagos parciales porque el gateway ya confirmó.
- **Resultado observable**: pago que requiere reconciliación o reintento de publicación.
- **Evidencia**: `Confirmado` — rama post-settle explícita.

### Salto post-pago sin productor

- **Se origina en**: límite entre el evento vigente de Wallet y el consumidor legado.
- **Propagación**: `payment_link-is` no coincide con `PAYMENT_LINK-IS`; la queue del consumidor es
  `wallet-management-payment-link`, pero el subscriber declara un exchange vacío.
- **Resultado observable**: no puede afirmarse que `process-payment-link-bl` se ejecute.
- **Evidencia**: `Faltante` — no hay caller o transformador vigente localizado.

### Configuración QA de `CREATE_ORDER_LINK`

- **Se origina en**: `configuration-qa-k8s:reservation-order-subscriber.yml`.
- **Propagación**: el `use_case` es `CREATE_ORDER_LINK_testing`; el subscriber busca ese nombre en
  `CLIENTS.RESERVATION_ORDER.USE_CASE` y no lo reconoce como un caso que use `URL_CREATION`.
- **Resultado observable**: endpoint o URL sin resolver para la rama `created.order.link`.
- **Evidencia**: `Contradicho` — configuración QA y código consumidor no comparten el identificador.

### Incompatibilidad del contrato `orderManager`

- **Se origina en**: `sky-ms-wallet` — `PublishPaymentProcessUseCase:exec`.
- **Propagación**: Wallet emite `documentNumber` y `documentType` planos, mientras
  `reservation-order` lee `orderManager.document.number` y `.type`.
- **Resultado observable**: si se reactiva `created.order.contact`, nombre, email y teléfono se
  conservan, pero el documento puede quedar vacío.
- **Evidencia**: `Contradicho` — productor, DTO y helper no comparten la misma forma.

### Método `created.order.contact` sin caller vigente

- **Se origina en**: `process-payment-link-bl` —
  `ReservationManagementSabreMSClient:sendEventToPublish`.
- **Propagación**: el método arma la publicación, pero no tiene invocaciones en
  `origin/main@6b24b8d7ea05`.
- **Resultado observable**: `/v1/order/cc`, `NotifyOrder.corpo` y Business Bookings no quedan
  demostrados desde este flujo.
- **Evidencia**: `Faltante` — código downstream presente, caller ausente.

### Falla al crear o propagar la orden corporativa

- **Se origina en**: `reservation-order` o `business-bookings-subscriber`.
- **Propagación**: `reservation-order` devuelve error HTTP si falla el interactor; el subscriber
  corporativo captura y registra fallas del cliente HTTP sin relanzarlas.
- **Resultado observable**: orden no creada o reserva corporativa no registrada en el destino.
- **Evidencia**: `Confirmado` — controllers e interactors.

### Evento RPP con `registryId`

- **Se origina en**: `management-payment-link-subscriber-ms`.
- **Propagación**: con etapa `IS` y `registryId` retorna sin llamar a `process-payment-link-bl`.
- **Resultado observable**: este pipeline legado no procesa el RPP.
- **Evidencia**: `Confirmado` — branch explícito; consumidor RPP responsable fuera de alcance.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| link creado y correo solicitado | `sky-ms-wallet-bo` | respuesta `Link created` y llamada de envío | Confirmado por código |
| pago aprobado publicado | `payment-management-publisher-ms` | envelope Rabbit `paymentApproved` | Confirmado por código |
| movimiento corporativo solicitado | `business-movements` | escritura con estado `PAID` | Confirmado en código; runtime faltante |
| skip de corpo sin `registryId` en consumidor RPP | `initial-sale-registry-management` | retorno antes del interactor | Confirmado en código; runtime faltante |
| entrada al procesador legado | productor no identificado | `PAYMENT_LINK-IS` en queue conocida, exchange desconocido | Faltante |
| orden Payment Link | `reservation-order-creation` | contrato downstream desde `created.order.link` | Consumidor/endpoint Stage confirmados; productor y runtime faltantes; config QA contradicha |
| orden corporativa y Business Bookings | caller de `created.order.contact` | `/v1/order/cc` y `NotifyOrder.corpo` | Faltante desde este flujo |
| funcionamiento en QA o Stage | despliegue | identidad, config cargada y correlación runtime | Faltante |

## Gaps y preguntas abiertas

- [ ] Identificar el productor y exchange actuales de `PAYMENT_LINK-IS` hacia la queue
  `wallet-management-payment-link`, o demostrar la transformación desde
  `wallet-order-settled / payment_link-is` en QA y Stage.
- [ ] Corregir o retirar `CREATE_ORDER_LINK_testing` en QA; Stage usa `CREATE_ORDER_LINK`.
- [ ] Determinar si `sendEventToPublish` debe volver a invocarse o retirarse; hoy
  `created.order.contact` no tiene caller vigente.
- [ ] Si se reactiva `created.order.contact`, alinear `orderManager`: Wallet emite campos de
  documento planos y `reservation-order` espera el objeto `document`.
- [ ] Verificar identidad desplegada, configuración cargada y correlación runtime en QA y Stage.
- [ ] Localizar la configuración Stage de `process-payment-link-bl` para confirmar el exchange de
  `created.order.link` también desde el productor.
- [ ] Verificar el wrapper de `reservation-order-publisher` y el receptor HTTP final de Business
  Bookings.
- [ ] Crear un mapa separado para RPP con `registryId`.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `portal_wallet_back_office` | `origin/main` / `fd60b216d2b1` | `src/api/request/link.js:saveLinkCharge` | ruta vigente del backoffice |
| `sky-ms-wallet-bo` | `origin/main` / `37d488707ed1` | `routes/link/index.ts`; `CreateChargeLinkUseCase.ts` | creación, persistencia y envío |
| `app-retail-payment-link` | `origin/main` / `e4f5b5bfed82` | `api-wallet.request.ts`; `AppRetailPaymentLink.vue` | lookup y autenticación |
| `app-retail-payment-process` | `origin/main` / `48733dd81dcd` | `wallet-ms.requests.ts` | inicio, captura y estado |
| `sky-ms-wallet` | `origin/main` / `fd6543212af0` | `routes/wallet*.ts`; `BaseSettleOrderUseCase.ts`; `PublishPaymentProcessUseCase.ts`; `payment-process.ts` | post-settle, payload y `payment_link-is` |
| `payment-management-publisher-ms` | `origin/main` / `1b125c9aae2b` | controller, interactor y `rabbit.emiter.ts` | publicación del evento vigente |
| `business-movements` | `origin/main` / `6d508adeb513` | `movement.subscriber.ts`; `register-movement.interactor.ts` | binding vigente y escritura `PAID` |
| `initial-sale-registry-management` | `origin/main` / `10ebdcdddcf3` | constantes, subscriber y `payment-approved.consumer.ts` | binding vigente y skip corpo sin `registryId` |
| `management-payment-link-publisher-ms` | `origin/main` / `7743d408fff8` | controller, interactor y publisher | publicación genérica del pipeline legado |
| `management-payment-link-subscriber-ms` | `origin/main` / `8935c3cc8d08` | subscriber, interactor y cliente HTTP | consumo legado y bypass RPP |
| `process-payment-link-bl` | `origin/main` / `6b24b8d7ea05` | `reservation.interactor.ts`; `payment-link.service.ts`; `reservation-management-sabre-ms.client.ts` | `created.order.link` activo y método `created.order.contact` sin caller |
| `reservation-order-subscriber` | `origin/main` / `6b20fdf916b7` | `app.module.ts`; `rabbitmq.config.ts`; `rabbitmq.service.ts` | carga de casos y reenvío HTTP |
| `reservation-order` | `origin/main` / `33bb6a854f64` | controller, DTO, `create-order-cc.interactor.ts`, helper y publisher client | creación corporativa y `NotifyOrder.corpo` |
| `reservation-order-creation` | `origin/main` / `39c1d36a9a5f` | controller y `create-order-paymentlink.interactor.ts` | creación desde `created.order.link` |
| `reservation-order-publisher` | `origin/main` / `9c3e2ea8d501` | `Dockerfile`; inventario del repo | wrapper genérico sin contrato interno visible |
| `business-bookings-subscriber` | `origin/main` / `3f361322cfbb` | `register-reservation.interactor.ts`; `business-bookings.client.ts` | consumo corpo y llamada HTTP |
| `configuration-development-k8s` | `origin/master` / `9d12cf10fb7d` | `reservation-order-subscriber-stage.yml` | contratos Stage de contacto y link |
| `configuration-qa-k8s` | `origin/master` / `ca8af3d6c872` | `reservation-order-subscriber.yml`; `process-payment-link-bl.yml` | contratos QA y divergencia `CREATE_ORDER_LINK_testing` |

## Notas manuales

Este mapa está limitado a QA y Stage. No usa configuraciones de otros ambientes como evidencia. No
copia URLs, credenciales ni payloads sensibles. La evidencia es de código y configuración
versionada; no prueba despliegue ni ejecución. La creación y actualización del documento continúan
siendo manuales.
