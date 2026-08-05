# wallet-kount-ms
> Versión: 1.8.0 | Última actualización: 01-05-2026

Servicio de prevención de fraude que concentra las integraciones de SKY con Kount. Atiende dos familias de riesgo: validación de login/MFA de usuarios y evaluación antifraude de pagos antes o después del cobro. Persiste cada request/response relevante para trazabilidad operativa y permite alternar la revisión de pagos entre Kount RIS v1 y Payments Fraud API v2.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `sky-ms-wallet` (HTTP `POST /kount/check-fraud`, `POST /kount/send-feedback` cuando `IS_KOUNT_ENABLE` / `IS_KOUNT_SEND_FEEDBACK` y `kount_active` lo habilitan)
- **Llamo a**: Kount Control API (HTTP login/MFA/trusted-device), Kount RIS v1 (HTTP form-urlencoded), Kount Payments Fraud API v2 (HTTP JSON + OAuth)
- **Downstream de mí**: Kount externo, MongoDB Atlas `wallet-kount-qa`
- **Upstream mío**: Wallet checkout y settle flows que envían decisiones de pago para prevención o feedback antifraude

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB Atlas vía Mongoose 8.7.0
- HTTP: `@nestjs/axios` + Axios 1.3.1
- Auth: `@skyairline/lib-auth` `AuthCloudGuard` global
- Config: `@skyairline/lib-microservice-core` + `configuration-qa-k8s/wallet-kount-ms.yml`
- Puerto local: `3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `RiskCheckKountInteractor` | `POST /kount/risk/check` | Registra un login exitoso ante Kount Control, solicita decisión de riesgo y devuelve `decision`, `mfaId` y `trustState` si Kount exige MFA o reconoce dispositivo. |
| `RiskStatusKountInteractor` | `POST /kount/risk/status` | Consulta el estado de un desafío MFA en Kount Control usando `mfaId`. |
| `RiskTrustKountInteractor` | `POST /kount/risk/trust-device` | Recupera el request original por `sessionId`, envía a Kount el nuevo estado de confianza del dispositivo y actualiza Mongo. |
| `RiskFailedAttempKountInteractor` | `POST /kount/risk/check-failed-attemp` | Notifica a Kount Control un intento fallido de login para alimentar el perfil de riesgo. |
| `CheckFraudKountInteractor` | `POST /kount/check-fraud` o fallback del orquestador | Construye payload RIS v1 con pago, vuelo, pasajeros, vouchers/travelbank y UDFs; guarda request/response en `KountCommand`. |
| `CheckFraudKountV2Interactor` | `POST /kount/check-fraud-v2` cuando `KOUNT_API_VERSION=v2` | Transforma el contrato legacy al formato Kount Payments Fraud API v2, obtiene token OAuth v2, guarda respuesta y la mapea al formato legacy esperado por Wallet. |
| `CheckFraudKountOrchestrator` | `POST /kount/check-fraud-v2` | Decide si usar v1 o v2 por configuración; si v2 falla por conexión, timeout o autenticación intenta fallback a v1. |
| `SendFeedBackKountInteractor` | `POST /kount/send-feedback` | Busca el check-fraud previo por sesión/PNR y envía a Kount RIS la autorización final (`A` o `D`) con el transaction id devuelto por Kount. |

---

## HTTP API

**Base path**: `/kount`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/kount/risk/check` | `AuthCloudGuard` global | Evalúa riesgo de login/MFA en Kount Control. Payload principal: `{ sessionId, userIp, loginUrl, userEmail, homemarket, userPassword? }`. |
| `POST` | `/kount/risk/status` | `AuthCloudGuard` global | Consulta estado de MFA por `{ mfaId }`. |
| `POST` | `/kount/risk/trust-device` | `AuthCloudGuard` global | Marca un dispositivo como `TRUSTED`, `BANNED` o `UNASSIGNED` para una sesión ya registrada. |
| `POST` | `/kount/risk/check-failed-attemp` | `AuthCloudGuard` global | Reporta un login fallido a Kount Control. |
| `POST` | `/kount/check-fraud` | `AuthCloudGuard` global | Ejecuta revisión de pago en Kount RIS v1. Devuelve `APPROVED` o `REJECT` según `AUTO`. |
| `POST` | `/kount/check-fraud-v2` | `AuthCloudGuard` global | Endpoint orquestador: usa v2 si `KOUNT_API_VERSION` está en `v2/2/2.0`; si no, usa RIS v1. |
| `GET` | `/kount/api-version` | `AuthCloudGuard` global | Expone la versión activa (`v1` o `v2`) y flags derivados. |
| `POST` | `/kount/send-feedback` | `AuthCloudGuard` global | Actualiza en Kount el resultado final del pago con `{ idSession, orderNumber, authorizationStatus, token? }`. |

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|------------------|
| `KountCommand` | `_id`, `type`, `sessionId`, `pnr`, `paymentId`, `homeMarket`, `channel`, `request`, `response`, timestamps | `type`: `check-fraud`, `send-feedback`; respuestas v1 incluyen `AUTO`, `SCOR`, `TRAN`, `SESS`; respuestas v2 se guardan con `api_version: v2.0`. |
| `KountControl` | `_id`, `sessionId`, `email`, `type`, `request`, `response`, `trustDeviceState`, timestamps | `type`: `login-success`, `login-failed`; `trustDeviceState`: `TRUSTED`, `BANNED`, `UNASSIGNED` cuando se actualiza dispositivo. |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Kount Control OAuth | `KOUNT_CONTROL_OAUTH_URL` | `https://login.kount.com/oauth2/ausdppkujzCPQuIrY357/v1/token?grant_type=client_credentials&scope=k1_integration_api` | Antes de login risk, failed attempt, MFA status y trust-device. |
| Kount Control API | `KOUNT_CONTROL_URL` | `https://api-sandbox.kount.com` | `POST /login`, `POST /events`, `GET /secure-mfa/status/:mfaId`, `POST /trusted-device`. |
| Kount RIS v1 | `KOUNT_RISK_URL` | `https://risk.test.kount.net` | `POST` form-urlencoded para `check-fraud` y `send-feedback`. |
| Kount Payments Fraud API v2 | `KOUNT_V2_API_URL` | `https://api-sandbox.kount.com` | `POST /payments.fraud.events`; `sendFeedbackV2()` existe en cliente pero no está cableado desde un interactor. |
| Kount v2 OAuth | `KOUNT_V2_AUTH_URL` | `https://login.kount.com/oauth2/ausdppkujzCPQuIrY357/v1/token` | Token client-credentials para Payments Fraud API v2 con cache en memoria. |

