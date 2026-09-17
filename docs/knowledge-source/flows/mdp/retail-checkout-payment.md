---
type: cross-repository-flow
flow_id: retail-checkout-payment
owner_domain: mdp
participating_domains:
  - mdp
  - venta-inicial
repositories:
  - initial-sale
  - app-retail-payment-process
  - sky-wallet-api
  - sky-ms-wallet
  - sky-ms-crud-wallet
  - payment-management-publisher-ms
  - wallet-deuna-il
  - wallet-niubiz-ms
  - wallet-webpay-ms
  - wallet-mercadopago-ms
  - wallet-safetypay-ms
  - wallet-banco-chile-ms
  - wallet-giftcard-ms
  - wallet-kount-ms
  - wallet-loyalty-payment-management-ms
  - travel-bank-account-management-ms
  - initial-sale-registry-management
  - configuration-qa-k8s
status: draft
last_verified: 2026-09-16
---

# Flujo end-to-end — Checkout retail de Wallet

El pasajero llega a `/checkout` en Initial Sale, elige un medio de pago y Wallet crea,
orquesta y publica el pago aprobado. El MFE no llama a los microservicios de pasarela:
habla con la superficie pública `/wallet` y `sky-ms-wallet` despacha por slug.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `Cursor Grok 4.6`
- **Entrada**: montaje de `@skyairline/app-retail-payment-process` en la ruta `checkout` de `initial-sale`
- **Resultado esperado**: pago persistido, evento `paymentApproved` en `wallet-order-settled / retail-is` y consumo por `initial-sale-registry-management`

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Montaje del MFE; llamadas `/v2/wallet/*` desde el front; proxy de `sky-wallet-api` hacia `sky-ms-wallet`; factory de gateways; persistencia en `sky-ms-crud-wallet`; publicación HTTP al publisher; consumo RPP de `retail-is`; adapters Deuna/Niubiz/Webpay/Mercado Pago/SafetyPay/Banco Chile/Giftcard/Kount/Loyalty/Travel Bank en código y config QA. |
| Inferencia | El segmento APIM `/wallet` resuelve a `sky-wallet-api` en QA (el MFE y `sky-ms-wallet` exponen las mismas rutas; no hay binding APIM versionado en este workspace). El runtime de QA carga exactamente `configuration-qa-k8s`. |
| Faltante | Binding APIM del segmento `/wallet`; identidad desplegada; correlación runtime del evento; commit de booking posterior al pago. |
| Contradicho | El mapsite histórico afirmaba que el MFE habla directo con `wallet-niubiz-ms`, `wallet-deuna-il`, `wallet-paypal-ms` y `wallet-giftcard-ms`. Esas rutas viven en `sky-wallet-api` y se delegan a `sky-ms-wallet`. |

## Vista general

```mermaid
flowchart TD
    A["/checkout initial-sale"] -->|"Confirmado"| B["app-retail-payment-process"]
    B -->|"POST /v2/wallet/*"| C["APIM /wallet"]
    C -.->|"Inferencia APIM"| D["sky-wallet-api"]
    D -->|"Confirmado WALLET_MS_URL"| E["sky-ms-wallet"]
    E -->|"Confirmado"| F["PaymentGatewayFactory"]
    F -->|"Confirmado por slug"| G["adapter wallet-*-ms"]
    E -->|"Confirmado MS_CRUD_URL"| H["sky-ms-crud-wallet"]
    E -->|"Confirmado"| I["payment-management-publisher-ms"]
    I -->|"wallet-order-settled\nretail-is"| J["initial-sale-registry-management"]
```

## Alcance

