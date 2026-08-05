# document-manager-retrieve
> Versión: 2.1.0 | Última actualización: 07-07-2026

Microservicio de **generación y recuperación de documentos** de la reserva
(comprobantes/recibos). Crea documentos (PDF) a partir de plantillas y datos de la
orden, los guarda en GCS, los reenvía/recrea y permite obtener el PDF o generar y
enviar el recibo al cliente por email. Es el servicio de comprobantes del dominio
orden.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `chatbot-bl` (`/v1/get-document-and-send-receipt`), flujos de orden/comprobante
- **Llamo a**: `document-manager`, `reservation-order-retrieve`, `send-receipt-ms`, `notification-ms`, Sabre (recibos), GCS

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `reservation-order-bd`, colección `document-manager` (`strict: false`)
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Almacenamiento: Google Cloud Storage (`gcsService`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-document` | `POST v1/create-document` | Genera el documento a partir de plantilla + datos |
| `get-document` | `POST v1/get-document-and-send-receipt` | Obtiene el documento y envía el recibo |
| `resend-document` | `POST v1/resend-or-recreate-documents` | Reenvía o recrea documentos |
| `get-pdf-document` | `GET v1/document/pdf` | Devuelve el PDF |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/create-document` | Crear documento |
| `POST` | `/v1/get-document-and-send-receipt` | Obtener documento + enviar recibo |
| `POST` | `/v1/resend-or-recreate-documents` | Reenviar/recrear |
| `GET`  | `/v1/document/pdf` | Descargar PDF |

---

## Base de datos MongoDB

DB QA: `reservation-order-bd` — colección `document-manager` (esquema flexible, `strict:false`).

---

## Dependencias externas

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `document-manager` | `http://document-manager-auto-deploy...:3000` | Gestión de documentos |
| `reservation-order-retrieve` | `http://reservation-order-retrieve-auto-deploy...:3000` | Datos de la orden |
| `send-receipt-ms` | `http://send-receipt-ms-auto-deploy...:3000` | Envío de recibos |
| `notification-ms` | `http://notification-ms-auto-deploy...:3000/v1` | Notificaciones/email |
| Sabre (recibos) | `sabre-receipts.client` | Recibos desde Sabre |
| GCS | `gcsService` | Almacenamiento de PDFs |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CB as chatbot-bl / flujo orden
    participant DM as document-manager-retrieve
    participant RO as reservation-order-retrieve
    participant GCS as GCS
    participant NOT as notification-ms

    CB->>DM: POST /v1/get-document-and-send-receipt
    DM->>RO: obtiene datos de la orden
    DM->>DM: genera PDF (plantilla)
    DM->>GCS: guarda el PDF
    DM->>NOT: envía el recibo por email
    DM-->>CB: documento + confirmación
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/document-manager-retrieve.yml`

---

## Notas especiales

- Comparte DB (`reservation-order-bd`) con el dominio de órdenes.
- Es el backend de comprobantes de `chatbot-bl` (envío de recibo por chat).
