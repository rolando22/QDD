# document-manager-publisher
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de gestión de documentos**. Recibe la solicitud de crear un
documento (o el error de creación) desde booking-management y publica el evento para que el
pipeline de documentos lo procese. Es el "lado publisher" de la mensajería de documentos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `booking-management` (HTTP `v1/create-document`, `v1/error-create-document`)
- **Publico** / **Llamo a**: `document-manager`

---

## Stack
- Node.js + NestJS · RabbitMQ (publisher) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `document-manager` | Publica la creación del documento |
| `error-document-manager` | Publica el error de creación |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/create-document` | Solicitar creación |
| `POST` | `/v1/error-create-document` | Reportar error |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Publisher del pipeline de documentos; par con `document-manager-subscriber`. Origen: `booking-management`.
