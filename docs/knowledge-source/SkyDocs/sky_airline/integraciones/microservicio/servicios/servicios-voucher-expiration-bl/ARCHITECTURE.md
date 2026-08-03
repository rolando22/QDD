# servicios-voucher-expiration-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **expiración y re-emisión de travel vouchers** (dominio servicios).
Gestiona el vencimiento de los travel vouchers: los expira y re-emite según reglas,
reaccionando a eventos y consultando gift cards, vouchers y reserva. Es el backend de
`skyin-voucher-expiration`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `skyin-voucher-expiration` (HTTP `expire-emit-tv`) + eventos (`expire-voucher.message`)
- **Llamo a**: `wallet-giftcard-ms`, `voucher-ms`, `get-giftcard`, `get-reservation-bl`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `expire-emit-tv` | `GET expire-emit-tv` | Expira/re-emite travel vouchers |
| `expire-voucher` | RabbitMQ `expire-voucher` | Procesa la expiración por evento |

---

## HTTP API

**Base path**: `/expire-emit-tv`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/expire-emit-tv` | Ejecuta expiración/re-emisión |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `wallet-giftcard-ms` | `wallet-giftcard-ms.client` | Gift cards/vouchers |
| `voucher-ms` | `voucher-ms.client` | Recuperación de voucher |
| `get-reservation-bl` | `get-reservation-bl.client` | Datos de la reserva |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as skyin-voucher-expiration
    participant VE as servicios-voucher-expiration-bl
    participant GC as wallet-giftcard-ms

    BO->>VE: GET /expire-emit-tv
    VE->>GC: consulta/expira vouchers vencidos
    VE->>VE: re-emite si corresponde
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Backend de `skyin-voucher-expiration`. Ver [flujo-giftcards-vouchers.md](../../../../flujos/flujo-giftcards-vouchers.md).
