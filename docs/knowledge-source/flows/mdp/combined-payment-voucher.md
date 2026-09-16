---
type: cross-repository-flow
flow_id: combined-payment-voucher
owner_domain: mdp
participating_domains:
  - mdp
  - venta-inicial
repositories:
  - app-retail-payment-process
  - sky-wallet-api
  - sky-ms-wallet
  - sky-ms-crud-wallet
  - wallet-giftcard-ms
  - payment-management-publisher-ms
  - initial-sale-registry-management
  - configuration-qa-k8s
status: draft
last_verified: 2026-09-16
---

# Flujo end-to-end — Pago combinado con voucher (giftcard / travel voucher)

El pasajero valida uno o más códigos de giftcard o travel voucher, aplica el saldo al total y
cubre el resto con una pasarela. Wallet consume cada código como pago hijo *antes* de los
parciales de billetera/loyalty y recién entonces despacha el gateway principal.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `Cursor Grok 4.6`
- **Entrada**: check de código/PIN en checkout y confirmación de un medio de pasarela con resto
- **Resultado esperado**: códigos consumidos, padre con monto reducido, orden de pasarela y `paymentApproved` con `giftCards` y/o `travelVouchers` en `paymentDetails`

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Check MFE → `sky-wallet-api` → `wallet-giftcard-ms` (excepción: no pasa por `sky-ms-wallet`); consume v2 en `GiftcardPayment.consumeGiftcards` / `consumeTravelVouchers`; `POST /giftcard/create-order`; CRUD hijo; tope de inputs; resto a factory; rollback. |
| Inferencia | APIM `/wallet` → `sky-wallet-api`. Runtime QA. |
| Faltante | Runtime; binding APIM; detalle nominativo del travel voucher más allá de `isNominative`. |
| Contradicho | El mapsite histórico decía que el MFE hablaba con `wallet-giftcard-ms` para el pago. El **check** sí llega al MS desde `sky-wallet-api`; el **consume** del combinado lo hace `sky-ms-wallet`. |

## Vista general

```mermaid
flowchart TD
    A["Checkout ingresa código"] -->|"Confirmado"| B["app-retail-payment-process"]
    B -->|"POST /v2/wallet/check/voucher-giftcard"| C["sky-wallet-api"]
    C -->|"check directo"| D["wallet-giftcard-ms"]
    B -->|"POST /v2/wallet/payment"| E["sky-ms-wallet CreateOrderV2"]
    E -->|"consumeGiftcards/Vouchers"| F["PaymentConsumePartialUseCase"]
    F -->|"POST /giftcard/create-order"| D
    F -->|"hijo"| G["sky-ms-crud-wallet"]
    E -->|"resto"| H["PaymentGatewayFactory"]
```

## Alcance

- **Inicio**: `giftcardAndTravelVoucherCheck` y luego checkout con `giftcard` / `vouchers` y un slug de pasarela.
- **Fin**: padre con `reference_giftcards_ids` y/o `reference_travel_vouchers_ids` y evento combinado.
- **Incluye**: giftcard y travel voucher como el mismo consume (`isTravelVoucher`), máximos de inputs, pago total voucher (rama que cambia el `payment_method_id`).
- **No incluye**: `redeem-giftcard` que acredita el código a Billetera SKY (eso termina en `combined-payment-billetera.md`), ni emisión/backoffice de giftcards.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `app-retail-payment-process` | mdp | check de código y payload `giftcard`/`vouchers` | `main` / `4ffaca40e6be` |
| `sky-wallet-api` | mdp | check directo a giftcard-ms; proxy del pago | `main` / `eeb260581935` |
| `sky-ms-wallet` | mdp | consume parcial y factory del resto | `main` / `234d6dbccec5` |
| `sky-ms-crud-wallet` | mdp | pagos hijo giftcard/voucher | `main` / `953567f429a6` |
| `wallet-giftcard-ms` | mdp | check y `create-order` (consume) | `main` / `3235834522b5` |
| `payment-management-publisher-ms` | mdp | publica el combinado | `main` / `1b125c9aae2b` |
| `initial-sale-registry-management` | venta-inicial | consume `retail-is` | `main` / `8bb40c1b661e` |
| `configuration-qa-k8s` | plataforma | `WALLET_GIFTCARD_MS_URL`, `GIFTCARD_PAYMENT_METHOD_ID` | `master` / `9d9dba63a272` |