---

## Feature Flags

| Flag | Sistema | Efecto cuando está ON |
|------|---------|----------------------|
| `KOUNT_API_VERSION=v2` | Config Server / YAML | `POST /kount/check-fraud-v2` usa Payments Fraud API v2 y fallback a RIS v1 solo ante conexión, timeout o autenticación. |
| `KOUNT_API_VERSION=v1` o ausente | Config Server / default local | `POST /kount/check-fraud-v2` deriva a RIS v1. |

---

## Variables de entorno relevantes

```text
MONGO_URI                         # Mongo Atlas wallet-kount-qa
KOUNT_API_VERSION                 # selector v1/v2 para fraude de pagos
KOUNT_V2_API_URL                  # Payments Fraud API v2
KOUNT_V2_AUTH_URL                 # OAuth v2
KOUNT_V2_CLIENT_ID                # credencial OAuth v2
KOUNT_V2_CLIENT_SECRET            # secreto OAuth v2
KOUNT_CONTROL_URL                 # Control API login/MFA
KOUNT_CONTROL_OAUTH_URL           # OAuth Control API
KOUNT_CONTROL_OAUTH_API_KEY       # Basic auth Control API
KOUNT_CONTROL_ID                  # merchant/client id Control API
KOUNT_RISK_URL                    # RIS v1 endpoint
KOUNT_RISK_VERSION                # versión RIS
KOUNT_RISK_ID                     # merchant id RIS
KOUNT_RISK_API_KEY                # API key RIS
httpClient.timeout                # timeout HTTP, QA 30000
httpClient.maxRedirects           # redirects HTTP, QA 1
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as sky-ms-wallet
    participant WKM as wallet-kount-ms
    participant DB as Mongo KountCommand
    participant KV2 as Kount Payments Fraud API v2
    participant RIS as Kount RIS v1

    WAL->>WKM: POST /kount/check-fraud-v2 (pago, pasajeros, vuelo, billing)
    WKM->>WKM: Lee KOUNT_API_VERSION
    alt v2 activo
        WKM->>KV2: OAuth client_credentials
        KV2-->>WKM: access_token
        WKM->>KV2: POST /payments.fraud.events
        KV2-->>WKM: decision, risk_score, transaction_id
        WKM->>DB: Guarda request legacy + response v2
        WKM-->>WAL: Formato legacy { AUTO, SCOR, TRAN, status }
    else v1 activo o fallback permitido
        WKM->>DB: Guarda request RIS
        WKM->>RIS: POST form-urlencoded RIS
        RIS-->>WKM: AUTO, SCOR, TRAN, SESS
        WKM->>DB: Actualiza response RIS
        WKM-->>WAL: { status: APPROVED|REJECT, score, transaction }
    end
    WAL->>WKM: POST /kount/send-feedback (A/D)
    WKM->>DB: Busca check-fraud por sessionId/PNR
    WKM->>RIS: POST feedback RIS con TRAN original
    RIS-->>WKM: confirmación RIS
```

