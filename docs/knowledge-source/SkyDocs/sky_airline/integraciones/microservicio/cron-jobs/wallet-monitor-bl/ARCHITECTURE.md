# wallet-monitor-bl
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Monitor de salud de los métodos de pago** del wallet. Es un job que verifica
periódicamente el estado (up/down) de cada pasarela de pago (Webpay, MercadoPago,
Worldpay, PayPal, SafetyPay, Banco de Chile, ETPay, Cielo, MACH…), registra su
estado y dispara alertas ante fallas. Es el observabilidad/health-check del
ecosistema de pagos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron): sin controllers HTTP; se dispara por schedule
- **Llamo a** (health de cada gateway): `webpay-ms`, `mercadopago-ms`, `worldpay-ms`, `paypal-ms`, `safetypay-ms`, `bancho-chile-ms`, `etpay-ms`, `cielo-ms`, `mach-ms`, `configuration-ms`, `notification-ms`
- **Alerta**: `notification-ms` ante método caído

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Base de datos: MongoDB (Mongoose) — colecciones `Monitor`, `Payment`, `Payment_method`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `trigger-payment-methods-status` | **Cron**: chequea el estado de todos los métodos de pago |
| `trigger-error-alert` | Dispara alerta ante método caído |
| `banco-chile` / `safetypay` / `mercadopago` / `worldpay` / `etpay` / `webpay` / `webpay-old` / `cielo` / `paypal` / `mach` | Chequeo específico por pasarela |

---

## Cron Jobs

| Job | Descripción |
|-----|-------------|
| `trigger-payment-methods-status` | Verifica periódicamente el estado de cada pasarela y actualiza `Monitor` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `Monitor` | Estado (up/down) de cada método de pago |
| `Payment_method` | Catálogo de métodos de pago |
| `Payment` | Pagos (referencia para el chequeo) |

---

## Dependencias externas (HTTP)

Health-check de cada pasarela: `webpay-ms`, `mercadopago-ms`, `worldpay-ms`, `paypal-ms`, `safetypay-ms`, `bancho-chile-ms` (sic), `etpay-ms`, `cielo-ms`, `mach-ms`. Alertas vía `notification-ms`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant MON as wallet-monitor-bl
    participant GW as Gateways (webpay/mp/worldpay/...)
    participant NOT as notification-ms
    participant DB as MongoDB (Monitor)

    CRON->>MON: trigger-payment-methods-status
    loop cada pasarela
        MON->>GW: health-check
        GW-->>MON: up/down
    end
    MON->>DB: actualiza Monitor
    alt algún método caído
        MON->>NOT: trigger-error-alert
    end
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-monitor-bl.yml`

---

## Notas especiales

- Es el **health-check central de pagos**: da visibilidad temprana de caídas de pasarelas antes de que impacten al cliente.
- Cubre incluso pasarelas aún no documentadas individualmente (ETPay, Cielo, MACH) — buen índice del universo de gateways.
