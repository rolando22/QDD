# servicios-ticket-management-ms
> Versión: 3.1.0 | Última actualización: 07-07-2026

Microservicio de **gestión de tickets/casos en Salesforce**. Genera y actualiza
tickets (v1 y v2) en Salesforce a partir de eventos del negocio (devoluciones,
servicios, atención), y expone consultas sobre los casos. Es el puente entre los
flujos internos de Sky y la plataforma de casos de Salesforce.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `register-refund-bl`, `refund-backoffice-bl`, `chatbot-bl`, `payout-refund-bl` (creación/consulta de tickets)
- **Llamo a**: Salesforce (HTTP — sandbox `atento3--skyuat`), `servicios-refundid-generator`
- **Persisto**: los tickets en Mongo (`ticketsv2`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `ticket-management-db`, colección `ticketsv2`
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `ticket-generator` | Genera ticket en Salesforce (v1) |
| `ticket-v2-generator` | Genera ticket en Salesforce (v2) |
| `salesforce-query` | Consulta casos en Salesforce |
| `process-salesforce-results` | Procesa/normaliza resultados de Salesforce |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket` · `PUT /v1/ticket/salesforce` | Crear / actualizar ticket (v1) |
| `POST` | `/v2/ticket` · `PUT /v2/ticket/salesforce` | Crear / actualizar ticket (v2) |
| `GET`  | `/v1/query` | Consultar casos de Salesforce |

---

## Base de datos MongoDB

DB QA: `ticket-management-db` — colección `ticketsv2` (tickets generados).

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | Valor QA | Uso |
|----------|----------------|----------|-----|
| Salesforce | `salesforce.uri` | `https://atento3--skyuat.sandbox.my.salesforce.com` | Creación/consulta de casos |
| `servicios-refundid-generator` | (`uri`) | `http://servicios-refundid-generator-auto-deploy...:3000` | Generación de id de devolución |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BL as register-refund-bl / chatbot-bl
    participant TK as servicios-ticket-management-ms
    participant SF as Salesforce
    participant DB as MongoDB (ticketsv2)

    BL->>TK: POST /v2/ticket (crear caso)
    TK->>SF: crea caso en Salesforce
    SF-->>TK: caseId
    TK->>DB: guarda ticket (ticketsv2)
    BL->>TK: GET /v1/query (consulta)
    TK->>SF: query casos
    TK-->>BL: resultados
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/servicios-ticket-management-ms.yml`

---

## Notas especiales

- Existe también `servicios-ticket-management-bl` (capa de negocio); este `-ms` es la integración directa con Salesforce.
- Mantiene v1 y v2 de generación de tickets en paralelo.
