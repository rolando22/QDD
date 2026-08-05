# shopping-cart-notifier-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **notificador del carrito de compra**. Genera y envía la notificación
de la orden de venta inicial (Initial Sale), típicamente el comprobante/confirmación
con el detalle del carrito (vuelos, ancillaries), apoyándose en S3 para los adjuntos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el flujo de venta tras completar la orden (HTTP `v1/notify/order/IS`)
- **Almacenamiento**: AWS S3 (`s3-service`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `airports`, `ancillaries` (catálogos para el detalle)
- Almacenamiento: AWS S3
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `s3-service` | `POST v1/notify/order/IS` | Arma la notificación de la orden (Initial Sale) y la sube/adjunta vía S3 |

---

## HTTP API

**Base path**: `/v1/notify`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/notify/order/IS` | Notifica la orden de venta inicial |

---

## Base de datos MongoDB

Colecciones `airports`, `ancillaries` — catálogos para armar el detalle del comprobante.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant VS as Venta (orden completada)
    participant NO as shopping-cart-notifier-ms
    participant S3 as AWS S3

    VS->>NO: POST /v1/notify/order/IS
    NO->>NO: arma detalle (airports/ancillaries)
    NO->>S3: guarda/adjunta el comprobante
    NO-->>VS: notificación enviada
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

- Cierra el trío del carrito con la **notificación** de la orden. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
