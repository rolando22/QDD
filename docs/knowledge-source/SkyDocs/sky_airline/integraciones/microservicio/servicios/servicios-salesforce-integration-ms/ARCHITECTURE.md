# servicios-salesforce-integration-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **integración con Salesforce** (procesamiento masivo). Ejecuta
jobs y queries **bulk** contra Salesforce: crea trabajos de carga masiva, procesa
consultas por lotes y devuelve los resultados. Es la capa que aísla al ecosistema
de la Bulk API de Salesforce para operaciones de gran volumen.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: servicios que necesitan datos/operaciones masivas en Salesforce (HTTP `bulk/v1/*`)
- **Llamo a**: Salesforce Bulk API (`salesforce.client`)
- **Mensajería**: subscribers para procesar jobs/queries en background

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — muchos schemas (estado de jobs/queries)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-bulk-job` | `POST bulk/v1/job` | Crea un job de carga masiva |
| `process-bulk-job` | (subscriber) | Procesa el job en background |
| `bulk-query` | `POST bulk/v1/query` | Lanza una consulta masiva |
| `process-bulk-query` | (subscriber) | Procesa la consulta y devuelve resultados |

---

## HTTP API

**Base path**: `/bulk`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/bulk/v1/job` | Crear job masivo |
| `POST` | `/bulk/v1/query` | Consulta masiva |

---

## RabbitMQ (Consume)

Subscribers `bulk-job.subscriber` / `process-bulk-query.message` procesan jobs/queries en background (exchange/routing por config).

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Salesforce Bulk API | `salesforce.client` | Jobs y queries masivos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant SVC as Servicio consumidor
    participant SF as servicios-salesforce-integration-ms
    participant BUS as RabbitMQ
    participant SFDC as Salesforce (Bulk API)

    SVC->>SF: POST /bulk/v1/job (o query)
    SF->>BUS: encola el procesamiento
    BUS->>SF: process-bulk-job / process-bulk-query
    SF->>SFDC: ejecuta bulk
    SFDC-->>SF: resultados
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

- Especializado en **operaciones masivas** de Salesforce (Bulk API), distinto de `servicios-ticket-management-ms` (casos individuales).
