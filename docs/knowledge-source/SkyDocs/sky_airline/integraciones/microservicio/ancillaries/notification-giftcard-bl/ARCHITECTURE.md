# notification-giftcard-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **notificaciones de gift cards**. Al emitirse una gift card, notifica a
las partes involucradas —comprador, pagador (payor) y destinatario (client)— con el
comprobante/PDF. Es el notificador especializado de gift cards.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `giftcard-giftcardCreated` / `GIFTCARD`
- **Llamo a**: `notification-ms`, retrieve-pdf

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `client-notification` | Notifica al destinatario |
| `payor-notification` | Notifica al pagador |
| `buyer-notification` | Notifica al comprador |

---

## RabbitMQ (Consume)
| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `giftcard-giftcardCreated` | `GIFTCARD` | `giftcard-issued.message` |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant GC as wallet-giftcard-ms
    participant BUS as RabbitMQ
    participant NG as notification-giftcard-bl
    GC->>BUS: giftcard-giftcardCreated / GIFTCARD
    BUS->>NG: giftcard-issued
    NG->>NG: notifica comprador + pagador + destinatario (con PDF)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Notifica a las 3 partes de una gift card (comprador/pagador/destinatario). Consume el mismo evento que `wallet-giftcard-notification-ms` con routing distinto (`GIFTCARD`). Ver [flujo-giftcards-vouchers.md](../../../../flujos/flujo-giftcards-vouchers.md).
