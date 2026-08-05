# send-receipt-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **envío de comprobantes/recibos** de la reserva. Recupera la
reserva en Sabre (con manejo de sesión) y genera/envía el recibo al pasajero. Es el
backend que usan chatbot y flujos de comprobante para mandar el receipt.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `chatbot-bl`, `document-manager-retrieve`, flujos de comprobante (HTTP `v1/receipt/send`)
- **Llamo a**: Sabre (`session-sabre.client`, `get-reservation`), `send-receipt.client`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `traceOther` (trazas)
- Integración: Sabre (sesión + retrieve reservation)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-receipt` | `POST v1/receipt/send` | Recupera la reserva (Sabre) y envía el recibo |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/receipt/send` | Enviar recibo/comprobante |

---

## Dependencias externas

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Sabre | `session-sabre.client`, `get-reservation`, `end-transaction` | Recupera la reserva |
| Send receipt | `send-receipt.client` | Envío del recibo |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CB as chatbot-bl / document-manager-retrieve
    participant SR as send-receipt-ms
    participant SAB as Sabre

    CB->>SR: POST /v1/receipt/send (PNR)
    SR->>SAB: sesión + get-reservation
    SR->>SR: genera y envía el recibo
    SR-->>CB: confirmación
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

- Backend de comprobantes de `chatbot-bl` (`/chatbot/v1/receipt/send`) y `document-manager-retrieve`.
- Gestiona la **sesión Sabre** explícitamente (session + end-transaction).
