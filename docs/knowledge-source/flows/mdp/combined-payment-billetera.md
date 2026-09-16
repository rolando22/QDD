---
type: cross-repository-flow
flow_id: combined-payment-billetera
owner_domain: mdp
participating_domains:
  - mdp
  - venta-inicial
repositories:
  - app-retail-payment-process
  - sky-wallet-api
  - sky-ms-wallet
  - sky-ms-crud-wallet
  - travel-bank-account-management-ms
  - payment-management-publisher-ms
  - initial-sale-registry-management
  - configuration-qa-k8s
status: draft
last_verified: 2026-09-16
---

# Flujo end-to-end — Pago combinado con Billetera SKY

El pasajero aplica saldo de **Billetera SKY** (`sky-cash`) a parte del total y cubre el resto con
una pasarela. En código, SkyCash y Travel Bank comparten el use case `wallet`; la UI llama
Billetera SKY al saldo SkyCash. Travel Bank es la rama hermana (`travel-bank` / “Dinero en billetera”).

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `Cursor Grok 4.6`
- **Entrada**: el usuario aplica un monto parcial de Billetera SKY y confirma un medio de pasarela
- **Resultado esperado**: cargo SkyCash (o Travel Bank) persistido, padre con saldo restante, orden de la pasarela y evento `paymentApproved` con el parcial de billetera

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Copy `Billetera SKY` = SkyCash; payload `skycash` / `travelbank`; `PartialPayment` mapea ambos a `"wallet"` → `SkyCashPaymentUseCase`; hijo CRUD; SkyCash HTTP `WALLET_SKYCASH_MS_URL/.../create`; Travel Bank `POST /v2/orders`; resto a factory; rollback. |
| Inferencia | APIM `/wallet` → `sky-wallet-api`. Runtime QA. |
| Faltante | Checkout de `wallet-skycash-ms` (no hay clone local); binding APIM; runtime. |
| Contradicho | Ninguno. No confundir Billetera SKY con el MS `sky-wallet-api`. |

## Vista general

```mermaid
flowchart TD
    A["Checkout Billetera parcial"] -->|"Confirmado"| B["app-retail-payment-process"]
    B -->|"POST /v2/wallet/payment"| C["sky-wallet-api"]
    C -->|"Confirmado"| D["CreateOrderV2UseCase"]
    D -->|"skycash o travelbank"| E["SkyCashPaymentUseCase"]
    E -->|"skycash"| F["WALLET_SKYCASH_MS_URL /create"]
    E -->|"travelbank"| G["travel-bank-account-management-ms"]
    E -->|"hijo"| H["sky-ms-crud-wallet"]
    D -->|"resto"| I["PaymentGatewayFactory"]
```

## Alcance

- **Inicio**: monto parcial `partialSkyCashPayment` (Billetera SKY) o `partialTravelBankPayment`.
- **Fin**: padre con `metadata.reference_wallet_id` y publicación del combinado.
- **Incluye**: consulta de saldo SkyCash/Travel Bank desde el MFE (canal lateral), cargo combinado v2, Travel Bank como rama del mismo use case `wallet`.
- **No incluye**: pago 100% SkyCash/Travel Bank (slug igual al principal), acreditación de giftcard *hacia* la billetera (`redeem-giftcard`), ni el MS SkyCash interno (sin checkout local).

Fachada HTTP pública: `mdp/retail-checkout-payment.md`.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `app-retail-payment-process` | mdp | UI Billetera SKY y payload `skycash`/`travelbank` | `main` / `4ffaca40e6be` |
| `sky-wallet-api` | mdp | proxy del pago v2 | `main` / `eeb260581935` |
| `sky-ms-wallet` | mdp | `SkyCashPaymentUseCase` y gateways SkyCash/Travelbank | `main` / `234d6dbccec5` |
| `sky-ms-crud-wallet` | mdp | pago hijo de billetera | `main` / `953567f429a6` |
| `travel-bank-account-management-ms` | mdp | `POST /v2/orders` Travel Bank | `main` / `99c936f7b285` |
| `payment-management-publisher-ms` | mdp | publica el combinado | `main` / `1b125c9aae2b` |
| `initial-sale-registry-management` | venta-inicial | consume `retail-is` | `main` / `8bb40c1b661e` |
| `configuration-qa-k8s` | plataforma | URLs SkyCash y Travel Bank | `master` / `9d9dba63a272` |

