# notifications-ancillaries-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **notificaciones de ancillaries**. Envía el mail de confirmación de la
orden de servicios adicionales al pasajero, con el detalle y la tarifa. Es el notificador
específico del dominio ancillaries.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `order-ancillaries-bl` (HTTP `/mail/order/confirmation`)
- **Llamo a**: `notification-ms`, `tariff-anc-ms`, reservation, security

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-order-confirmation-mail` | `POST /mail/order/confirmation` | Envía el mail de confirmación de la orden de ancillaries |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/mail/order/confirmation` | Mail de confirmación de ancillaries |

---

## Flujo principal
```
1. order-ancillaries-bl → POST /mail/order/confirmation
2. arma detalle (tariff-anc-ms + reserva) → notification-ms envía
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Notificador del dominio **ancillaries**; consumido por `order-ancillaries-bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