## Lectura por fases

### Fase 1 — El MFE valida el código

- **Entrada**: code + pin.
- **Componente**: `app-retail-payment-process` — `giftcardAndTravelVoucherCheck` → `POST /v2/wallet/check/voucher-giftcard`.
- **Comportamiento**: `sky-wallet-api.checkTravelVoucherAndGiftcard` prueba primero `/giftcard/check/travel-voucher` y si no es voucher llama `/giftcard/check` en `WALLET_GIFTCARD_MS_URL`. El store guarda `giftcardPaymentInfo` (totales, `vouchersData`, `giftcardData`).
- **Salida**: descuento visible; el usuario elige pasarela para el resto (o full voucher).
- **Evidencia**: `Confirmado` ambos extremos. Esta es la excepción al router `sky-ms-wallet`.

### Fase 2 — El checkout envía la lista al pago v2

- **Entrada**: `giftcardData` / `vouchersData` y `payment_method_id` de la pasarela.
- **Componente**: checkout (Webpay, Deuna, `goPaymentWithGiftcardOrTravel`).
- **Comportamiento**: el body lleva `giftcard` y `vouchers`. `CreateOrderV2UseCase` llama `giftcard.setGiftcardsAndTravelVouchers` y valida máximos (`GetPartialPaysMaxInputsUseCase`).
- **Salida**: listas listas para consume.
- **Evidencia**: `Confirmado`.

### Fase 3 — Wallet consume cada código como hijo

- **Entrada**: listas con `amount` menor que el padre.
- **Componente**: `GiftcardPayment.consumeGiftcards` / `consumeTravelVouchers` → `PaymentConsumePartialUseCase` → `PaymentWithGiftCardUseCase` → `GiftCard` gateway.
- **Comportamiento**: por cada código crea pago hijo en CRUD y `POST ${WALLET_GIFTCARD_MS_URL}/giftcard/create-order` (`ConsumeGiftCardInteractor`). Travel voucher usa `GIFTCARD_PAYMENT_METHOD_ID` y `isTravelVoucher: true`. Resta el monto del padre y acumula `reference_giftcards_ids` / `reference_travel_vouchers_ids`.
- **Salida**: padre con resto.
- **Evidencia**: `Confirmado` — `giftcard.controller.ts` `@Post('create-order')` y `funds.ts`.

### Fase 4 — Orden de consume vs otros parciales

- **Entrada**: padre ya descontado por voucher.
- **Componente**: `CreateOrderV2UseCase` después de consume.
- **Comportamiento**: giftcard/voucher se consumen **antes** de `availables_partial_payments` (skycash, loyalty, travelbank). Luego la factory cobra el resto.
- **Salida**: evento con `giftCards` / `travelVouchers` en `filterNullOrEmptyPayments`.
- **Evidencia**: `Confirmado` orden de bloques en `CreateOrderUseCase.ts`.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-process` | `POST /v2/wallet/check/voucher-giftcard` | `sky-wallet-api` | clasifica voucher vs giftcard | Confirmado |
| `sky-wallet-api` | `POST /giftcard/check/travel-voucher` luego `/giftcard/check` | `wallet-giftcard-ms` | saldo/validez del código | Confirmado `checkTravelVoucherAndGiftcard` |
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-wallet-api` → `sky-ms-wallet` | consume + pasarela | Confirmado |
| `sky-ms-wallet` | `POST /giftcard/create-order` | `wallet-giftcard-ms` | consume el código | Confirmado ambos lados |
| `sky-ms-wallet` | `POST /payment/create` | `sky-ms-crud-wallet` | hijo giftcard/voucher | Confirmado |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `retail-is` | `initialSale-payment-queue` | registro con combinado | Confirmado; runtime faltante |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| sección giftcard/voucher | `giftcardPaymentInfo` | carrito | descuentos giftcard y travel-voucher | Confirmado getter |
| `goPaymentWithGiftcardOrTravel` | checkout | Wallet | full o combinado voucher | Confirmado; fuerza `skycash: null`, `loyalty: null` |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `wallet-giftcard-ms` | giftcard/voucher | consume | código usable → consumido | Confirmado interactor |
| `sky-ms-crud-wallet` | pago hijo | create | referencia al padre | Confirmado |
| `sky-ms-crud-wallet` | pago padre | update | ids de referencia; `amount` baja | Confirmado |

## Happy path

