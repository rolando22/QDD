# wallet-users-ms
> Versión: 0.0.1 | Última actualización: 07-07-2026

Microservicio de **usuarios del wallet**. Gestiona los datos de los usuarios de la
billetera: consulta/actualización de usuarios, verificación de existencia por
documento, cambio de contraseña, y generación de reportes (incluyendo export CSV).
Es la capa de identidad/datos de usuario dentro del dominio wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de wallet y flujos que operan usuarios (HTTP `users/*`, `user-report/*`)
- **Llamo a**: `sky-login-bff` (`login-bff-ms.client`), `wallet-skycash-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `Users`
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `query-users` / `find-users-account` | Consulta de usuarios |
| `update-user` / `update-users` | Actualización de usuario(s) |
| `exist-document-user` | Verifica si existe un documento |
| `find-users-by-documents` | Busca usuarios por documentos |
| `update-password` | Cambio de contraseña |
| `csv-users` | Export de usuarios a CSV |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/user-report` | `POST v1/update`, `POST v1/query`, `POST v1/csv`, `POST v1/exist-document`, `PUT v1/password` |
| `/users` | `GET v1`, `PUT v1`, `GET v1/documents/:type` |

---

## Base de datos MongoDB

Colección `Users` — usuarios del wallet.

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `sky-login-bff` | `login-bff-ms.client` | Identidad/login |
| `wallet-skycash-ms` | `wallet-skycash-ms.client` | Cuenta SkyCash del usuario |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice wallet
    participant WU as wallet-users-ms
    participant BFF as sky-login-bff
    participant DB as MongoDB (Users)

    BO->>WU: POST /user-report/v1/query
    WU->>DB: consulta usuarios
    BO->>WU: PUT /users/v1 (actualiza)
    WU->>BFF: sincroniza identidad
    WU->>DB: actualiza Users
    BO->>WU: POST /user-report/v1/csv (export)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-users-ms.yml`

---

## Notas especiales

- Versión inicial (`0.0.1`).
- Relacionado con los módulos publish `wallet-users-sernac-module` y `wallet-users-compensation-module` (UI de backoffice sobre estos usuarios).
