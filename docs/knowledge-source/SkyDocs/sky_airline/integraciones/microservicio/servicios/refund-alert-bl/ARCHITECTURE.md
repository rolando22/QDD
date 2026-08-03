# refund-alert-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **alertas de devolución**. Guarda y actualiza las alertas de
refund (avisos de devoluciones que requieren atención: pendientes, con error, fuera
de SLA), publicándolas para el backoffice. Es el productor de alertas del dominio
devoluciones; su cara visible es `skyin-refund-control-module`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de devolución (HTTP `v1/refund/alert`)
- **Publico** (RabbitMQ): `refund-refundAlert`
- **Downstream**: `refund-alert-ms` (almacena/consulta), `skyin-refund-control-module` (UI)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `save-refund-alert` | `POST v1/refund/alert` | Guarda una alerta de devolución |
| `update-refund-alert` | interno | Actualiza la alerta |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/refund/alert` | Crear alerta de devolución |

---

## RabbitMQ (Publica)

| Exchange | Cuándo |
|----------|--------|
| `refund-refundAlert` | Al crear/actualizar una alerta |

---

## Flujo principal

```
1. Flujo de devolución → POST /v1/refund/alert
2. save-refund-alert → publica refund-refundAlert
3. refund-alert-ms almacena; skyin-refund-control-module la muestra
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

- Productor de **alertas de devolución** (par con `refund-alert-ms`). La UI es `skyin-refund-control-module`.
- Conserva scaffold (`jsonplaceholder.client`).
