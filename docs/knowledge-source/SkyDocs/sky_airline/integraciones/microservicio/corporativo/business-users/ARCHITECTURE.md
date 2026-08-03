# business-users
> Versión: 2.0.0 | Última actualización: 07-07-2026

Servicio de **usuarios y perfiles del portal corporativo** (Business/B2B) de Sky.
Gestiona los usuarios de las empresas cliente y sus sucursales (branch offices):
alta de perfiles, roles/administradores, activación/desactivación, datos de
usuario y reportes de estado del portal. Es la fuente de verdad de la identidad
de los usuarios del canal corporativo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portal corporativo / backoffice B2B (HTTP)
- **Llamo a**: `business-branchoffices`, `business-login`, `business-mfa` (HTTP)
- **Deploy hermano**: `business-users-subscriber` (config `business-users-subscriber.yml`) atiende la parte de mensajería RabbitMQ (`corporate` vhost) y auditoría (`corporate-audit-ms`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `users`, `profiles`
- Auth: `@skyairline/lib-auth`, `@nestjs/passport`, `@nestjs/jwt`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases (13 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `create-profile` / `get-profile` / `update-profile` / `get-profile-internal` | Gestión de perfiles |
| `get-users` / `update-users` / `update-internal-users` | Gestión de usuarios |
| `deactivate-user` | Baja/desactivación de usuario |
| `update-admin-branchoffice` / `get-branchoffices` | Administradores y sucursales |
| `get-user-data` | Datos del usuario |
| `get-report-user` / `get-internal-report-user` | Reportes de estado del portal |

---

## HTTP API

| Método | Endpoint | Controller | Descripción |
|--------|----------|-----------|-------------|
| `GET`  | `/profiles` · `/profiles/:userId` | profile | Listar / obtener perfiles |
| `POST` | `/profile` | profile | Crear perfil |
| `PATCH`| `/my-profile` | profile | Actualizar perfil propio |
| `PATCH`| `/internal/users` | internal-users | Actualizar usuarios internos |
| `GET`  | `/state-portal/report/user` · `/internal-state-portal/report/user` | state-portal | Reportes de estado |
| `GET`  | `/user/branchoffices/main-data` · `/user/data` | user | Datos de sucursales / usuario |
| `GET`  | `/users` | users | Listar usuarios |
| `PATCH`| `/users` · `/users/admins` · `/users/:userId/deactivate` | users | Actualizar / admins / desactivar |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `users` | Usuarios del portal corporativo |
| `profiles` | Perfiles (roles/permisos) asociados |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `business-branchoffices` | `business-branchoffices.client` | Datos de sucursales |
| `business-login` | `business-login.client` | Autenticación corporativa |
| `business-mfa` | `business-mfa.client` | Segundo factor (MFA) |
| `corporate-audit-ms` | (subscriber) | Auditoría (vía deploy hermano) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Portal corporativo
    participant BU as business-users
    participant BR as business-branchoffices
    participant DB as MongoDB (users/profiles)

    BO->>BU: POST /profile (alta usuario empresa)
    BU->>BR: valida sucursal
    BU->>DB: crea user + profile
    BO->>BU: PATCH /users/:userId/deactivate
    BU->>DB: desactiva usuario
    BU-->>BO: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/business-users*.yml`
