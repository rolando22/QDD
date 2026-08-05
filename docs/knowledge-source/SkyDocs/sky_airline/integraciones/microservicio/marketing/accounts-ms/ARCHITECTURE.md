# accounts-ms
> Versión: 1.4.0 | Última actualización: 07-07-2026

Servicio central de **cuentas de cliente** de Sky. Registra usuarios, valida
disponibilidad de email y documento, gestiona verificación de email y recuperación
de contraseña, y ejecuta la evaluación de riesgo/fraude de la cuenta. Es la fuente
de verdad de la identidad del pasajero y el disparador del alta loyalty.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portal/registro (HTTP), `sky-login-bff`
- **Llamo a**: `account-external-registration-bl`, `notification-ms`, `wallet-kount-ms` (fraude), `register-communication-bl`, Firebase
- **Publico** (RabbitMQ): `LYT-AccountManagement` / `AccountManagement.accountCreation` → dispara alta loyalty
- Ver [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `user_accounts_qa_db`, colecciones `accounts`, `errors`
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher `rabbit.emiter`)
- Auth: `@skyairline/lib-auth` (`@Scopes`), `@nestjs/jwt`, `bcrypt`, Firebase (`firebase.sdk`)
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `register` | `POST account/create` | Registra la cuenta y dispara alta loyalty |
| `find-account` | `GET account` | Cuenta desde el token |
| `find-account-by-external-id-legacy` | `GET account/by-external-id` | Cuenta por id externo (legacy) |
| `email-verified` | `POST account/email-verified` | Marca email verificado |
| `forgot-password` | `POST account/forgot-password` | Recuperación de contraseña |
| `email-availability` / `identity-document-availability` | `GET account/availability/*` | Disponibilidad de email/documento |
| `risk-check-management` / `risk-failed-management` / `risk-status-management` | `risk-management/*` | Antifraude (Kount) |

---

## HTTP API

| Método | Endpoint | Scope |
|--------|----------|-------|
| `POST` | `/account/create` | `create:user-account-account` |
| `GET`  | `/account` · `/account/by-external-id` | `read:user-account-account` |
| `POST` | `/account/email-verified` | `verify:user-account-account` |
| `POST` | `/account/forgot-password` | `update:user-account-account` |
| `GET`  | `/account/availability/email` · `/account/availability/identity-document` | `read:*` |
| `POST` | `/risk-management/v1/risk-check` · `/risk/status` · `/attemp/login` | (fraude) |

---

## RabbitMQ (Publica)

| Exchange | Routing Key | Cuándo |
|----------|-------------|--------|
| `LYT-AccountManagement` (topic) | `AccountManagement.accountCreation` | Al registrar cuenta → dispara `account-external-registration-bl` |

---

## Base de datos MongoDB

DB QA: `user_accounts_qa_db` — colecciones `accounts` (email/status/creationContext/personalAccountInformation/externalId), `errors`.

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `account-external-registration-bl` | Alta de socio loyalty |
| `notification-ms` | Emails de verificación |
| `wallet-kount-ms` | Evaluación de fraude |
| `register-communication-bl` | Comunicaciones de registro |
| Firebase | Login links / passwordless |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Portal
    participant ACC as accounts-ms
    participant KNT as wallet-kount-ms
    participant DB as MongoDB (accounts)
    participant BUS as RabbitMQ
    participant NOT as notification-ms

    FE->>ACC: POST /account/create
    ACC->>KNT: risk-check
    ACC->>DB: guarda cuenta
    ACC->>BUS: AccountManagement.accountCreation
    ACC->>NOT: email de verificación
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/accounts-ms-qa.yml`

---

## Notas especiales

- Subdominio **risk-management** (antifraude Kount) con su propio controller/interactors.
- Verificación de email vía **Firebase**. Ver flujo completo en [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md).