## Lectura por fases

### Fase 1 — El MFE lee el saldo y arma el parcial

- **Entrada**: usuario logueado.
- **Componente**: `app-retail-payment-process` — `getSkyCashAccount` (`VUE_APP_SKY_CASH_API_URL`), `getTravelBankAccount`, store `partialSkyCashPayment` / `partialTravelBankPayment`.
- **Comportamiento**: la sección `skycashLayout` se titula “Billetera SKY”. El checkout (Webpay/Deuna/Travelpay) envía `skycash: partialSkyCashPayment` y `travelbank: partialTravelBankPayment` junto al `payment_method_id` de la pasarela. `sky_cash_identifier` / `user_external_id` viajan en el mismo body.
- **Salida**: `POST /v2/wallet/payment`.
- **Evidencia**: `Confirmado` — `es.json`, `useWebpayRestCheckout.ts`, `useDeunaPayment.ts`. La consulta de saldo **no** pasa por `/v2/wallet`.

### Fase 2 — Wallet trata SkyCash y Travel Bank como `wallet`

- **Entrada**: `request.skycash` o `request.travelbank` con amount/currency/userIdentifier y `payment_method_id` distinto al principal.
- **Componente**: `PartialPayment.getAvailablePartialPayments` y `exec`.
- **Comportamiento**: `sky_wallets = ["skycash", "travelbank"]` reescribe el nombre a `"wallet"` y llama `SkyCashPaymentUseCase`. Debe quedar saldo para el método principal.
- **Salida**: use case de billetera con `partial_payment_method_name` `skycash` o `travelbank`.
- **Evidencia**: `Confirmado` — `PartialPaymentUseCase.ts`.

### Fase 3 — Cargo al saldo y descuento del padre

- **Entrada**: `walletInfo` con monto e identificador.
- **Componente**: `SkyCashPartialPaymentUseCase`.
- **Comportamiento**: crea pago hijo en CRUD. `skycash` → `SkyCash.createOrder` → `POST ${WALLET_SKYCASH_MS_URL}/${SKYCASH_ENDPOINT_VERSION}/create` (`wallet/v2/order/create` en QA). `travelbank` → `Travelbank.createOrder` → `POST ${TRAVELBANK_MANAGEMENT_MS_URL}/v2/orders`. El wrapper guarda `reference_wallet_id` y resta el monto del padre.
- **Salida**: padre con resto; hijo approved o rejected.
- **Evidencia**: `Confirmado` callers + controller Travel Bank v2. Controller SkyCash `Faltante` (repo no clonado). Config QA Confirmada.

### Fase 4 — El resto va a la pasarela

