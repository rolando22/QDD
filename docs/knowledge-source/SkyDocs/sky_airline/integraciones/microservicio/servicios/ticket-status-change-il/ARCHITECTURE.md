# ticket-status-change-il
> Versión: 1.0.0 | Última actualización: 07-07-2026

Capa de integración para **cambiar el estado de los cupones/tickets en Sabre**.
Ejecuta el cambio de estado de los VCR (Virtual Coupon Record) de un ticket contra
Sabre vía SOAP, gestionando la sesión Sabre. Se usa típicamente en devoluciones/
cancelaciones donde hay que marcar los cupones (ej: a REFUNDED/VOID).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de devolución/cancelación de tickets (HTTP `/v1/ticket/status-change/execute`)
- **Llamo a**: Sabre (SOAP — cambio de estado de VCR) con manejo de sesión (`session-manager.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (declarado)
- Integración: Sabre (SOAP/XML — VCR display / change status)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `change-coupons-status` | `POST /v1/ticket/status-change/execute` | Cambia el estado de los cupones/VCR del ticket en Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket/status-change/execute` | Ejecutar cambio de estado de cupones |

---

## Dependencias externas (SOAP)

| Servicio | Cliente | Operaciones |
|----------|---------|-------------|
| Sabre | `sabre.client` + `session-manager.client` | `get-ticket`, `vcr-display`, `change-vcr-status`, `change-context` (SOAP, con headers de sesión) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FL as Flujo de devolución/cancelación
    participant IL as ticket-status-change-il
    participant SM as session-manager (Sabre)
    participant SAB as Sabre (SOAP)

    FL->>IL: POST /v1/ticket/status-change/execute
    IL->>SM: obtiene/asegura sesión Sabre
    IL->>SAB: vcr-display (estado actual)
    IL->>SAB: change-vcr-status (nuevo estado)
    SAB-->>IL: confirmación
    IL-->>FL: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/ticket-status-change-il.yml`

---

## Notas especiales

- **IL = Integration Layer**: aísla la operación SOAP de cambio de estado de VCR en Sabre.
- Relacionado con `sabre-session-manager-client` para el manejo de sesión Sabre.
