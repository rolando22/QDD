# sky-ms-wallet
> Versión: 2.12.0 | Última actualización: 23-04-2026

Microservicio de pagos central de Sky Airline. Gestiona el ciclo completo de pagos: creación de órdenes, captura por gateway, tokenización, publicación de eventos post-pago, y renderización del checkout embebido. Integra con 20+ proveedores de pago.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Express 4.17.1 (NO NestJS — arquitectura custom) |
| Lenguaje | TypeScript 4.9.5 |
| Mensajería | amqp-ts 1.8.0 (AMQP 0.9.1) |
| Base de datos | MongoDB (vía ms-crud-wallet) |
| Autenticación | JWT + auth-cloud service |
| Config | Config Server (sky lib) — recarga cada 5 min |
| Puerto | 5000 (prod), 5500 (dev con nodemon) |

---

## HTTP API — V1 (`/wallet`)

### Estado y configuración

| Método | Path | Descripción |
|--------|------|-------------|
| GET | `/wallet/status/:public_key` | Estado del wallet |
| GET | `/wallet/application-texts/:public_key` | Textos localizados |
| POST | `/wallet/auth` | Validar API key pública |
| GET | `/wallet/list-payment-methods/:public_key` | Métodos de pago disponibles |
| GET | `/wallet/payments/pnr/:pnr` | Pagos por PNR |

### Payment Links

| Método | Path | Descripción |
|--------|------|-------------|
| POST | `/wallet/link` | Crear link de pago (retail) |
| POST | `/wallet/charge-link` | Crear charge link (corporativo) |
| POST | `/wallet/link/get-payor` | Obtener pagador desde link |
| POST | `/wallet/link/get-by-url` | Obtener link por URL |

### Checkout y pagos

| Método | Path | Descripción |
|--------|------|-------------|
| GET | `/wallet/checkout/:token` | Renderizar checkout (JWT en URL) |
| POST | `/wallet/payment` | Crear orden de pago |
| GET | `/wallet/payment/status/:id` | Estado del pago |
| GET | `/wallet/payment/voucher/:payment_id` | Descargar voucher |
| POST | `/wallet/payment-method/change` | Cambiar método de pago |
| POST | `/wallet/validate-installments` | Validar cuotas |

### Captura por gateway (V1)

| Método | Path | Gateway |
|--------|------|---------|
| POST | `/wallet/payment/:payment_id/:payment_method_id/capture` | Genérico |
| POST | `/wallet/webpay/capture/:payment_id` | Webpay |
| POST | `/wallet/niubiz/capture/:payment_id` | Niubiz |
| POST | `/wallet/mercado-pago/payment/capture` | MercadoPago |
| POST | `/wallet/mercado-pago/payment/notification/:id` | MercadoPago webhook |
| POST | `/wallet/safetypay/payment/capture` | SafetyPay |
| POST | `/wallet/safetypay-rest/notification` | SafetyPay webhook |
| POST | `/wallet/binance/notification` | Binance Pay webhook |
| POST | `/wallet/worldpay/notification` | Worldpay webhook |
| POST | `/wallet/etpay/payment/notification` | ETPay webhook |
| POST | `/wallet/fpay/payment/capture` | FPay |
| POST | `/wallet/machpay/payment/capture` | Machpay |
| POST | `/wallet/banco-estado/notification` | Banco Estado webhook |
| POST | `/wallet/paypal-enroll/success` | PayPal enrollment |
| POST | `/wallet/banco-estado/payment/status` | Estado Banco Estado |
| POST | `/wallet/mercado-publico/notification` | Mercado Público webhook |

### Tokenización (V1)

| Método | Path | Descripción |
|--------|------|-------------|
| POST | `/wallet/paypal-tokenize/token` | Crear token PayPal |
| POST | `/wallet/paypal-tokenize/agreement` | Crear acuerdo PayPal |
| GET | `/wallet/access-token/:payment_method_id` | Token de método de pago |

---

## HTTP API — V2 (`/v2/wallet`)

| Método | Path | Descripción |
|--------|------|-------------|
| POST | `/v2/wallet/payment` | Crear orden (v2) |
| POST | `/v2/wallet/payment/:id/:method_id/capture` | Captura genérica |
| POST | `/v2/wallet/webpay/capture/:id` | Webpay capture |
| POST | `/v2/wallet/niubiz/capture/:id` | Niubiz capture |
| POST | `/v2/wallet/niubiz/token` | Token Niubiz |
| POST | `/v2/wallet/deuna/token` | Token DeUna |
| POST | `/v2/wallet/mercado-pago/payment/capture` | MercadoPago capture |
| POST | `/v2/wallet/mercado-pago/payment/notification/:id` | MercadoPago webhook |
| POST | `/v2/wallet/fpay/payment/capture` | FPay capture |
| POST | `/v2/wallet/safetypay/payment/capture` | SafetyPay capture |
| POST | `/v2/wallet/safetypay-rest/notification` | SafetyPay webhook |
| POST | `/v2/wallet/binance/notification` | Binance Pay webhook |
| POST | `/v2/wallet/redeem-giftcard` | Canjear gift card |
| POST | `/v2/wallet/payment/bnlp` | Reservar pago (booking) |
| POST | `/v2/wallet/payment/confirm` | Confirmar pago mercado público |
| POST | `/v2/wallet/payment/registry/:id` | Actualizar pasajeros |
| GET | `/v2/wallet/payment/status/registry/:id` | Estado de pago por registry |
| GET | `/v2/wallet/checkout/:token` | Renderizar checkout v2 |
| POST | `/v2/wallet/payment-methods` | Obtener métodos disponibles |