- **Inicio**: ruta `checkout` del root-config `initial-sale`.
- **Fin**: consumidor de `wallet-order-settled / retail-is` en `initial-sale-registry-management`.
- **Incluye**: superficie v2 de Wallet, orquestación por slug, persistencia, publicación del pago aprobado y canales laterales SkyCash/Travel Bank desde el MFE.
- **No incluye**: Payment Link corporativo (`mdp/payment-link-corpo.md`), combinados loyalty/billetera/voucher (`mdp/combined-payment-loyalty.md`, `mdp/combined-payment-billetera.md`, `mdp/combined-payment-voucher.md`), BNPL/corporate booking, Mercado Público, refunds, implementación interna de cada pasarela, commit Sabre en `booking-management`, ni despliegue productivo.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `initial-sale` | venta-inicial | monta el MFE en `/checkout` | `main` / `21076d49e572` |
| `app-retail-payment-process` | mdp | UI de medios, pago, captura y tokenización | `main` / `4ffaca40e6be` |
| `sky-wallet-api` | mdp | fachada pública `/wallet` y `/v2/wallet` | `main` / `eeb260581935` |
| `sky-ms-wallet` | mdp | orquesta orden, captura, factory y evento | `main` / `234d6dbccec5` |
| `sky-ms-crud-wallet` | mdp | persiste pagos y métodos | `main` / `953567f429a6` |
| `payment-management-publisher-ms` | mdp | publica el envelope Rabbit del pago | `main` / `1b125c9aae2b` |
| `wallet-deuna-il` | mdp | adapter Deuna v2 (`WALLET_DEUNA_MS_URL_V2`) | `main` / `7a81c8ae01e8` |
| `wallet-niubiz-ms` | mdp | token y settle Niubiz | `main` / `49a754e35e05` |
| `wallet-webpay-ms` | mdp | create/settle Webpay | `main` / `d005b3279dca` |
| `wallet-mercadopago-ms` | mdp | órdenes Mercado Pago | `main` / `8446788d6b26` |
| `wallet-safetypay-ms` | mdp | SafetyPay / Pix | `main` / `3ec92392a6bd` |
| `wallet-banco-chile-ms` | mdp | adapter del slug `travelpay` | `main` / `570f4ac7b25e` |
| `wallet-giftcard-ms` | mdp | gift card / travel voucher | `main` / `3235834522b5` |
| `wallet-kount-ms` | mdp | fraude/riesgo Kount | `main` / `3fd72f4ea1ff` |
| `wallet-loyalty-payment-management-ms` | mdp | órdenes de puntos | `main` / `6057c9bdcff0` |
| `travel-bank-account-management-ms` | mdp | saldo y movimientos Travel Bank | `main` / `99c936f7b285` |
| `initial-sale-registry-management` | venta-inicial | consume `retail-is` y avanza el registro | `main` / `8bb40c1b661e` |
| `configuration-qa-k8s` | plataforma | destinos QA de Wallet y adapters | `master` / `9d9dba63a272` |

## Lectura por fases

### Fase 1 — El shell monta el checkout

- **Entrada**: navegación a `/:language/:homeMarket/checkout`.
- **Componente**: `initial-sale` — `src/web-apps-layout.html` ruta `checkout`.
- **Comportamiento**: monta `@skyairline/app-retail-payment-process` junto al carrito.
- **Salida**: MFE de pago activo.
- **Evidencia**: `Confirmado` — layout y package name coinciden.

### Fase 2 — El MFE pide medios y paga contra `/wallet`

- **Entrada**: `payment_id`, `registry_id`, channel, homemarket y token del store compartido.
- **Componente**: `app-retail-payment-process` — `src/utils/const.ts`, `src/api/wallet-ms.requests.ts`.
- **Comportamiento**: `WALLET_MS_CONFIG` y `WALLET_API` usan `VUE_APP_API_GATEWAY_ADDRESS`. `getPayment` hace `POST /v2/wallet/payment-methods`; `walletPayment` hace `POST /v2/wallet/payment`. Token Deuna/Niubiz y giftcard también van a esa misma base URL, no al host del adapter.
- **Salida**: lista de medios o respuesta de creación de pago.
- **Evidencia**: `Confirmado` en el MFE. Destino APIM `Faltante`.

### Fase 3 — La fachada pública delega a `sky-ms-wallet`

- **Entrada**: request v2 con `X-API-Key`, `Authorization` y `businesstoken`.
- **Componente**: `sky-wallet-api` — `routes/wallet/wallet-v2.ts`; `controllers/wallet-library-controller.ts` (`getPaymentMethodsV2`, `doOrderV2`).
- **Comportamiento**: reenvía a `${WALLET_MS_URL}/v2/wallet/payment-methods` y `${WALLET_MS_URL}/v2/wallet/payment`. QA declara `WALLET_MS_URL` hacia `sky-ms-wallet-auto-deploy`.
- **Salida**: la misma semántica HTTP que implementa `sky-ms-wallet`.
- **Evidencia**: `Confirmado` — route, proxy y config QA. El salto APIM → API sigue `Inferencia`.

### Fase 4 — Wallet orquesta por slug y persiste

- **Entrada**: body v2 de pago o de medios.
- **Componente**: `sky-ms-wallet` — `routes/wallet-v2.ts`, `controllers/checkout-v2-controller.ts` (`getPaymentMethods`, `doOrderv2`), `CreateOrderUseCase.ts`, `PaymentGatewayFactory.ts`.
- **Comportamiento**: resuelve el medio, llama `PaymentGatewayFactory.getGateway(payment_method)` y persiste con `MS_CRUD_URL` (`POST /payment/create`, `PUT /payment/update`).
- **Salida**: pago creado/actualizado y respuesta de gateway (token, redirect o captura).
- **Evidencia**: `Confirmado` — factory, use case y router CRUD `routes/payment/index.ts`.

