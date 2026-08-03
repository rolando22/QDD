# chatbot-bl
> Versión: 3.6.1 | Última actualización: 07-07-2026

Capa de negocio (BFF) del **chatbot de atención al cliente** de Sky. Agrega y
expone al chatbot las operaciones que el pasajero necesita durante una
conversación: buscar reservas y órdenes, consultar casos de Salesforce, buscar
vuelos para cambio (exchange), enviar comprobantes de pago por email, validar
identidad con OTP y resolver feature flags. Orquesta múltiples microservicios
detrás de una API simple para el bot.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el chatbot / frontend de atención (HTTP)
- **Llamo a**: `exchange-bl`, `reservation-order` / `reservation-order-retrieve`, `pnr-information-init`, `brand-products`, `send-receipt-ms`, `servicios-ticket-management-bl`, `mfa-core` (todos HTTP)
- **Integra**: Salesforce (casos + attachments en GCS)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `chatbot_qa_db`, colección `featureFlags`
- Auth: `@skyairline/lib-auth` (`@Scopes`)
- HTTP client: `@nestjs/axios`
- Almacenamiento: GCS (`salesforces-attachments-qa`)
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `AirSearchInteractor` | `POST exchange/v1/air/search` | Busca vuelos para cambio vía `exchange-bl` |
| `ReservationInteractor` | `GET v1/reservation` | Recupera la reserva/PNR |
| `OrderInteractor` | `GET v1/orders/manager` | Consulta órdenes |
| `SearchSalesforceCasesInteractor` | `GET v1/cases` | Busca casos en Salesforce |
| `GetAllFeatureFlagsInteractor` | `GET v1/feature-flags` | Devuelve feature flags del chatbot |
| `SendOtpInteractor` | `POST email/otp/send` + `validate` | Envía y valida OTP por email (vía `mfa-core`) |
| `SendPaymentReceiptInteractor` / `SendPaymentReceiptPnrInteractor` | `POST chatbot/v1(v2)/receipt/send` | Genera y envía comprobante de pago |

---

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/exchange/v1/air/search` | — | Buscar vuelos para cambio |
| `GET`  | `/v1/reservation` | `read:reservation` | Recuperar reserva |
| `GET`  | `/v1/orders/manager` | — | Consultar órdenes |
| `GET`  | `/v1/cases` | — | Casos de Salesforce |
| `GET`  | `/v1/feature-flags` | — | Feature flags |
| `POST` | `/email/otp/send` | — | Enviar OTP por email |
| `POST` | `/email/otp/validate` | — | Validar OTP |
| `POST` | `/chatbot/v1/receipt/send` | — | Enviar comprobante (v1) |
| `POST` | `/chatbot/v2/receipt/send` | — | Enviar comprobante (v2) |

---

## Base de datos MongoDB

DB QA: `chatbot_qa_db`

| Colección | Contenido |
|-----------|-----------|
| `featureFlags` | Flags de comportamiento del chatbot (fuente para `GET v1/feature-flags`) |

---

## Dependencias externas (HTTP)

| Servicio | Config / endpoint | Cuándo lo llama |
|----------|-------------------|-----------------|
| `exchange-bl` | `http://exchange-bl-auto-deploy...:3000` → `/exchange/v1/air/search` | Búsqueda de vuelos para cambio |
| `reservation-order` / `reservation-order-retrieve` | — | Recuperar reservas y órdenes |
| `pnr-information-init` | — | Datos del PNR |
| `brand-products` | — | Productos/ramas tarifarias |
| `send-receipt-ms` | `/v1/get-document-and-send-receipt` | Generar y enviar comprobante |
| `servicios-ticket-management-bl` | — | Gestión de tickets |
| `mfa-core` | — | OTP / validación de identidad |
| Salesforce (attachments) | bucket GCS `salesforces-attachments-qa` | Casos y adjuntos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BOT as Chatbot
    participant CB as chatbot-bl
    participant MFA as mfa-core
    participant RES as reservation-order
    participant RCP as send-receipt-ms

    BOT->>CB: POST /email/otp/send
    CB->>MFA: genera OTP
    BOT->>CB: POST /email/otp/validate
    CB->>MFA: valida OTP
    BOT->>CB: GET /v1/reservation
    CB->>RES: recupera reserva
    BOT->>CB: POST /chatbot/v2/receipt/send
    CB->>RCP: genera y envía comprobante
    CB-->>BOT: confirmación
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/chatbot-bl.yml`
