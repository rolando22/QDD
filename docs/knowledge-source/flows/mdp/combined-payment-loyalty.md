---
type: cross-repository-flow
flow_id: combined-payment-loyalty
owner_domain: mdp
participating_domains:
  - mdp
  - venta-inicial
repositories:
  - app-retail-payment-process
  - sky-wallet-api
  - sky-ms-wallet
  - sky-ms-crud-wallet
  - wallet-loyalty-payment-management-ms
  - payment-management-publisher-ms
  - initial-sale-registry-management
  - configuration-qa-k8s
status: draft
last_verified: 2026-09-16
---

# Flujo end-to-end — Pago combinado con loyalty (SKY Plus)

El pasajero aplica puntos SKY Plus a parte del total y cubre el saldo con un medio de pasarela
(Webpay, Deuna, Niubiz, etc.). Wallet crea un pago secundario loyalty, descuenta el monto del
pago padre y recién entonces despacha el gateway principal.

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `Cursor Grok 4.6`
- **Entrada**: toggle de puntos en `LoyaltyPointsSection` con un slug de pasarela ya elegido
- **Resultado esperado**: pago loyalty persistido, monto padre reducido, orden del medio principal creada y evento `paymentApproved` con `paymentDetails` que incluye loyalty

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | Payload MFE `loyalty` + `amount` reducido; `POST /v2/wallet/payment`; `CreateOrderV2UseCase` exige resto para el método principal; `LoyaltyPaymentUseCase` / `LoyaltyPartialPaymentUseCase`; `POST /v2/orders` a `wallet-loyalty-payment-management-ms`; persistencia CRUD; publicación con slug `loyalty`. |
| Inferencia | APIM `/wallet` → `sky-wallet-api`. Runtime QA carga `configuration-qa-k8s`. |
| Faltante | Binding APIM; runtime correlacionado; conversión exacta puntos→monto (vive en el MFE/cuenta, no reabierta aquí). |
| Contradicho | Ninguno frente al código v2 vigente. |

## Vista general

```mermaid
flowchart TD
    A["Checkout con puntos ON"] -->|"Confirmado"| B["app-retail-payment-process"]
    B -->|"POST /v2/wallet/payment"| C["sky-wallet-api"]
    C -->|"Confirmado"| D["CreateOrderV2UseCase"]
    D -->|"Confirmado loyalty"| E["LoyaltyPartialPaymentUseCase"]
    E -->|"POST /v2/orders"| F["wallet-loyalty-payment-management-ms"]
    E -->|"Confirmado"| G["sky-ms-crud-wallet pago loyalty"]
    D -->|"resto del monto"| H["PaymentGatewayFactory"]
    H -->|"Confirmado"| I["evento paymentApproved"]
```

## Alcance

- **Inicio**: el usuario activa loyalty y paga el resto con un medio distinto de `loyalty`.
- **Fin**: payment padre con `metadata.reference_loyalty_id` y publicación que lista loyalty en `paymentDetails`.
- **Incluye**: camino v2 (`doOrderv2` → `CreateOrderV2UseCase`), token v2 `loyaltyMemberId`, rollback si el gateway principal falla.
- **No incluye**: compra total solo con puntos, recarga de puntos, Payment Link corporativo, ni el detalle interno del motor de millas.

La fachada MFE → APIM → `sky-wallet-api` → `sky-ms-wallet` es la de `mdp/retail-checkout-payment.md`.

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `app-retail-payment-process` | mdp | arma `loyalty` y resta el monto al payload | `main` / `4ffaca40e6be` |
| `sky-wallet-api` | mdp | proxy `POST /v2/wallet/payment` | `main` / `eeb260581935` |
| `sky-ms-wallet` | mdp | pago parcial loyalty y luego factory | `main` / `234d6dbccec5` |
| `sky-ms-crud-wallet` | mdp | persiste pago padre y pago loyalty | `main` / `953567f429a6` |
| `wallet-loyalty-payment-management-ms` | mdp | crea la orden de puntos v2 | `main` / `6057c9bdcff0` |
| `payment-management-publisher-ms` | mdp | publica `paymentApproved` | `main` / `1b125c9aae2b` |
| `initial-sale-registry-management` | venta-inicial | consume `retail-is` | `main` / `8bb40c1b661e` |
| `configuration-qa-k8s` | plataforma | `WALLET_LOYALTY_PAYMENT_MANAGEMENT_MS_URL` | `master` / `9d9dba63a272` |