### Fase 5 — El adapter del slug habla con el proveedor

- **Entrada**: slug normalizado (`deuna*`, `niubiz`, `webpay`, `mercado-pago`, `safetypay`, `travelpay`, `sky-gift-card`, etc.).
- **Componente**: clases in-process bajo `sky-ms-wallet/application/services/gateways/*` que HTTP a los `wallet-*-ms`.
- **Comportamiento**: Deuna usa `WALLET_DEUNA_MS_URL_V2` (`POST /order`, `POST /order/purchase`). Niubiz usa `WALLET_NIUBIZ_MS_URL` (`POST /niubiz/token`). Webpay usa `WALLET_WEBPAY_MS_URL` (`POST /webpay/create/order`). Travelpay usa `WALLET_BANCO_CHILE_MS_URL`. `WALLET_DEUNA_MS_URL` (sin V2) apunta a `checkout-service` legado y no es el camino v2 actual.
- **Salida**: `gateway_id`, token, URL de captura o rechazo.
- **Evidencia**: `Confirmado` caller + controller + config QA para Deuna/Niubiz/Webpay. Los demás adapters de la factory están confirmados como caller; no todos se reabrieron extremo a extremo en esta pasada.

### Fase 6 — Wallet publica el pago aprobado

- **Entrada**: pago liquidado o aceptado, channel `web`/`app`, stage `is`.
- **Componente**: `sky-ms-wallet` — `PublishPaymentProcessUseCase.getRoutingKeyName`; `publishOrderSettled`.
- **Comportamiento**: para web/app arma `retail-is` y hace `POST ${MANAGEMENT_PUBLISHER_MS_URL}/publish/payment-process` con `exchange=wallet-order-settled`. El publisher emite el envelope `paymentApproved`.
- **Salida**: mensaje Rabbit con `registryId`, `pnr` y `paymentDetails`.
- **Evidencia**: `Confirmado` — use case, request, controller del publisher y `EXCHANGE_ORDER_SETTLED` en `wallet-ms-qa.yml`.

### Fase 7 — Venta inicial consume el evento

- **Entrada**: `wallet-order-settled` / routing keys de `RABBITMQ_ROUTING_KEYS.INITIAL_SALE_PAYMENT`, incluida `retail-is`.
- **Componente**: `initial-sale-registry-management` — `payment-approved.consumer.ts`, `rabbitmq.constants.ts`.
- **Comportamiento**: valida el payload y ejecuta `PaymentApprovedInteractor`. El skip de Payment Link corporativo sin `registryId` no aplica a este camino retail.
- **Salida**: registro avanzado hacia booking; commit Sabre queda fuera de este documento.
- **Evidencia**: `Confirmado` en código. Runtime `Faltante`.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-process` | `POST /v2/wallet/payment-methods` | APIM `VUE_APP_API_GATEWAY_ADDRESS` | pide medios | Confirmado caller; destino APIM Inferencia |
| `sky-wallet-api` | `POST /v2/wallet/payment-methods` | `sky-ms-wallet` | resuelve medios | Confirmado `getPaymentMethodsV2` + `WALLET_MS_URL` |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | APIM `/wallet` | inicia el pago | Confirmado `walletPayment` |
| `sky-wallet-api` | `POST /v2/wallet/payment` | `sky-ms-wallet` | `doOrderv2` | Confirmado proxy + route v2 |
| `app-retail-payment-process` | `POST /v2/wallet/deuna/token` | APIM `/wallet` | pide orden Deuna | Confirmado `getDeunaPaymentOrder` |
| `sky-wallet-api` | `POST /v2/wallet/deuna/token` | `sky-ms-wallet` | token Deuna | Confirmado `createTokenDeuna` |
| `sky-ms-wallet` | `POST /order?paymentId=` | `wallet-deuna-il` | crea orden Deuna | Confirmado `create-payment.ts` + `OrderController` |
| `app-retail-payment-process` | `POST /v2/wallet/niubiz/token` | APIM `/wallet` | tokeniza Niubiz | Confirmado `createTokenNiubiz` |
| `sky-ms-wallet` | `POST /niubiz/token` | `wallet-niubiz-ms` | token Niubiz | Confirmado caller + `@Post("/token")` |
| `sky-ms-wallet` | `POST /webpay/create/order` | `wallet-webpay-ms` | crea orden Webpay | Confirmado caller + `@Post('create/order')` |
| `sky-ms-wallet` | `POST /payment/create` | `sky-ms-crud-wallet` | persiste el pago | Confirmado `create-payment.ts` + `router.post("/create")` |
| `sky-ms-wallet` | `POST /publish/payment-process` | `payment-management-publisher-ms` | publica el evento | Confirmado request + `@Post('/publish/payment-process')` |
| `app-retail-payment-process` | `GET /sky-cash/account` | `VUE_APP_SKY_CASH_API_URL` | saldo SkyCash | Confirmado canal lateral, no pasa por `/v2/wallet` |
| `app-retail-payment-process` | `GET` Travel Bank account | `VUE_APP_API_SKYAIRLINE_BASE_URI` + `VUE_APP_TRAVEL_BANK_ACCOUNT_URI` | saldo Travel Bank | Confirmado canal lateral |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `retail-is` | `initialSale-payment-queue` / `initial-sale-registry-management` | procesa pago aprobado del registro | Confirmado publisher, constants y consumer; runtime faltante |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `initial-sale` | ruta `checkout` | `app-retail-payment-process` | monta el checkout | Confirmado layout |
| `app-retail-payment-process` | `paymentProcessAmounts` / `changeAmounts` | carrito | sincroniza montos | Confirmado en ARCHITECTURE del MFE; no re-trazado aquí |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-crud-wallet` | pagos vía `/payment/create` y `/payment/update` | `sky-ms-wallet` escribe | creado → capturado/aprobado/rechazado según gateway | Confirmado clients + router; estados distintos no se colapsan |
| `initial-sale-registry-management` | registro de venta | consume `paymentApproved` | pago aprobado avanza el registro | Confirmado consumer; persistencia concreta Faltante en esta pasada |

