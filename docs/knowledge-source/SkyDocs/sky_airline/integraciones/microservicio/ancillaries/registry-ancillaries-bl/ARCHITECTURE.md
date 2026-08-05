# registry-ancillaries-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **registro y emisión de ancillaries** (servicios adicionales).
Crea el registro de servicios de una compra, reacciona al pago (`wallet-order-settled`)
para emitir los ancillaries en Sabre, y coordina asientos, servicios y seguro. Es el
hilo de datos de los servicios adicionales agregados a la reserva.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `wallet-order-settled` (`retail-mmb`), `ancillaries-adding-services`
- **Llamo a**: `seats-availability-bl`, `services-availability-bl`, `insurance-bl`, `add-services-bl`, `airport-list`
- **HTTP**: consulta del registro para pago/emisión

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-registry` | Crea el registro de ancillaries |
| `register-payment` | Registra el pago de los servicios |
| `get-registry` / `get-registry-for-payment` | Consulta el registro |
| `start-emmit-registry` / `emmit-registry` | Emite los ancillaries en Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/registry` | Consulta el registro |
| `GET`  | `/v1/sabre/paymentDetails/registry` | Detalles de pago del registro |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `wallet-order-settled` | `retail-mmb` | `register-registry-payment.message` |
| `ancillaries-adding-services` | — | `start-emmit-registry.message` |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `seats-availability-bl` | Asientos |
| `services-availability-bl` | Servicios |
| `insurance-bl` | Seguro |
| `add-services-bl` | Alta de servicios (Sabre) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (wallet-order-settled)
    participant RA as registry-ancillaries-bl
    participant AS as add-services-bl / seats / insurance

    BUS->>RA: retail-mmb (pago de servicios)
    RA->>RA: register-payment + create-registry
    BUS->>RA: ancillaries-adding-services → start-emmit-registry
    RA->>AS: emite ancillaries (Sabre)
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

- Hilo de datos de los **servicios adicionales** post-pago: consume `wallet-order-settled` y emite los ancillaries en Sabre. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md) y [flujo-mmb.md](../../../../flujos/flujo-mmb.md).
