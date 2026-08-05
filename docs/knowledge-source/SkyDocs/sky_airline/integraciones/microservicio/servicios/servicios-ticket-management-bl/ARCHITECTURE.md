# servicios-ticket-management-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **gestión de tickets/casos de atención**. Crea tickets (casos) y
sube adjuntos, valida emails, consulta casos en Salesforce y serializa su estado. Es
el orquestador de tickets del área de servicios/atención, apoyándose en Salesforce y
en almacenamiento GCS para los adjuntos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `chatbot-bl`, `refund-*`, atención (HTTP `v1/ticket`, `v1/attachments`)
- **Llamo a**: Salesforce (query/casos), GCS (adjuntos, `attachment-storage-bucket`), `servicios-refundid-generator`, `servicios-ticket-management` (ms)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Almacenamiento: Google Cloud Storage (adjuntos)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create.ticket` | `POST v1/ticket` | Crea el ticket/caso |
| `upload-attachments` | `POST v1/attachments` | Sube adjuntos a GCS |
| `email-validate` | interno | Valida el email |
| `salesforce-query` / `contact-cases` | interno | Consulta casos/contactos en Salesforce |
| `case-status-serializer` | interno | Normaliza el estado del caso |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket` | Crear ticket |
| `POST` | `/v1/attachments` | Subir adjuntos |

---

## Dependencias externas

| Servicio | Uso |
|----------|-----|
| Salesforce | Query/creación de casos |
| GCS (`attachment-storage-bucket`) | Adjuntos del ticket |
| `servicios-refundid-generator` | Id de devolución (si aplica) |
| `servicios-ticket-management` (ms) | Integración de tickets |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant AT as chatbot-bl / atención
    participant TM as servicios-ticket-management-bl
    participant SF as Salesforce
    participant GCS as GCS

    AT->>TM: POST /v1/ticket (+ /v1/attachments)
    TM->>TM: email-validate
    TM->>SF: crea/consulta caso
    TM->>GCS: sube adjuntos
    TM-->>AT: ticket + estado serializado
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

- Capa **BL** del dominio de tickets (el `-ms` es `servicios-ticket-management-ms`, integración directa Salesforce). Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).
