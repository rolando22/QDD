# business-login
> Versión: 2.0.0 | Última actualización: 07-07-2026

Servicio de **autenticación del portal corporativo** (Business/B2B). Maneja el
login de los usuarios de empresa (con OTP/MFA y captcha enterprise), la
administración de credenciales (recuperación/cambio de contraseña, confirmación de
email), la firma de tokens de sesión (individual y de grupo), y la creación/estado
de usuarios corporativos. Es la puerta de identidad del canal B2B.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portal corporativo, `public-market-user-auth`, `business-users`
- **Llamo a**: `business-users`, `business-branchoffices`, `business-management`, `business-mfa`, `corporate-publisher-ms`, `notification`, Firebase Realtime DB, reCAPTCHA Enterprise

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `business_users_db_qa`, colecciones `users`, `profiles`
- Auth: `@skyairline/lib-auth`, `@nestjs/passport`, `@nestjs/jwt` + Firebase + reCAPTCHA Enterprise
- HTTP client: `@nestjs/axios` (+ `axios-retry`)
- Puerto contenedor: 3000

---

## Use Cases (27 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Login / OTP | `validate-user`, `get-otp-token`, `resend-otp`, `verify-otp`, `verify-token-captcha` |
| Tokens | `sign-user-token`, `sign-user-token-v2`, `sign-group-user-token`, `group-token`, `generate-redirect-token`, `get-profile-token`, `get-firebase-token-by-id` |
| Usuarios | `create-user`, `user-creation-manager`, `user-sky-in-creation-manager`, `confirm-user`, `update-user-state`, `assign-branchoffice-user`, `validation-user-email-domain` |
| Password | `password-recovery`, `recover-with-old-password`, `update-password`, `get-user-by-recovery-token` |
| Admin clientes | `get-admin-users`, `admin-clients-password-recovery`, `admin-clients-confirmation-mail` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v2/auth` | `POST login`, `POST resend-otp`, `POST verify-otp` |
| `/data` | `POST login` |
| `/internal/data` | `POST login` |
| `/admin` | `POST /users/password/recovery`, `POST /users/email-confirmation`, `POST /:userId/branch-office` |

---

## Base de datos MongoDB

DB QA: `business_users_db_qa`

| Colección | Contenido |
|-----------|-----------|
| `users` | Usuarios corporativos |
| `profiles` | Perfiles/roles |

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `business-users` | `http://business-users-auto-deploy...:3000` | Datos de usuario |
| `corporate-publisher-ms` | `http://corporate-publisher-ms-auto-deploy...:3000/v1` | Publicación corporativa |
| `business-branchoffices` / `business-management` / `business-mfa` | (clients) | Sucursales / gestión / MFA |
| Firebase Realtime DB | (config) | Tokens de sesión |
| reCAPTCHA Enterprise | `recaptcha-enterprise.gateway` | Anti-bot en login |

---

## Flujo principal (login con OTP)

```mermaid
sequenceDiagram
    participant FE as Portal corporativo
    participant BL as business-login
    participant BU as business-users
    participant MFA as business-mfa
    participant FB as Firebase

    FE->>BL: POST /v2/auth/login (+captcha)
    BL->>BU: valida usuario/empresa
    BL->>MFA: genera OTP
    FE->>BL: POST /v2/auth/verify-otp
    BL->>FB: firma token de sesión
    BL-->>FE: token + perfil
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/business-login.yml`

---

## Notas especiales

- Soporta **tokens de grupo** (`sign-group-user-token`) para cuentas corporativas con múltiples usuarios.
- Complementa a `business-users` (datos) y `public-market-user-auth` (mercado público comparte parte de este flujo).
