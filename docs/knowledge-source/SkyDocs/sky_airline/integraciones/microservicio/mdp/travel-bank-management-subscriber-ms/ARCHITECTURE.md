# travel-bank-management-subscriber-ms
> Versión: 1.2.1 | Última actualización: 07-07-2026

Microservicio **suscriptor de eventos de Travel Bank**. Escucha los eventos del
ciclo de cuenta (usuario creado/actualizado, creación de movimiento, transferencia
aprobada/declinada) y ejecuta las acciones correspondientes sobre la cuenta Travel
Bank: crearla, registrar movimientos, actualizar transferencias y liquidar. Es el
"lado consumer" que reacciona a lo que se publica del dominio wallet/Travel Bank.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): queue `wallet-travelBank` con routing keys `UserManagement.userCreated`, `UserManagement.userUpdated`, `createMovement`, `transfer.approved`, `transfer.declined`
- **Llamo a**: `process-travel-bank-bl` (procesa la lógica de Travel Bank)
- **Contraparte**: `travel-bank-management-publisher-ms` (publisher)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer) — **sin controllers HTTP**
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `travel-bank-subscriber` | Router de eventos por routing key |
| `create-travel-bank-account` | Crea la cuenta ante `UserManagement.userCreated` |
| `register-payment-movement` | Registra movimiento ante `createMovement` |
| `update-transfer-movements` | Actualiza movimientos ante `transfer.approved`/`declined` |
| `settle-account` | Liquida la cuenta |

---

## RabbitMQ (Consume)

| Queue | Routing Keys | Handler |
|-------|--------------|---------|
| `wallet-travelBank` | `UserManagement.userCreated`, `UserManagement.userUpdated`, `createMovement`, `transfer.approved`, `transfer.declined` | `rabbit-mq.subscriber` → interactor según routing key |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `process-travel-bank-bl` | `process-travel-bank-bl.client` | Procesa la lógica de Travel Bank |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PUB as Publishers (accounts / wallet / transfers)
    participant BUS as RabbitMQ (wallet-travelBank)
    participant SUB as travel-bank-management-subscriber-ms
    participant BL as process-travel-bank-bl

    PUB->>BUS: UserManagement.userCreated / createMovement / transfer.approved
    BUS->>SUB: consume por routing key
    SUB->>BL: crea cuenta / registra movimiento / actualiza transferencia
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/travel-bank-management-subscriber-ms.yml`

---

## Notas especiales

- Es un **servicio suscriptor puro** (sin HTTP): toda su entrada es RabbitMQ.
- Par con `travel-bank-management-publisher-ms`; juntos desacoplan la mensajería de Travel Bank del `travel-bank-account-management-ms`.
