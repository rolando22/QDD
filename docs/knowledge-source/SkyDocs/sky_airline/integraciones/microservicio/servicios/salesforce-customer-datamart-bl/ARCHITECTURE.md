# salesforce-customer-datamart-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **datamart de clientes en Salesforce**. Mantiene sincronizados
los contactos de cliente en Salesforce: hace upsert de contactos, gestiona la fusión
(merge) de contactos duplicados y actualiza los datos según el feedback de
Salesforce. Es el puente que consolida la información de cliente hacia el CRM.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de cuenta/marketing que actualizan contacto (HTTP `contact/v1/*`)
- **Upstream mío** (RabbitMQ): `salesforce-feedback` / `case` (resultado de operaciones en Salesforce)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `userRequestLogs`, `contactsMerge`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `contact-upsert` | `POST contact/v1/upsert` | Upsert de contacto en Salesforce |
| `contact-merge-paginated` | `GET contact/v1/merge/pending` | Contactos duplicados pendientes de fusión |
| `contact-merge-confirm` | (confirmación) | Confirma la fusión |
| `contact-update-salesforce-data` | RabbitMQ `salesforce-feedback` | Actualiza datos según feedback |

---

## HTTP API

**Base path**: `/contact`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/contact/v1/upsert` | Upsert de contacto |
| `GET`  | `/contact/v1/merge/pending` | Fusiones pendientes |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `salesforce-feedback` | `case` | `salesforce-feedback.subscriber` → actualiza datos del contacto |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `userRequestLogs` | Log de upserts/solicitudes |
| `contactsMerge` | Contactos a fusionar |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Cuenta / marketing
    participant DM as salesforce-customer-datamart-bl
    participant SF as Salesforce
    participant BUS as RabbitMQ

    FE->>DM: POST /contact/v1/upsert
    DM->>SF: upsert de contacto
    BUS->>DM: salesforce-feedback/case
    DM->>DM: contact-update-salesforce-data (+ merge de duplicados)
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

- **Datamart de clientes**: consolida y deduplica contactos en Salesforce. Complementa la integración de tickets (`servicios-salesforce-integration-ms`) — aquí el foco es el **contacto/cliente**, no el caso.
