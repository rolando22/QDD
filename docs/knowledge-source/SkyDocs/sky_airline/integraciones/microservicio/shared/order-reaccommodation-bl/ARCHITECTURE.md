# order-reaccommodation-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **órdenes de reacomodación**. Crea y gestiona la orden de
reacomodación de un pasajero afectado (cuando hay que reubicarlo en otro vuelo tras una
disrupción), coordinando con el booking y el BFF de reacomodación. Es el backend que
opera `skyin-reacomodation-module`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `skyin-reacomodation-module`, `register-affectation-bl` (HTTP `/order`, `/orders`)
- **Llamo a**: `booking-bl`, reaccommodation-bff; consume/emite AMQP

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-order` / `get-order` | Crea/consulta la orden de reacomodación |
| `reaccommodate-order` | Ejecuta la reacomodación |
| `amqp-event` | Eventos de reacomodación |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/order` | Crear orden de reacomodación |
| `GET`  | `/orders` | Consultar órdenes |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant BO as skyin-reacomodation-module
    participant OR as order-reaccommodation-bl
    participant BK as booking-bl
    BO->>OR: POST /order (pasajero afectado)
    OR->>BK: reubica en otro vuelo
    OR->>OR: reaccommodate-order
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de la reacomodación operada desde `skyin-reacomodation-module`. Ver [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md).