## Lectura por fases

### Fase 1 — El MFE descuenta puntos del total

- **Entrada**: `loyaltyPayment`, `loyaltyAmountToPay`, `loyaltyPointsToUse`, `userIdentifier`.
- **Componente**: `app-retail-payment-process` — `useWebpayRestCheckout.ts`, `useDeunaPayment.applyLoyaltyToPayload`.
- **Comportamiento**: si loyalty está activo, el payload lleva `loyalty: { amount, currency, payment_method_id, userIdentifier, amountInPoints }` y `payload.amount -= loyaltyAmountToPay`. El `payment_method_id` del body sigue siendo el de la pasarela.
- **Salida**: `walletPayment` → `POST /v2/wallet/payment`.
- **Evidencia**: `Confirmado` en Webpay, Deuna, SafetyPay, Travelpay y Rede.

### Fase 2 — Wallet exige un resto para el método principal

- **Entrada**: `request.loyalty` con `currency`, `amount`, `userIdentifier` y `payment_method_id` distinto al principal.
- **Componente**: `sky-ms-wallet` — `CreateOrderUseCase.ts` (sabre-order) `getAvailablePartialPayments` + `PartialPayment.exec`.
- **Comportamiento**: loyalty entra en `availables_partial_payments`. Si `payment.amount <= request.loyalty.amount` lanza *El monto parcial loyalty no deja saldo para el método principal*.
- **Salida**: `LoyaltyPaymentUseCase.exec` con `parentMethod` = slug de la pasarela.
- **Evidencia**: `Confirmado` — `PartialPayment.ts` mapea `"loyalty"` a `LoyaltyPaymentUseCase`.

### Fase 3 — Se crea el pago loyalty y se llama al MS de millas

- **Entrada**: monto/puntos e identificador del miembro.
- **Componente**: `LoyaltyPartialPaymentUseCase` + `LoyaltyPayment.createOrder`.
- **Comportamiento**: clona un pago hijo, `POST /payment/create` en CRUD, y con token v2 (canal no corporativo) llama `POST ${WALLET_LOYALTY_MS_URL}/v2/orders` (`createLoyaltyV2`). Reduce `payment.amount` del padre y guarda `metadata.reference_loyalty_id`.
- **Salida**: orden loyalty y padre con saldo restante.
- **Evidencia**: `Confirmado` — `order-wallet-v2.controller.ts` `@Controller('v2/orders')` y config QA `WALLET_LOYALTY_PAYMENT_MANAGEMENT_MS_URL`. Bootstrap mapea esa URL a `WALLET_LOYALTY_MS_URL`.

### Fase 4 — El resto va a la pasarela y se publica el combinado

- **Entrada**: padre con monto ya descontado.
- **Componente**: `PaymentGatewayFactory` + `PublishPaymentProcessUseCase`.
- **Comportamiento**: crea la orden del slug principal. Al publicar, `PARTIAL_PAYMENT_SLUGS.loyalty = "loyalty"` entra en `paymentDetails`.
- **Salida**: evento con dos (o más) líneas de pago.
- **Evidencia**: `Confirmado` publisher y mapa de parciales.

## Contratos entre componentes

### HTTP

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `app-retail-payment-process` | `POST /v2/wallet/payment` | `sky-wallet-api` | inicia pago combinado | Confirmado `walletPayment` + body `loyalty` |
| `sky-wallet-api` | `POST /v2/wallet/payment` | `sky-ms-wallet` `doOrderv2` | `CreateOrderV2UseCase` | Confirmado proxy |
| `sky-ms-wallet` | `POST /payment/create` | `sky-ms-crud-wallet` | persiste pago loyalty hijo | Confirmado `LoyaltyPartialPaymentUseCase` |
| `sky-ms-wallet` | `POST /v2/orders` | `wallet-loyalty-payment-management-ms` | debita puntos | Confirmado `createLoyaltyV2` + `@Post('')` |
| `sky-ms-wallet` | gateway del slug padre | adapter `wallet-*-ms` | cubre el resto | Confirmado factory; ver flujo retail |

### RabbitMQ

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `payment-management-publisher-ms` | `wallet-order-settled` / `retail-is` | `initialSale-payment-queue` | registro avanza con el combinado | Confirmado; runtime faltante |

### Frontend o navegación

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `LoyaltyPointsSection` | toggle loyalty | store `loyaltyPayment` | descuenta monto en UI y payload | Confirmado |
| store | `getPaymentAmountsDiscounted.loyalty` | carrito | muestra descuento de puntos | Confirmado getter |