- **Entrada**: padre descontado.
- **Componente**: `PaymentGatewayFactory` + publisher.
- **Comportamiento**: igual que el checkout retail. `PARTIAL_PAYMENT_SLUGS` mapea `skyCash` → `sky-cash` y `travelbank` → `travel-bank` en `paymentDetails`.
- **Salida**: evento combinado.
- **Evidencia**: `Confirmado`.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-process` | `GET` cuenta SkyCash | `VUE_APP_SKY_CASH_API_URL` | muestra saldo Billetera SKY | Confirmado canal lateral |
| `app-retail-payment-process` | `GET` cuenta Travel Bank | URI account | muestra saldo Travel Bank | Confirmado canal lateral |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-wallet-api` | pago combinado | Confirmado body `skycash`/`travelbank` |
| `sky-ms-wallet` | `POST .../wallet/v2/order/create` | `wallet-skycash-ms` (QA host) | debita Billetera SKY | Confirmado caller + `WALLET_SKYCASH_MS_URL`; handler Faltante |
| `sky-ms-wallet` | `POST /v2/orders` | `travel-bank-account-management-ms` | debita Travel Bank | Confirmado `create-payment-travelbank-v2.ts` + `OrderControllerV2` |
| `sky-ms-wallet` | `POST /payment/create` | `sky-ms-crud-wallet` | hijo de billetera | Confirmado |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `retail-is` | `initialSale-payment-queue` | registro con combinado | Confirmado; runtime faltante |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| sección Billetera SKY | `setPartialSkyCashPayment` | store + checkout | incluye `skycash` en el body | Confirmado |
| Travel Bank | `setPartialTravelBankPayment` | carrito `wallet` | descuento “Dinero en billetera” | Confirmado `checkoutCartMessages.ts` |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-crud-wallet` | pago hijo sky-cash/travel-bank | create/update | created → approved/rejected | Confirmado |
| `sky-ms-crud-wallet` | pago padre | update | `reference_wallet_id`; `amount` baja | Confirmado `SkyCashPaymentUseCase` |

## Happy path

1. El MFE consulta el saldo de Billetera SKY (host SkyCash) y el usuario aplica un parcial.
2. El checkout envía `skycash` más el `payment_method_id` de la pasarela.
3. `PartialPayment` ejecuta el use case `wallet` con `partial_payment_method_name=skycash`.
4. Se persiste el hijo y se llama `wallet/v2/order/create`.
5. El padre queda con el resto; la factory cobra la pasarela.
6. Se publica `paymentApproved` con línea `sky-cash`.

## Flujos alternativos y errores

### Travel Bank en lugar de Billetera SKY

- **Se origina en**: `partialTravelBankPayment` / `request.travelbank`.
- **Propagación**: el mismo `SkyCashPaymentUseCase` con gateway `Travelbank` y `POST /v2/orders`.
- **Resultado observable**: descuento “Dinero en billetera” (Travel Bank), no el saldo SkyCash.
- **Evidencia**: `Confirmado`.

### Parcial cubre el total

- **Se origina en**: `CreateOrderV2UseCase`.
- **Propagación**: error de saldo para el método principal. El 100% usa slug `sky-cash` / `travel-bank`.
- **Resultado observable**: no hay combinado.
- **Evidencia**: `Confirmado`.

### Falla el cargo de billetera

- **Se origina en**: gateway SkyCash o Travel Bank.
- **Propagación**: hijo rejected; no se llama a la factory.
- **Resultado observable**: checkout en error.
- **Evidencia**: `Confirmado`.

### Falla la pasarela después del débito

- **Se origina en**: factory del slug principal.
- **Propagación**: `RollbackUsedSkyCashUseCase` si hay `reference_wallet_id`.
- **Resultado observable**: intento de devolver el saldo.
- **Evidencia**: `Confirmado` `RollbackPartialPaymentsUseCase`.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| saldo Billetera SKY baja | `wallet-skycash-ms` | `POST .../create` | Confirmado caller; MS Faltante |
| saldo Travel Bank baja | `travel-bank-account-management-ms` | `POST /v2/orders` | Confirmado |
| pasarela cobra el resto | factory | orden del slug principal | Confirmado |
| UI muestra “Billetera SKY” | MFE | `skycashLayout.title` | Confirmado |

## Gaps y preguntas abiertas

- [ ] Clonar o inspeccionar `wallet-skycash-ms` para el handler de `wallet/v2/order/create`.
- [ ] Runtime QA de un combinado SkyCash + pasarela.
- [ ] Binding APIM `/wallet`.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `app-retail-payment-process` | `main` / `4ffaca40e6be` | `src/lang/es.json`, `useWebpayRestCheckout.ts`, `const.ts` | Billetera SKY = SkyCash; body combinado |
| `sky-ms-wallet` | `main` / `234d6dbccec5` | `PartialPaymentUseCase.ts`, `SkyCashPaymentUseCase.ts`, `sky-cash/requests/create.ts`, `travelbank/requests/create-payment-travelbank-v2.ts` | wallet unificado y HTTP |
| `travel-bank-account-management-ms` | `main` / `99c936f7b285` | `order-v2.controller.ts` | `POST /v2/orders` |
| `configuration-qa-k8s` | `master` / `9d9dba63a272` | `WALLET_SKYCASH_MS_URL`, `SKYCASH_ENDPOINT_VERSION`, `TRAVELBANK_MANAGEMENT_MS_URL` | destinos QA |

## Notas manuales

- **Billetera SKY ≠ sky-wallet-api.** La primera es el saldo SkyCash del pasajero; la segunda es la fachada HTTP de pagos.
- Giftcard/travel voucher pueden *acreditarse* a la billetera (`redeem-giftcard`) y después usarse como este flujo. Ese canje no es el pago combinado con voucher; ver `combined-payment-voucher.md`.
- El getter `getTotalPartialAmountToDiscount` del MFE suma giftcard, voucher, loyalty y Travel Bank; **no** suma `partialSkyCashPayment`. El body igual envía `skycash`. Tratar esa asimetría de UI como gap de front, no como ausencia de contrato backend.