1. El MFE valida el código vía Wallet API → `wallet-giftcard-ms`.
2. El usuario elige pasarela para el resto.
3. `CreateOrderV2UseCase` consume giftcards y después travel vouchers.
4. Cada consume crea hijo CRUD y `POST /giftcard/create-order`.
5. El padre queda con el resto; la factory cobra la pasarela.
6. Se publica `paymentApproved` con `giftCards` y/o `travelVouchers`.

## Flujos alternativos y errores

### Pago 100% giftcard o travel voucher

- **Se origina en**: `validateTotalPay` / `amount === 0` / `payment_method_id` de giftcard.
- **Propagación**: puede reescribir `req_payment_method_Id` a `GIFTCARD_PAYMENT_METHOD_ID` (travel voucher total). Un código pasa a ser el método principal, el resto de la lista se consume como parcial.
- **Resultado observable**: no hay pasarela de tarjeta.
- **Evidencia**: `Confirmado` `GiftcardPayment.validateTotalPay*`.

### Máximo de códigos

- **Se origina en**: `validateMaxInputsAllowed`.
- **Propagación**: error *Se ingreso mas giftcards/vouchers de lo permitido*.
- **Resultado observable**: el pago no arranca.
- **Evidencia**: `Confirmado`.

### Código inválido en el check

- **Se origina en**: `wallet-giftcard-ms` durante `/giftcard/check*`.
- **Propagación**: el MFE no carga el descuento.
- **Resultado observable**: no hay combinado.
- **Evidencia**: `Confirmado` en el proxy de check.

### Falla consume o falla la pasarela después

- **Se origina en**: `PaymentConsumePartialUseCase` o factory.
- **Propagación**: aborta el combinado; `RollbackUsedGiftcardsUseCase` si ya hay `reference_giftcards_ids`.
- **Resultado observable**: intento de rollback del código.
- **Evidencia**: `Confirmado`.

### Acreditar a Billetera SKY en vez de consumir

- **Se origina en**: copy de `giftcardAndTravelVoucherLayout` y `POST /v2/wallet/redeem-giftcard`.
- **Propagación**: el monto entra a SkyCash; el checkout posterior es `combined-payment-billetera.md`.
- **Resultado observable**: no hay hijo giftcard en este pago.
- **Evidencia**: `Confirmado` copy + ruta redeem en Wallet API; no re-trazado el redeem aquí.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| código válido en UI | `wallet-giftcard-ms` via API | check | Confirmado |
| código consumido | `wallet-giftcard-ms` `create-order` | consume | Confirmado |
| resto en pasarela | factory | orden del slug principal | Confirmado |
| evento con giftcard/voucher | publisher | `giftCards` / `travelVouchers` | Confirmado |

## Gaps y preguntas abiertas

- [ ] Runtime QA de combinado giftcard + pasarela y travel voucher + pasarela.
- [ ] Confirmar si redeem-a-billetera sigue siendo el camino de producto en algún homemarket (el copy lo sugiere; el combinado v2 consume directo).
- [ ] Binding APIM `/wallet`.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `app-retail-payment-process` | `main` / `4ffaca40e6be` | `wallet-ms.requests.ts`, `MainPaymentProcess.vue` `goPaymentWithGiftcardOrTravel` | check y payload |
| `sky-wallet-api` | `main` / `eeb260581935` | `checkTravelVoucherAndGiftcard` | check directo a giftcard-ms |
| `sky-ms-wallet` | `main` / `234d6dbccec5` | `GiftcardPaymentUseCase.ts`, `PaymentConsumePartialUseCase.ts`, `gift-card/requests/funds.ts` | consume en el pago v2 |
| `wallet-giftcard-ms` | `main` / `3235834522b5` | `giftcard.controller.ts` `create-order` | consume |
| `configuration-qa-k8s` | `master` / `9d9dba63a272` | `WALLET_GIFTCARD_MS_URL`, `GIFTCARD_PAYMENT_METHOD_ID` | destinos QA |

## Notas manuales

- Giftcard y travel voucher **no** son adapters distintos en la factory del padre: el consume usa el gateway `GiftCard` y slugs `sky-gift-card` / travel-voucher en el hijo.
- Orden de parciales en v2: **giftcard → travel voucher → skycash → loyalty → travelbank → pasarela**.
- El check es el único hop material de checkout donde `sky-wallet-api` llama un `wallet-*-ms` sin pasar por `sky-ms-wallet`.
