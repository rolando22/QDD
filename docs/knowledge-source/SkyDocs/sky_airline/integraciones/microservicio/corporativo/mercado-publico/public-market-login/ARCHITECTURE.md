# public-market-login
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **login del Mercado Público**. Autentica a los usuarios del canal
estatal: valida credenciales, firma el token de sesión (Firebase), gestiona la
creación/confirmación de usuarios y el estado. Es la puerta de identidad del canal —
convive con `public-market-user-auth` (documentado antes).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends del mercado público (HTTP `auth/login`, `data/login`)
- **Llamo a**: `business-users`, `business-branchoffices`, Firebase Realtime DB, notification

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `users`
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt` + Firebase
- Puerto contenedor: 3000

---

## Use Cases (13 interactors — selección)

| Interactor | Descripción |
|-----------|-------------|
| `validate-user` / `sign-user-token` / `get-profile-token` | Login y token |
| `user-creation-manager` / `confirm-user` / `update-user-state` | Ciclo de usuario |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/auth` | `POST login` |
| `/data` | `POST login` |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `business-users` / `business-branchoffices` | Datos de usuario/sucursal |
| Firebase Realtime DB | Token de sesión |
| notification | Emails |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Frontend Mercado Público
    participant PL as public-market-login
    participant BU as business-users
    participant FB as Firebase

    FE->>PL: POST /auth/login
    PL->>BU: valida usuario/empresa
    PL->>FB: firma token
    PL-->>FE: token + perfil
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

- Login específico del mercado público; **solapa** con `public-market-user-auth` (documentado) — verificar con el equipo cuál es el vigente. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