## Happy path

1. `initial-sale` monta el MFE en `/checkout`.
2. El MFE pide `POST /v2/wallet/payment-methods` contra `VUE_APP_API_GATEWAY_ADDRESS`.
3. `sky-wallet-api` reenvía a `sky-ms-wallet`, que arma los medios desde CRUD.
4. El usuario elige un slug; si aplica, tokeniza Deuna/Niubiz por las mismas rutas `/v2/wallet/*`.
5. `POST /v2/wallet/payment` llega a `CreateOrderUseCase` y `PaymentGatewayFactory`.
6. El adapter HTTP del slug responde; Wallet persiste en `sky-ms-crud-wallet`.
7. `PublishPaymentProcessUseCase` publica `paymentApproved` en `wallet-order-settled / retail-is`.
8. `initial-sale-registry-management` consume el evento y continúa el registro.

## Flujos alternativos y errores

### Gateway no definido para el slug

- **Se origina en**: `sky-ms-wallet` — `PaymentGatewayFactory.getGateway`.
- **Propagación**: `Error("Gateway not defined")` hacia la respuesta de creación.
- **Resultado observable**: el checkout no obtiene orden/captura.
- **Evidencia**: `Confirmado` — `default` del switch.

### Canal laterales SkyCash / Travel Bank

- **Se origina en**: `app-retail-payment-process` — `getSkyCashAccount`, `getTravelBankAccount`.
- **Propagación**: HTTP fuera de `/v2/wallet`; el cargo posterior sí vuelve a Wallet (`sky-cash`, `travel-bank` en la factory).
- **Resultado observable**: saldo visible antes de combinar tenders.
- **Evidencia**: `Confirmado` callers; settle posterior Confirmado como slug de factory.

### Pago asíncrono o captura diferida

- **Se origina en**: `PublishPaymentProcessUseCase.getRoutingKeyName` cuando hay `type` async/BNPL.
- **Propagación**: routing keys `*-deferred-is` o `*-deferred-capture-is` en lugar de `retail-is`.
- **Resultado observable**: el registro no usa el happy path síncrono.
- **Evidencia**: `Confirmado` en el mapa de routing keys; rama no ejecutada en esta verificación.

### APIM no demuestra el hop a `sky-wallet-api`

