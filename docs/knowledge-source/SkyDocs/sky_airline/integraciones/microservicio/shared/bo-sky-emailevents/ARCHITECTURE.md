# bo-sky-emailevents
> Versión: (Express) | Última actualización: 14-07-2026

Microservicio que **recibe y procesa los eventos de email de SendGrid** (webhooks: entregado, abierto, click, bounce, spam, etc.). Expone un endpoint webhook (`POST /sendgrid/trackEvent`) que SendGrid invoca ante cada evento del correo enviado; el servicio los persiste/normaliza para tracking y analítica de comunicaciones del ecosistema Sky. Es la "oreja" de eventos de email del backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream (webhook)**: **SendGrid** llama a `POST /sendgrid/trackEvent` con los eventos del correo.
- **Persistencia/proceso**: `events/events.js` + `utils/dataAccess.js` (registro de eventos de email).
- **Complementa a**: `marketing-cloud-il`, `communication-bl` (envío de comunicaciones).

---

---

## Stack

- Runtime: **Node.js + Express 4** (`index.js`)
- Proceso: `events/events.js`, `utils/dataAccess.js`
- Docs: Swagger (`/api-docs.json`)

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/sendgrid/trackEvent` | **Webhook de SendGrid**: recibe eventos del correo (delivered/open/click/bounce/…) y los registra |
| `GET` | `/health` · `/ready` · `/live` · `/api-docs.json` | Probes / Swagger |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant SG as SendGrid
    participant MS as bo-sky-emailevents
    participant DB as almacenamiento

    Note over SG: se envía un correo (por marketing/communication)
    SG->>MS: POST /sendgrid/trackEvent (event: open/click/bounce)
    MS->>DB: Registra/normaliza el evento (dataAccess)
    MS-->>SG: 200 OK
```

---

## Notas especiales

- **Corrige el doc previo**: no es un "gateway CRM" genérico; su función concreta es **recibir el webhook de eventos de SendGrid** y trackearlos.
- **Idempotencia/volumen**: los webhooks de SendGrid pueden llegar en lote y repetidos — verificar manejo.
- Complementa el envío (`marketing-cloud-il`/`communication-bl`) con el **tracking de resultados**.
