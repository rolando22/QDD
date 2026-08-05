# wallet-giftcard-notification-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio **notificador de gift cards**. Escucha el evento de creación de gift
card y envía al cliente el correo con el comprobante/recibo de su gift card,
delegando el envío en `notification-ms`. Es el suscriptor que cierra el flujo de
emisión con la comunicación al cliente.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `giftcard-giftcardCreated` / `NOTIFICATION` (queue `wallet-notification`)
- **Llamo a**: `notification-ms` (`MS_NOTIFICATIONS_URL`) — envío del email

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer) — **sin controllers HTTP**
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-mail` | RabbitMQ `giftcard-giftcardCreated`/`NOTIFICATION` | Envía el email/recibo de la gift card |

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `wallet-notification` | `giftcard-giftcardCreated` | `NOTIFICATION` | `email-receipt.message` → `send-mail` |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | Uso |
|----------|----------------|-----|
| `notification-ms` | `MS_NOTIFICATIONS_URL` (`http://notification-ms-auto-deploy...:3000`) | Envío del correo de la gift card |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant GC as wallet-giftcard-ms
    participant BUS as RabbitMQ (giftcard-giftcardCreated)
    participant GN as wallet-giftcard-notification-ms
    participant NOT as notification-ms

    GC->>BUS: publish NOTIFICATION (gift card creada)
    BUS->>GN: wallet-notification
    GN->>NOT: envía email/recibo de la gift card
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-giftcard-notification-ms.yml`

---

## Notas especiales

- **Suscriptor puro** (sin HTTP): un único caso de uso (enviar el correo de la gift card).
- Desacopla la notificación de la emisión: `wallet-giftcard-ms` publica, este MS notifica.
