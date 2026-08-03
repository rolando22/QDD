# wallet-accertify-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con Accertify** (plataforma antifraude). Evalúa el
riesgo de fraude de una transacción (`checkFraud`), envía feedback de resultado a
Accertify, y arma/actualiza los documentos de compra que alimentan el modelo de
riesgo. Es una de las defensas antifraude del wallet (junto a Kount).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `accertify/v1/checkFraud`, `sendFeeback`)
- **Llamo a**: Accertify (`Accertify.client`)
- **Relacionado**: `wallet-giftcard-ms` publica `accertifyEmissionFeedback` (feedback de emisión)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `check-fraud` | `POST accertify/v1/checkFraud` | Evalúa el riesgo de fraude de la transacción |
| `accertifyFeedback` | `POST accertify/v1/sendFeeback` (sic) | Envía feedback del resultado a Accertify |
| `create-purchase-doc` / `create-update-doc` | (interno) | Arma/actualiza el documento de compra para el modelo de riesgo |

---

## HTTP API

**Base path**: `/accertify`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/accertify/v1/checkFraud` | Chequeo de fraude |
| `POST` | `/accertify/v1/sendFeeback` | Enviar feedback (typo: "Feeback") |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Accertify | `Accertify.client` | Evaluación de riesgo + feedback |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet
    participant AC as wallet-accertify-ms
    participant A as Accertify

    CO->>AC: POST /accertify/v1/checkFraud
    AC->>AC: create-purchase-doc
    AC->>A: evalúa riesgo de fraude
    A-->>CO: decisión (aprobar/revisar/rechazar)
    CO->>AC: POST /accertify/v1/sendFeeback (resultado real)
    AC->>A: feedback para el modelo
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-accertify-ms.yml`

---

## Notas especiales

- **Antifraude**: complementa a Kount (`wallet-kount-ms`) — Sky usa varias señales de riesgo.
- El endpoint tiene un typo consolidado: `sendFeeback` (por "sendFeedback").
