# wallet-refund-bl
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Orquestador de devoluciones del wallet.** Es el hub que ejecuta las devoluciones
de dinero al medio de pago original, sin importar la pasarela: enruta cada refund
a su gateway (Rede, MercadoPago, PayPal, Webpay, Niubiz, FPay, Binance, Cleo…)
mediante una factory, maneja el reembolso a saldo (cashout/compensación), la
conversión de moneda y los casos SERNAC. Reúne el mayor fan-out de clientes del
dominio wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: motor de devoluciones / wallet (HTTP `refund-*`), gateways (confirmación de refund)
- **Llamo a** (vía `payment-gateway.factory`): `wallet-rede-ms`, `mercadopago-ms`, `paypal-ms`, `webpay-ms`, `wallet-niubiz-ms`, `fpay-ms`, `binance-ms`, `cleo-ms`, `skycash-ms`, `giftcard-ms`, `wallet-compensation-ms`, `wallet-sernac-ms`, `loyalty-ms`, `super-user-profile-ms`, `wallet-crud-api`, `configuration-ms`, `logs-ms`, `notification-ms`
- **AMQP**: consume/emite eventos de refund (`amqp-event`, `amqp.ts`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Mensajería: AMQP (eventos de refund)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (24 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Confirmación de refund | `confirm-refund`, `confirm-refund-v1`, `approved-refund(-v1/-v3)`, `get-original-payment-for-refund` |
| Cashout / compensación | `refund-cashout`, `confirm-refund-cashout`, `myra-cashout-confirmation`, `recharge-account`, `add-movement-to-account`, `get-or-create-account`, `update-movement` |
| SERNAC | `refund-sernac`, `refund-sernac-cashout`, `refund-sernac-with-payment-methods` |
| Moneda / eventos | `convert-currency-amount`, `amqp-event` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/refund-confirm` | `POST /rede/:gatewayId/:paymentId` |
| `/refund-compensation` | `POST /cashout`, `POST /` |
| `/refund-cashout` | `POST /` |
| `/refund-sernac` | `POST /`, `POST /cashout` |

---

## Dependencias externas (HTTP) — vía `payment-gateway.factory`

Enruta el refund al gateway del pago original:

| Categoría | Gateways / servicios |
|-----------|----------------------|
| Pasarelas | `wallet-rede-ms`, `mercadopago-ms`, `paypal-ms`, `webpay-ms`, `wallet-niubiz-ms`, `fpay-ms`, `binance-ms`, `cleo-ms` |
| Saldo interno | `skycash-ms`, `giftcard-ms`, `wallet-compensation-ms`, loyalty |
| Soporte | `wallet-sernac-ms`, `super-user-profile-ms`, `wallet-crud-api`, `configuration-ms`, `logs-ms`, `notification-ms` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PR as Motor de devoluciones / wallet
    participant WR as wallet-refund-bl
    participant F as payment-gateway.factory
    participant GW as Gateway original (Rede/MP/PayPal/Webpay/...)

    PR->>WR: POST /refund-confirm (o cashout/sernac)
    WR->>WR: get-original-payment-for-refund + convert-currency
    WR->>F: resuelve el gateway del pago original
    F->>GW: ejecuta la devolución
    GW-->>WR: confirmación
    WR->>WR: approved-refund → movimiento en cuenta
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-refund-bl.yml`

---

## Notas especiales

- **Punto de mayor acoplamiento del wallet**: conoce todas las pasarelas para poder devolver al medio original. La `payment-gateway.factory` es la abstracción clave.
- No confundir con `payout-refund-bl` (devoluciones desde el canal de servicios/backoffice): este `wallet-refund-bl` opera dentro del wallet y devuelve al medio de pago.