## Persistencia y estados

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `sky-ms-crud-wallet` | pago hijo loyalty | create + update | created → approved/rejected | Confirmado |
| `sky-ms-crud-wallet` | pago padre | update | `amount` baja; `reference_loyalty_id` | Confirmado `LoyaltyPaymentUseCase` |

## Happy path

1. El pasajero activa puntos y elige una pasarela.
2. El MFE envía `loyalty` y un `amount` ya reducido.
3. `CreateOrderV2UseCase` valida que quede saldo para el método principal.
4. `LoyaltyPartialPaymentUseCase` persiste el hijo y llama `/v2/orders`.
5. El padre queda con el resto; la factory crea la orden de la pasarela.
6. Se publica `paymentApproved` con loyalty en `paymentDetails`.

## Flujos alternativos y errores

### El parcial cubre el total

- **Se origina en**: `CreateOrderV2UseCase` al iterar `availables_partial_payments`.
- **Propagación**: error *no deja saldo para el método principal*.
- **Resultado observable**: no se crea la orden de la pasarela. El pago 100% loyalty es otro camino (slug `loyalty`).
- **Evidencia**: `Confirmado`.

### Falla loyalty

- **Se origina en**: `LoyaltyPartialPaymentUseCase` si `createOrder` no es success.
- **Propagación**: hijo rejected; el use case padre aborta antes de la factory.
- **Resultado observable**: checkout en error; no hay captura de tarjeta.
- **Evidencia**: `Confirmado`.

### Falla la pasarela después de debitar puntos

- **Se origina en**: factory / capture del slug principal.
- **Propagación**: `RollbackUsedLoyaltyPaymentUseCase` si existe `metadata.reference_loyalty_id`.
- **Resultado observable**: intento de revertir la orden loyalty.
- **Evidencia**: `Confirmado` en `RollbackPartialPaymentsUseCase` y `CreateOrderUseCase.rollbackPartialPayments`.

### Token v2 sin member id

- **Se origina en**: `prepareTokenV2PaymentRequest`.
- **Propagación**: `No fue posible autorizar loyalty para token v2`.
- **Resultado observable**: el combinado no arranca.
- **Evidencia**: `Confirmado`.

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| puntos debitados | `wallet-loyalty-payment-management-ms` | `POST /v2/orders` | Confirmado en código |
| total a pagar menor | MFE + pago padre | `amount` reducido y UI de puntos | Confirmado |
| pasarela cobra el resto | factory | orden del slug principal | Confirmado |
| evento combinado | publisher | `paymentDetails` con `loyalty` | Confirmado |

## Gaps y preguntas abiertas

- [ ] Confirmar runtime QA con un `registryId` que traiga loyalty + pasarela en el mismo envelope.
- [ ] Documentar el camino 100% puntos (slug `loyalty`) si el negocio lo pide aparte.
- [ ] Binding APIM del segmento `/wallet`.

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `app-retail-payment-process` | `main` / `4ffaca40e6be` | `useWebpayRestCheckout.ts`, `useDeunaPayment.ts` | body `loyalty` y `amount` descontado |
| `sky-ms-wallet` | `main` / `234d6dbccec5` | `CreateOrderUseCase.ts`, `PartialPaymentUseCase.ts`, `LoyaltyPartialPaymentUseCase.ts`, `create-v2.ts` | orden de ejecución y HTTP v2 |
| `wallet-loyalty-payment-management-ms` | `main` / `6057c9bdcff0` | `order-wallet-v2.controller.ts` | `POST /v2/orders` |
| `configuration-qa-k8s` | `master` / `9d9dba63a272` | `wallet-ms-qa.yml` `WALLET_LOYALTY_PAYMENT_MANAGEMENT_MS_URL` | destino QA |

## Notas manuales

- En el MFE, loyalty **no puede** usarse junto con billetera/giftcard/voucher para las tasas: el copy de `es.json` lo advierte. El backend igual itera parciales en orden giftcard → voucher → skycash → loyalty → travelbank.
- `payload.amount` reducido en el front es presentación/pasarela; Wallet vuelve a restar `loyalty.amount` del pago persistido. No tratar esas dos restas como sistemas de registro distintos sin mirar el padre en CRUD.
- Corporativo no usa `createLoyaltyV2` (`channel === "CORPORATE"` fuerza el client legado).
