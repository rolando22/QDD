# public-market-user-auth
> Versión: 1.2.6 | Última actualización: 07-07-2026

Servicio de **autenticación de usuarios del Mercado Público** (canal corporativo/
licitaciones públicas de Sky). Gestiona login (público, interno y privado),
recuperación y cambio de contraseña, confirmación de email, tokens de sesión
(Firebase), y la sincronización de empresas y sucursales (branch offices) del
mercado público. Es la puerta de identidad del canal de compras estatales.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends del mercado público (`app-public-market-*`, `public-market-*`)
- **Llamo a**: `business-users`, `business-login`, `business-branchoffices`, `business-management`, `corporate-publisher-ms`, `public-market-audits`, Firebase Realtime Database
- **DB compartida**: `public_market_management_qa_db`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `public_market_management_qa_db`
- Auth: `@skyairline/lib-auth`, `@nestjs/passport`, `@nestjs/jwt` + Firebase
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases (22 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Login / token | `validate-user`, `validate-user-by-id`, `sign-user-token`, `sign-user-token-v2`, `get-firebase-token-by-id`, `get-profile-token` |
| Password | `password-recovery`, `update-password`, `recover-with-old-password`, `get-user-by-recovery-token` |
| Usuarios | `create-user`, `user-creation-manager`, `confirm-user`, `update-user-state`, `get-user-data`, `get-user-by-id-sub`, `get-profile` |
| Empresas / sucursales | `validate-business`, `sync-business`, `get-branchoffices`, `manage-branch-office`, `fix-branch-office` |

---

## HTTP API

### `auth`
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/auth/login` · `/auth/internal-login` · `/auth/private-login` | Login (público/interno/privado) |
| `POST` | `/auth/password/recovery` · `PATCH /auth/password/recovery` | Recuperación de contraseña |
| `PATCH`| `/auth/password` | Cambio de contraseña |
| `POST` | `/auth/firebase` | Token Firebase |
| `PATCH`| `/auth/data` | Actualizar datos |
| `POST` | `/auth/email-confirmation` | Confirmar email |

### `data` / `profile`
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/data/login` | Login por data |
| `GET`  | `/profile/branchoffices/main-data` · `/profile/data` · `/profile/token` | Perfil, sucursales, token |

---

## Base de datos MongoDB

DB QA: `public_market_management_qa_db`

| Colección | Contenido |
|-----------|-----------|
| `pm_branchoffices` | Sucursales del mercado público |
| `profiles` | Perfiles de usuario de empresa |

---

## Dependencias externas (HTTP)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `business-users` | `http://business-users-auto-deploy...:3000` | Usuarios corporativos |
| `business-login` | `http://business-login-auto-deploy...:3000` | Login corporativo |
| `business-management` | `http://business-management-auto-deploy...:3000` | Gestión de empresas |
| `corporate-publisher-ms` | `http://corporate-publisher-ms-auto-deploy...:3000/v1` | Publicación corporativa |
| `business-branchoffices` / `public-market-audits` | (clients) | Sucursales / auditoría |
| Firebase Realtime Database | (config) | Tokens de sesión |

---

## Flujo principal (login)

```mermaid
sequenceDiagram
    participant FE as Frontend Mercado Público
    participant PM as public-market-user-auth
    participant BU as business-users / business-login
    participant FB as Firebase
    participant DB as MongoDB (public_market_management_qa_db)

    FE->>PM: POST /auth/login
    PM->>BU: valida usuario/empresa
    PM->>DB: valida branchoffice/profile
    PM->>FB: firma token de sesión
    PM-->>FE: token + perfil
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/public-market-user-auth.yml`
