# refund-asr-il
> Versión: 1.0.1 | Última actualización: 07-07-2026

Capa de integración de **devoluciones ASR** (Automated Sales Report / reporte
automatizado de ventas de aerolínea). Reacciona a los eventos de exportación del
proceso ASR para crear las devoluciones correspondientes en el motor de refunds,
registrarlas y coordinar la generación del id de devolución. Es el puente entre el
flujo ASR y `payout-refund-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): `asr-refund-exch` (`export-completed`, `refund-register-completed`)
- **Llamo a**: `payout-refund-bl`, `servicios-refundid-generator`, `reservation-order`
- **Contexto**: procesa el resultado de la conciliación/exportación ASR y lo convierte en devoluciones

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `refund_asr_il_qa_db`; también `@nestjs/typeorm` presente
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Cache: `@nestjs/cache-manager`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `create-dev-refund-asr` | Crea la devolución a partir del reporte ASR |
| `asr-refund-register` | Registra la devolución ASR |
| `get-order-manager` | Obtiene datos de la orden |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/refund-ars/create-dev-refund-asr` | Dispara la creación de devolución ASR (trigger manual) |

> Servicio principalmente **event-driven** (RabbitMQ).

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `asr-refund-complementer` | `asr-refund-exch` | `export-completed` | `asr-refund-completed` |
| `asr-refund-emiter` | `asr-refund-exch` | `refund-register-completed` | `asr-refund-register-completed` |

---

## Base de datos MongoDB

DB QA: `refund_asr_il_qa_db`

| Colección | Contenido |
|-----------|-----------|
| `dataRefunds` | Datos de devoluciones ASR |
| `logAsrRefunds` | Log del proceso ASR |

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `payout-refund-bl` | `http://payout-refund-bl-auto-deploy...:3000` | Crea la devolución |
| `servicios-refundid-generator` | `http://servicios-refundid-generator-auto-deploy...:3000` | Genera id de devolución |
| `reservation-order` | (client) | Datos de la orden |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ASR as Proceso ASR (export)
    participant BUS as RabbitMQ (asr-refund-exch)
    participant IL as refund-asr-il
    participant PR as payout-refund-bl

    ASR->>BUS: publish export-completed / refund-register-completed
    BUS->>IL: consume (complementer / emiter)
    IL->>IL: create-dev-refund-asr (dataRefunds)
    IL->>PR: crea la devolución
    IL->>IL: logAsrRefunds
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/refund-asr-il.yml`

---

## Notas especiales

- **IL = Integration Layer**: aísla el flujo ASR y lo traduce a devoluciones estándar en `payout-refund-bl`.
- Único MS del grupo con `@nestjs/typeorm` además de Mongoose (posible fuente SQL para ASR).
