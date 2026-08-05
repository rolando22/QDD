# voucher-bl
> Versión: 1.0.0 | Última actualización: 07-07-2026

Capa de negocio de **vouchers de viaje** (travel vouchers). Orquesta las
operaciones sobre vouchers: verificar su validez, reenviarlos (por voucher o por
PNR), y procesar su devolución. Coordina la recuperación del voucher, la
notificación al cliente y la relación con gift cards y booking. Es el BL que el
resto de los flujos consume para operar vouchers.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de venta/MMB/backoffice que usan vouchers (HTTP `voucher/*`)
- **Llamo a**: `voucher-ms` / `ms-voucher`, `booking-ms`, `giftcard-ms`, `notification-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `check-voucher` / `check-voucher-v2` | `POST voucher/check` · `/v2/check` | Verifica validez del voucher |
| `resend-voucher` | `POST voucher/resend` | Reenvía el voucher |
| `resend-voucher-according-pnr` | `POST voucher/pnr/resend/` | Reenvía por PNR |
| `voucher-refund` | `POST voucher/refund` | Devolución del voucher |

---

## HTTP API

**Base path**: `/voucher`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/voucher/check` · `/voucher/v2/check` | Verificar voucher |
| `POST` | `/voucher/resend` · `/voucher/pnr/resend/` | Reenviar (voucher / por PNR) |
| `POST` | `/voucher/refund` | Devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `voucher-ms` / `ms-voucher` | `voucher-ms.client` / `ms-voucher.client` | Recuperación del voucher |
| `booking-ms` | `booking-ms.client` | Datos de la reserva |
| `giftcard-ms` | `giftcard-ms.client` | Relación con gift cards |
| `notification-ms` | `notification-ms.client` | Reenvío/notificación |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Venta / MMB / backoffice
    participant VB as voucher-bl
    participant VM as voucher-ms
    participant NOT as notification-ms

    FE->>VB: POST /voucher/check (validez)
    VB->>VM: recupera el voucher
    VB-->>FE: estado del voucher
    FE->>VB: POST /voucher/resend
    VB->>NOT: reenvía al cliente
    FE->>VB: POST /voucher/refund
    VB->>VB: procesa devolución
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/voucher-bl.yml`

---

## Notas especiales

- Trabaja sobre `voucher-ms` (recuperación) — patrón BL/MS. Convive con `voucher_ms` (Express, shared) que es una implementación separada/legacy de vouchers.
