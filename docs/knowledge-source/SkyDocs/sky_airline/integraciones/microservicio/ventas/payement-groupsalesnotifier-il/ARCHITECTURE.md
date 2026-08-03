# payement-groupsalesnotifier-il
> Versión: (il) | Última actualización: 07-07-2026

Capa de integración que **notifica ventas de grupos a Infinity**. Escucha el pago
confirmado de una venta grupal (payment link group) y notifica a Infinity (sistema
externo de gestión de grupos/comercial). Es el puente de notificación de ventas grupales.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `wallet-order-settled` / `payment_link_group-is`
- **Llamo a**: Infinity (`notify-infinity.client`)

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `notify-infinity` | Notifica la venta grupal a Infinity |

---

## RabbitMQ (Consume)
| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `wallet-order-settled` | `payment_link_group-is` | `infinity.suscriber` → `notify-infinity` |

---

## Flujo principal
```
1. Pago de venta grupal (wallet-order-settled/payment_link_group-is)
2. notify-infinity → notifica a Infinity (externo)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **IL** hacia Infinity (grupos). Nombre con typo (`payement`). Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).
