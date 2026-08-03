# sws-integration-ticket-doc-details
> Versión: 1.2.0 | Última actualización: 07-07-2026

Capa de integración (SWS) para obtener el **detalle del documento de ticket** desde
Sabre vía SOAP. Wrapper fino que consulta los datos del/los ticket(s) emitido(s)
de una reserva (número de documento, cupones, estado) — usado en comprobantes,
devoluciones y validaciones de ticket.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de comprobante/devolución/ticket que necesitan el detalle del documento (HTTP `/v1/ticketing/document`)
- **Llamo a**: Sabre Web Services (SOAP — get ticket details)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Integración: Sabre Web Services (SOAP/XML — builders + security headers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-ticketing-document` | `POST /v1/ticketing/document` | Obtiene el detalle del documento de ticket desde Sabre |

---

## HTTP API

**Base path**: `/v1/ticketing`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticketing/document` | Detalle del documento de ticket |

---

## Integración Sabre (SOAP)

Clientes SOAP (`soap-clients/`): `get-tickets-details.client`, `get-tickets.client`, `soap-client`, `get-ticketing-document.soap-body`, `soap-xml.builder`, `message-header-provider`, `sabre-soap-ws-exception`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant C as Comprobante / devolución / ticket
    participant IL as sws-integration-ticket-doc-details
    participant SAB as Sabre WS

    C->>IL: POST /v1/ticketing/document (PNR/ticket)
    IL->>SAB: get ticket details (SOAP)
    SAB-->>IL: documento(s) + cupones (XML)
    IL-->>C: detalle del ticket parseado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-integration-ticket-doc-details.yml`

---

## Notas especiales

- **IL fino sobre SOAP**: un endpoint, un caso de uso. Parte del set `sws-integration-*` del dominio orden.
- Complementa a `ticket-status-change-il` (cambia estado de cupones) y `document-manager-retrieve` (genera comprobantes).
