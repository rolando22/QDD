# sky-profile-integration
> Versión: 1.8.0 | Última actualización: 07-07-2026

Microservicio de **integración de perfil de socio** (loyalty). Sincroniza y expone
el perfil unificado del socio SKY+ entre los sistemas: crea/actualiza perfiles
(individuales y de grupo), gestiona el tier, y propaga cambios (publisher) hacia
Sabre y loyalty. Es el puente de perfil entre la cuenta, Sabre y el programa de
puntos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de cuenta/loyalty que actualizan perfil (HTTP `v1/profile`, `v2/group`)
- **Llamo a**: Sabre (`sabre.client`), `loyalty-account-ms` (`loyalty-account-ms.client`), publisher (`publisher.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `Profiles`, `Groups`, `Logs`
- Mensajería: publisher (propaga cambios)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (11 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `create-profile` / `update-profile` / `get-profile` (+ v2) | Perfil individual (v1/v2) |
| `get-profiles-v2` / `delete-profile-v2` | Consulta/borrado (v2) |
| `createGroup` | Perfil de grupo |
| `update-tier-v2` | Actualiza el tier del socio |
| `update-lyt-id` | Actualiza el loyalty id |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/v1/profile` | `POST`, `PUT`, `GET` |
| `/v2/group` | perfiles de grupo |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `Profiles` | Perfiles de socio |
| `Groups` | Perfiles de grupo |
| `Logs` | Auditoría de cambios |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Sabre | `sabre.client` | Perfil en el GDS |
| `loyalty-account-ms` | `loyalty-account-ms.client` | Cuenta loyalty |
| Publisher | `publisher.client` | Propaga cambios de perfil |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Cuenta / loyalty
    participant PI as sky-profile-integration
    participant SAB as Sabre
    participant LA as loyalty-account-ms

    FE->>PI: PUT /v1/profile (actualiza)
    PI->>SAB: sincroniza perfil en Sabre
    PI->>LA: sincroniza cuenta loyalty
    PI->>PI: guarda Profiles + Logs, publica cambio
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

- Único MS del dominio `loyalty` (el resto de loyalty vive en `mdp`). Sincroniza el perfil de socio entre cuenta, Sabre y puntos.
- Complementa a `sky-loyalty-ms` (datos de socio/puntos) e `identity-tracking-bl` (identidad unificada).
