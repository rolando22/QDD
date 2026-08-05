# sky-login-bff
> Versión: 1.20.0 | Última actualización: 07-07-2026

**BFF de login/identidad** de Sky. Es el orquestador de autenticación y ciclo de
vida de la cuenta del pasajero: registro (email y proveedores externos/social),
autenticación, refresh token, recuperación y cambio de contraseña, login link
(passwordless), verificación de token/captcha, evaluación de riesgo/fraude y
borrado de cuentas (individual, masivo y desde backoffice). Integra Firebase Auth
y coordina múltiples microservicios de wallet, loyalty y notificación.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portales/app (login/registro), backoffice (borrado de usuarios), jobs internos
- **Llamo a**: Firebase Auth, `loyalty-ms`, `account-external-registration`, `notification-ms`, `kount-ms` (fraude), `wallet-compensation-ms`, `wallet-travelbank-ms`, `wallet-skycash-ms`, `client-superprofile-ms`, `profile-integration-ms`, `register-communication-bl`, `security-token-google` (captcha), ShortLink
- **Publico** (RabbitMQ): eventos con routingKey `create` (registro / update profile / attach skycash)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `sky-login-qa`
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher)
- Auth externa: Firebase Admin SDK (`FIREBASE_PROJECT_ID: skyairline-s`)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases (32 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Auth | `authenticate`, `generate-refresh-token`, `verifyToken`, `verify-sky-token`, `verifyTokenCaptcha`, `send-login-link` |
| Registro | `register`, `register-v2`, `register-with-external-provider(-v2)`, `register-partner` |
| Password | `recover-password`, `update-password` |
| Cuenta | `find-user-account`, `email-exists`, `update-profile`, `active-inactive`, `add-identifications`, `attach-user-to-skycash-account`, `update-user-loyaltyid`, `bulk-update-loyaltyid` |
| Borrado | `delete-account`, `delete-user(-v2)`, `delete-users`, `delete-user-from-bo`, `internal-user-deletion`, `csvWriter` |
| Riesgo | `risk-check-management`, `risk-failed-management`, `risk-status-management` |
| Otros | `send-notification` |

---

## HTTP API

### Auth (base path `/`)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/authenticate` | Login |
| `POST` | `/register` | Registro |

### `user`
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `PUT`  | `/user/v1/password` · `/user/v1/account` · `/user/profile` | Actualizar password/cuenta/perfil |
| `GET`  | `/user/v1/account` · `/user/v1/users` · `/user/v2/users` | Consultar cuenta/usuarios |
| `DELETE` | `/user` · `/user/back-office` · `/user/v1/job` | Borrado (self / backoffice / job) |

### `internal`
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `DELETE` | `/internal/delete/:loyaltyMemberId` | Borrado por loyalty id |
| `PUT` | `/internal/loyalty-member-id` · `/loyalty-member-id/bulk` | Update loyalty id (individual/bulk) |
| `GET` | `/internal/loyalty-member-id/bulk/:jobId` | Estado del job de bulk update |

---

## RabbitMQ

Publica eventos con **routingKey `create`** desde varios interactors (`register`, `update-profile`, `attach-user-to-skycash-account`) — sincronización de la cuenta hacia otros dominios.

---

## Base de datos MongoDB

DB QA: `sky-login-qa`

| Colección | Contenido |
|-----------|-----------|
| `Users` | Cuentas de usuario |
| `userDeletionBackup` | Backup previo a borrado |
| `DeletedUsersLogs` / `DeletedUsersByJobLogs` | Logs de borrado (individual / por job) |
| `loyaltyIdUpdateJobs` | Jobs de actualización masiva de loyalty id |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| Firebase Auth (`FIREBASE_AUTH_URL`) | Autenticación de identidad |
| `loyalty-ms` / `account-external-registration` | Loyalty / alta externa |
| `notification-ms` (`NOTIFICATIONS_MS_URL`) | Emails/notificaciones |
| `kount-ms` | Riesgo/fraude |
| `wallet-compensation-ms` / `wallet-travelbank-ms` / `wallet-skycash-ms` | Wallet |
| `client-superprofile-ms` / `profile-integration-ms` | Perfil |
| `security-token-google` | Verificación de captcha |
| `register-communication-bl` / ShortLink | Comunicaciones / short links |

---

## Flujo principal (registro)

```mermaid
sequenceDiagram
    participant FE as Portal / app
    participant BFF as sky-login-bff
    participant FB as Firebase Auth
    participant KNT as kount-ms
    participant DB as MongoDB (Users)
    participant BUS as RabbitMQ

    FE->>BFF: POST /register
    BFF->>KNT: risk-check (fraude)
    BFF->>FB: crea identidad
    BFF->>DB: guarda user
    BFF->>BUS: publish routingKey=create (sync cuenta)
    BFF-->>FE: token + cuenta
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sky-login-bff-qa.yml`
