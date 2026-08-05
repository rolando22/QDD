# register-refund-bl
> Versión: 1.19.0 | Última actualización: 07-07-2026

Capa de negocio que **registra y orquesta las devoluciones** (refunds) desde el
canal de servicios. Crea y confirma órdenes de devolución, integra el motor de
cotización externo (**Deal Engine**), reacciona a eventos proactivos de
devolución (agencia/automáticos), y coordina la emisión de tickets y casos de
Salesforce. Es el punto donde una solicitud de devolución se convierte en una
orden trazable dentro del ecosistema.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-refund` (MFE) y el flujo de devoluciones (HTTP `register/*`, `v1/refund/*`)
- **Llamo a**: `pnr-information-init`, `sws-integration-retrieve-pnr`, `pnr-cancel-refund-bl`, `refund-deal-engine-il`, `ticket-management-bl`, `refundid-generator`
- **Consumo** (RabbitMQ): eventos proactivos y de confirmación (`refund-proactive`, `refund-proactiveAgency-exch`, `refund-order-confirmed`, `refund-payment-events`, `salesforce-feedback`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `register-refund-qa-bd`, colección `register-deal-engine`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer + publisher)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (12 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `create-refund-order` / `confirm-refund-order` | Crea/confirma la orden de devolución |
| `get-refund` | Consulta la devolución |
| `deal-engine-quote` / `deal-engine-webhook` | Cotización y webhook del Deal Engine |
| `refund-confirmed` / `refund-confirmed-full` | Procesa confirmación (parcial/total) |
| `ticket-confirmed` / `ticket-successful` | Emisión/confirmación de ticket |
| `process-completed` / `process-complete-proactive-agency` | Cierre de procesos proactivos |
| `salesforce-case-created` | Vincula caso de Salesforce |

---

## HTTP API

| Método | Endpoint | Controller | Descripción |
|--------|----------|-----------|-------------|
| `POST` | `/register/v1` | refund-order | Crear orden de devolución |
| `POST` | `/register/v1/confirm` · `/register/v1/confirm/ticket` | refund-order | Confirmar orden / ticket |
| `GET`  | `/register/v1/:webId?` | refund-order | Consultar devolución |
| `POST` | `/v1/refund/update` | deal-engine-order | Update desde Deal Engine |

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `refund-register-proactive-completed` | `refund-proactive` | `process-completed` | `process-completed` |
| `refund-register-proactive-ticket-successful` | `refund-proactive` | `ticket-successful` | `ticket-successful` |
| `refund-proactiveAgency-register-queue` | `refund-proactiveAgency-exch` | `refund-proactiveAgency.register` | proactivo agencia |
| `refund-confirmed` / `refund-confirmed-full` | `refund-order-confirmed` | `confirmed` / `confirmed-full` | `refund-confirmed(-full)` |
| `event-wallet` | `refund-payment-events` | `success` | pago exitoso |
| (salesforce) | `salesforce-feedback` | `case-created` | `salesforce-case-created` |

**Publica** (config): `refund-order-confirmed`, `refund-order-executed`, `notification-services`.

---

## Base de datos MongoDB

DB QA: `register-refund-qa-bd` — colección `register-deal-engine` (órdenes y cotizaciones del Deal Engine).

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `refund-deal-engine-il` | Motor de cotización de devoluciones (Deal Engine) |
| `pnr-information-init` / `sws-integration-retrieve-pnr` | Datos del PNR |
| `pnr-cancel-refund-bl` | Cancelación/refund del PNR |
| `ticket-management-bl` | Gestión/emisión de tickets |
| `refundid-generator` | Generación de id de devolución |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as mmb-refund
    participant RR as register-refund-bl
    participant DE as refund-deal-engine-il
    participant BUS as RabbitMQ
    participant TK as ticket-management-bl

    FE->>RR: POST /register/v1 (crear devolución)
    RR->>DE: cotiza (deal-engine-quote)
    RR->>RR: guarda register-deal-engine
    FE->>RR: POST /register/v1/confirm
    BUS->>RR: refund-order-confirmed / refund-payment-events
    RR->>TK: emite ticket
    BUS->>RR: salesforce-feedback (case-created)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/register-refund-bl.yml`

---

## Notas especiales

- Comparte la DB `register-refund-qa-bd` con `refund-backoffice-bl` (mismo cluster/credenciales).
