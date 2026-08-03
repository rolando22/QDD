# servicios-ticket-mapping-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **mapeo de tickets**. Transforma/normaliza el ticket (caso de
atención) al formato que espera Salesforce y el resto del pipeline, resolviendo
adjuntos (GCS) e id de devolución. Es el paso intermedio entre publicar un ticket y
crearlo en Salesforce.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `servicios-ticket-publisher-bl`, `servicemanagement-ms` (HTTP `v1/ticket/mapping`)
- **Llamo a**: `servicios-ticket-management` (ms), `servicios-refundid-generator`, GCS (adjuntos)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Almacenamiento: GCS (`attachment-storage-bucket`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `ticket-mapping` | `POST v1/ticket/mapping` | Mapea/normaliza el ticket al formato Salesforce |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket/mapping` | Mapear ticket |

---

## Dependencias externas

| Servicio | Uso |
|----------|-----|
| `servicios-ticket-management` (ms) | Integración de tickets |
| `servicios-refundid-generator` | Id de devolución |
| GCS | Adjuntos |

---

## Flujo principal

```
1. publisher/servicemanagement → POST /v1/ticket/mapping
2. ticket-mapping → normaliza (resuelve refund-id + adjuntos)
3. delega en servicios-ticket-management (Salesforce)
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

- Eslabón intermedio del **pipeline de tickets** (publisher → **mapping** → salesforce). Consumido también por `servicemanagement-ms` (Keepcon/HubSpot).
