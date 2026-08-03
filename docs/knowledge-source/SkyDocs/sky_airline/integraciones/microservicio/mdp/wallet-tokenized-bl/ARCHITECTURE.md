# wallet-tokenized-bl
> Versión: 1.6.0 | Última actualización: 07-07-2026

Capa de negocio de **tarjetas tokenizadas** del wallet. Gestiona el registro y la
baja de tarjetas guardadas (tokenizadas) del pasajero, delegando la tokenización
en la pasarela correspondiente (MercadoPago, PayPal, …) mediante una factory de
gateways. Reacciona a eventos de tokenización y notifica al cliente.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: wallet/checkout (HTTP `cards/*`)
- **Upstream mío** (RabbitMQ): evento `tokenized` (queue `wallet-tokenized`)
- **Llamo a**: `sky-ms-crud-wallet` (CRUD), `wallet-mercadopago-ms`, `wallet-paypal-ms`, `notification-ms` — vía `method-gateway.factory`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `Cards`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-card` | `POST cards` | Registra/tokeniza una tarjeta |
| `cancel-card` | `PUT cards/cancel` | Da de baja una tarjeta tokenizada |
| `send-mail` | (interno) | Notifica al cliente |

---

## HTTP API

**Base path**: `/cards`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/cards` | Registrar/tokenizar tarjeta |
| `PUT`  | `/cards/cancel` | Cancelar tarjeta |

---

## RabbitMQ (Consume)

| Queue | Routing Key | Handler |
|-------|-------------|---------|
| `wallet-tokenized` | `tokenized` | `wallet-tokenized.consumer` — procesa el resultado de tokenización |

---

## Base de datos MongoDB

Colección `Cards` — tarjetas tokenizadas del usuario.

---

## Dependencias externas (HTTP) — vía `method-gateway.factory`

| Servicio | Config key URL | Uso |
|----------|----------------|-----|
| `sky-ms-crud-wallet` | `CRUD_MS_URL` | CRUD de tarjetas en el wallet |
| `wallet-mercadopago-ms` | `MERCADO_PAGO_MS_URL` | Tokenización MercadoPago |
| `wallet-paypal-ms` | `WALLET_PAYPAL_MS_URL` | Tokenización PayPal |
| `notification-ms` | `NOTIFICATION_MS_URL` | Notificación al cliente |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant TK as wallet-tokenized-bl
    participant GW as method-gateway.factory (MercadoPago/PayPal)
    participant BUS as RabbitMQ
    participant CRUD as sky-ms-crud-wallet

    CO->>TK: POST /cards (registrar tarjeta)
    TK->>GW: tokeniza en la pasarela
    BUS->>TK: evento tokenized (wallet-tokenized)
    TK->>CRUD: guarda la tarjeta tokenizada
    TK->>TK: send-mail (notifica)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-tokenized-bl.yml`

---

## Notas especiales

- Usa una **factory de gateways** (`method-gateway.factory`) para abstraer la pasarela de tokenización — extensible a nuevos proveedores.