- **Se origina en**: configuración de Azure APIM, ausente de los repos locales.
- **Propagación**: el MFE y `sky-ms-wallet` exponen paths idénticos; un bypass de la fachada no se puede descartar solo con código.
- **Resultado observable**: el contrato público sigue siendo `/v2/wallet/*`.
- **Evidencia**: `Faltante` binding APIM; `Inferencia` de fachada por `sky-wallet-api` + `WALLET_MS_URL`.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| medios de pago renderizados | `app-retail-payment-process` + `sky-ms-wallet` | respuesta de `POST /v2/wallet/payment-methods` | Confirmado en código |
| orden de pago creada | `sky-ms-wallet` + adapter | `gateway_id` / redirect / token | Confirmado en código |
| pago persistido | `sky-ms-crud-wallet` | `POST /payment/create` | Confirmado en código |
| evento `paymentApproved` | `payment-management-publisher-ms` | exchange `wallet-order-settled`, key `retail-is` | Confirmado en código |
| registro de venta avanza | `initial-sale-registry-management` | consumer `PaymentApprovedInteractor` | Confirmado en código; runtime faltante |

## Gaps y preguntas abiertas

- [ ] Confirmar el binding APIM QA/Stage del segmento `/wallet` hacia `sky-wallet-api` (no hacia `sky-ms-wallet`).
- [ ] Trazar el hop post-pago `booking-payment.commit` hacia `booking-management` como flujo aparte de venta inicial.
- [ ] Reabrir extremo a extremo PayPal, Cielo, Rede, Machpay, ETPay, FPay, Worldpay, Cleo y Mercado Público cuando el ticket lo pida.
- [ ] Verificar runtime QA: identidad desplegada y un `registryId` correlacionado en logs.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `initial-sale` | `main` / `21076d49e572` | `src/web-apps-layout.html` ruta `checkout` | montaje del MFE |
| `app-retail-payment-process` | `main` / `4ffaca40e6be` | `src/utils/const.ts`, `src/api/wallet-ms.requests.ts` | todas las rutas v2 salen de `VUE_APP_API_GATEWAY_ADDRESS` |
| `sky-wallet-api` | `main` / `eeb260581935` | `routes/wallet/wallet-v2.ts`, `doOrderV2` | fachada y proxy a `WALLET_MS_URL` |
| `sky-ms-wallet` | `main` / `234d6dbccec5` | `PaymentGatewayFactory.ts`, `CreateOrderUseCase.ts`, `PublishPaymentProcessUseCase.ts` | orquestación, slugs y publicación |
| `sky-ms-crud-wallet` | `main` / `953567f429a6` | `routes/index.ts`, `routes/payment/index.ts` | `POST /payment/create` |
| `payment-management-publisher-ms` | `main` / `1b125c9aae2b` | `payment-process.controller.ts` | `POST /publish/payment-process` |
| `wallet-deuna-il` | `main` / `7a81c8ae01e8` | `order.controller.ts` | `/order` y `/order/purchase` |
| `wallet-niubiz-ms` | `main` / `49a754e35e05` | `wallet-niubiz.controller.ts` | `POST /niubiz/token` |
| `wallet-webpay-ms` | `main` / `d005b3279dca` | `wallet-webpay.controller.ts` | `POST /webpay/create/order` |
| `initial-sale-registry-management` | `main` / `8bb40c1b661e` | `rabbitmq.constants.ts`, `payment-approved.consumer.ts` | consume `retail-is` |
| `configuration-qa-k8s` | `master` / `9d9dba63a272` | `wallet-api-ms.yml`, `wallet-ms-qa.yml` | `WALLET_MS_URL`, adapters y `EXCHANGE_ORDER_SETTLED` |

## Notas manuales

Topología que QDD debe conservar:

```text
MFE (app-retail-payment-process)
  -> APIM segmento /wallet
  -> sky-wallet-api
  -> sky-ms-wallet
       -> PaymentGatewayFactory (clase in-process por slug)
       -> wallet-*-ms / wallet-deuna-il
       -> sky-ms-crud-wallet
       -> payment-management-publisher-ms
            -> RabbitMQ wallet-order-settled
```

- El MFE no selecciona el microservicio del medio. Solo elige el slug; la factory decide el adapter.
- `WALLET_MS_CONFIG` y `WALLET_API` son el mismo host (`VUE_APP_API_GATEWAY_ADDRESS`); el nombre `WALLET_MS_CONFIG` no implica un bypass a `sky-ms-wallet`.
- Excepciones de consulta de saldo: SkyCash (`VUE_APP_SKY_CASH_API_URL`) y Travel Bank (URI de account). El cargo de esos tenders vuelve a Wallet.
- Slug `travelpay` → `WALLET_BANCO_CHILE_MS_URL`. No existe case `banco-chile` en la factory.
- Deuna vigente: `WALLET_DEUNA_MS_URL_V2` → `wallet-deuna-il`. `WALLET_DEUNA_MS_URL` sigue apuntando a `checkout-service` legado.
- Este documento cubre el checkout retail síncrono. Payment Link corporativo permanece en `mdp/payment-link-corpo.md`.