### Flujo login/MFA

```mermaid
sequenceDiagram
    participant FE as Cliente autenticado
    participant WKM as wallet-kount-ms
    participant DB as Mongo KountControl
    participant KC as Kount Control API

    FE->>WKM: POST /kount/risk/check
    WKM->>DB: Guarda login-success con user/ip/session
    WKM->>KC: OAuth + POST /login
    KC-->>WKM: decision, mfaId?, trustState?
    WKM->>DB: Actualiza response
    WKM-->>FE: status + mfaId/trustState
    FE->>WKM: POST /kount/risk/status
    WKM->>KC: GET /secure-mfa/status/:mfaId
    KC-->>WKM: mfaStatus
    FE->>WKM: POST /kount/risk/trust-device
    WKM->>DB: Busca sesión y actualiza trustDeviceState
    WKM->>KC: POST /trusted-device
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `configuration-qa-k8s/wallet-kount-ms.yml`. El `README.md` actual todavía es el template inicial de GitLab, no contiene setup funcional del dominio.

---

## Notas especiales

- El repo importó `@nestjs/microservices` y el detector encuentra `kafkajs`, pero el código bajo `src/microservice` no tiene subscribers/producers Kafka ni RabbitMQ. La integración real observada es HTTP + Mongo.
- `sendFeedbackV2()` existe en `KountClient`, pero el flujo público de feedback sigue usando RIS v1 (`sendFeedBack`) aunque el check-fraud activo sea v2.
- El endpoint `POST /kount/check-fraud-v2` no significa "forzar v2": es un orquestador y puede ejecutar RIS v1 si `KOUNT_API_VERSION` no está en v2.
- La ruta GitLab local del remote apunta a `pci/wallet-kount-ms`; el README template todavía muestra un ejemplo viejo con `mdp/wallet-kount-ms`.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El YAML QA contiene secretos productivos o reutilizables en claro: Mongo URI con usuario/password, OAuth client secret, Basic auth y API keys Kount. | `configuration-qa-k8s/wallet-kount-ms.yml:11`, `:20-36` | Mover secretos a Secret Manager/K8s Secrets y dejar referencias no sensibles en config. |
| Media | `RiskCheckKountInteractor` fuerza `userAuthenticationStatus: 'true'` y deja URLs MFA de success/expired/error vacías/comentadas; Kount recibe menos contexto de navegación del esperado. | `src/microservice/application-core/kount/use-cases/risk-check-kount.interactor.ts:42-52` | Configurar targets por homemarket y usar estado real de autenticación si el caller lo conoce. |
| Media | `SendFeedBackKountInteractor` loguea payload completo y documento Mongo encontrado, potencialmente incluyendo email, token, PNR y datos de pago. | `src/microservice/application-core/kount/use-cases/send-feedback-kount.interactor.ts:24-41` | Enmascarar PII/tokens o registrar solo ids técnicos y estado. |