---

## RabbitMQ

- **Client**: amqp-ts (AMQP 0.9.1) — singleton, no NestJS transport
- **Config**: Todo vía env vars del config server

| Exchange/Queue | Env Var | Dirección | Propósito |
|---------------|---------|-----------|-----------|
| Exchange pagos | `EXCHANGE_NAME` | Publisher | Notificar pago completado |
| Queue pagos | `QUEUE_NAME` | Consumer | Recibir eventos de pago |
| Exchange pending | `EXCHANGE_UPDATE_PENDING` | Publisher | Órdenes pendientes |
| Exchange giftcard | `EXCHANGE_GIFTCARD_APPROVED` | Consumer | Aprobación gift card |
| Queue messages | `QUEUE_MESSAGES_EMITTED` | Consumer | Bus de mensajes interno |
| Exchange skycash | `EXCHANGE_CREATE_MOVEMENTS` | Publisher | Movimientos Sky Cash |
| Exchange tokenized | `EXCHANGE_TOKENIZED_CARD` | Publisher | Tokenización de tarjetas |
| Exchange order settled | `EXCHANGE_ORDER_SETTLED` | Publisher | Orden liquidada (loyalty, etc.) |

**Eventos consumidos desde `QUEUE_MESSAGES_EMITTED`**:
- `shopping-cart-management` → `ProccessPaymentSalesOrderUseCase`
- `giftcardCreated` → `ProcessGiftcardMessageUseCase`

---

## MongoDB (vía ms-crud-wallet)

Este servicio NO persiste directamente — delega a `ms-crud-wallet`.

| Colección | Uso |
|-----------|-----|
| `payments` | Órdenes de pago con estado, gateway, PNR, payor |
| `links` | Payment links activos/inactivos |
| `order_registry` | Registro de órdenes por PNR |
| `payment_methods` | Métodos disponibles por mercado |

---

## Integraciones de pago

| Gateway | Mercado | Tipo |
|---------|---------|------|
| Webpay | Chile | REST/SOAP |
| Niubiz | Perú | REST/SOAP |
| MercadoPago | AR/BR/CL | REST |
| PayPal | Global | REST + Token |
| SafetyPay | LATAM | REST/SOAP |
| Banco Estado | Chile | REST |
| Banco Chile | Chile | REST |
| Cielo | Brasil | REST |
| Rede | Brasil | REST |
| Machpay | Brasil | REST/QR |
| ETPay | Brasil | REST |
| Binance Pay | Global | REST |
| Worldpay | Global | REST |
| Cleo | Brasil | BNPL |
| FPay | Multi | BNPL |
| DeUna | Global | Tokenización |
| Mercado Público | Chile | REST (gov) |
| Sky Cash | Interno | MS interno |
| Gift Card | Interno | MS interno |
| Loyalty | Interno | MS interno |
| Credit Line | Interno | MS interno |

---

## Dependencias externas (HTTP)

```
auth-cloud                    → validación de tokens JWT
config-server                 → configuración dinámica
ms-crud-wallet                → persistencia de pagos
wallet-configuration-ms       → config de checkout
order-registry-ms             → registro de órdenes
loyalty-payment-ms            → deducción de puntos
skycash-ms                    → saldo Sky Cash
giftcard-ms                   → canje gift card
travelbank-management-ms      → fondos travelbank
accertify-ms                  → detección de fraude
kount-ms                      → prevención de fraude (feature flag)
wallet-logs-ms                → trazabilidad de pagos
+ 20 gateways externos (ver tabla arriba)
```

---

## Jobs programados (Cron)

| Job | Schedule | Función |
|-----|----------|---------|
| `payment_async_job` | Cada 30s | Consulta estado de pagos async en gateways externos |

---

## Patrones arquitecturales importantes

- **Config Server Pattern**: Config cargada externamente, recarga cada 5 minutos. Sin variables hardcodeadas.
- **Gateway Pattern**: Cada proveedor tiene su propio servicio (`application/services/gateways/`). Interface unificada.
- **Event Bus**: Post-pago publica a RabbitMQ para notificar a servicios downstream (order-registry, loyalty, etc.).
- **JWT en URL**: Los tokens de checkout se pasan como route params (`/checkout/:token`), no como headers.

---

## Cómo levantar localmente

```bash
# Requiere docker-compose para MongoDB + config-server
docker-compose up -d

# Instalar dependencias
npm install

# Copiar .env
cp .env.example .env.local  # ajustar PORT=5500

# Dev con hot reload
npm run dev

# Tests
npm test

# Build
npm run build-ts
```

**Variables clave para local**:
```
PORT=5500
URL_RABBIT=amqp://user:pass@localhost:5672/vhost
MS_CRUD_URL=http://localhost:3001
AUTH_API_URL=https://...
```

---

## Notas especiales

- **NO es NestJS**: Arquitectura Express custom con `@skyairline/lib-microservice-core`. Los patrones de NestJS (decorators, modules, etc.) no aplican.
- **amqp-ts**: Singleton de conexión. No usar `@nestjs/microservices` para interactuar.
- **Checkout embebido**: El servicio renderiza HTML (Express + EJS/Vue templates) para el formulario de pago — es un híbrido API + server-rendered.
- **V1 deprecado**: Los endpoints `/wallet/` (sin `/v2/`) son legacy. Los nuevos desarrollos van en `/v2/wallet/`.
- **Fraud detection**: Accertify siempre activo; Kount solo si `IS_KOUNT_ENABLE=true`.
