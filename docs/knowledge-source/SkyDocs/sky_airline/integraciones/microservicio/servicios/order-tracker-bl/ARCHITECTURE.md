# order-tracker-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **tracking de órdenes**. Registra los eventos del ciclo de vida de una
orden (creada, pagada, emitida, fallida...) para trazar su estado end-to-end. Es la
bitácora de eventos de orden que permite seguir su avance.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de orden (`order-event.message`)
- **Persisto**: los eventos de la orden en MongoDB

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `register-order-event` | Registra un evento del ciclo de la orden |

---

## Flujo principal
```
1. Servicios de orden publican eventos → order-event
2. register-order-event → persiste el estado (trazabilidad)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Bitácora de **estados de la orden** (trazabilidad end-to-end); suscriptor de eventos.
